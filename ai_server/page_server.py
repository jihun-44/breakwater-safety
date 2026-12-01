"""관제 화면 서버와 부저 USB 전송. 카메라는 AI 서버가 담당한다.

실행: ./run.sh page_server.py
부저: BUZZER_PORT=/dev/cu.usbmodem번호 ./run.sh page_server.py
"""
import json
import logging
import os
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

from buzzer_state import danger_detected

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
PORT = int(os.environ.get("PAGE_PORT", 8000))
BUZZER_PORT = os.environ.get("BUZZER_PORT", "")
BUZZER_BAUD = 9600  # 우노 스케치 Serial.begin과 동일
BUZZER_AI_URL = os.environ.get("BUZZER_AI_URL", "http://127.0.0.1:5050/api/status")
log = logging.getLogger("buzzer")


def buzzer_command():
    """최신 확정 위험만 ON. AI 서버 응답이 없으면 OFF."""
    try:
        with urlopen(BUZZER_AI_URL, timeout=1) as response:
            active = danger_detected(json.load(response))
    except Exception:
        active = False
    return b"BUZZER:1\n" if active else b"BUZZER:0\n"


def buzzer_worker():
    import serial

    while True:
        try:
            # 지정한 부저 보드 하나만 연결. 다른 USB 장치는 열지 않음.
            with serial.Serial(BUZZER_PORT, BUZZER_BAUD, timeout=0.2, write_timeout=0.2) as port:
                time.sleep(2)  # 우노 USB 연결 후 리셋 대기
                log.info("부저 연결: %s", BUZZER_PORT)
                while True:
                    port.write(buzzer_command())
                    time.sleep(0.25)
        except (serial.SerialException, OSError) as exc:
            log.warning("부저 USB 연결 실패: %s — 3초 뒤 다시 시도", exc)
            time.sleep(3)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    if BUZZER_PORT:
        # 설정한 경우에만 의존성 확인. 화면만 열 때는 pyserial 불필요.
        import serial
        threading.Thread(target=buzzer_worker, daemon=True).start()
    print(f"관제 화면: http://127.0.0.1:{PORT}/index.html")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
