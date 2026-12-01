"""관제 화면 서버와 부저 USB 전송. 카메라는 AI 서버가 담당한다.

실행: ./run.sh page_server.py
부저: "BUZZER READY" 를 보내는 우노를 자동으로 찾는다(여러 대 가능).
     직접 지정: BUZZER_PORT=/dev/cu.usbmodemA,/dev/cu.usbmodemB ./run.sh page_server.py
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


ARDUINO_VIDS = (0x2341, 0x2A03, 0x1A86, 0x10C4, 0x0403)  # Arduino, CH340, CP210x, FTDI


def says_ready(port, wait=4.0):
    """우노는 포트를 열면 리셋되고, 부저 스케치는 곧 "BUZZER READY" 를 보낸다."""
    end, buf = time.time() + wait, b""
    while time.time() < end:
        buf = (buf + port.read(64))[-256:]
        if b"BUZZER READY" in buf:
            return True
    return False


def buzzer_worker(device, check_ready):
    """보드 하나에 명령 전송. check_ready 면 부저 스케치인지 확인하고, 아니면 바로 닫는다."""
    import serial

    while True:
        try:
            with serial.Serial(device, BUZZER_BAUD, timeout=0.2, write_timeout=0.2) as port:
                if check_ready:
                    if not says_ready(port):
                        log.info("부저 보드 아님: %s", device)
                        return
                else:
                    time.sleep(2)  # 우노 USB 연결 후 리셋 대기
                log.info("부저 연결: %s", device)
                while True:
                    port.write(buzzer_command())
                    time.sleep(0.25)
        except (serial.SerialException, OSError) as exc:
            log.warning("부저 USB 연결 실패: %s (%s) — 3초 뒤 다시 시도", device, exc)
            time.sleep(3)
            if check_ready:
                return  # 뽑혔을 수 있음. 다시 꽂히면 scan_buzzers 가 새로 시작


def scan_buzzers(workers):
    """연결된 아두이노를 확인해 새로 꽂힌 보드마다 작업을 시작. 부저가 아닌 보드는 다시 꽂기 전까지 다시 열지 않음."""
    from serial.tools import list_ports

    present = {p.device for p in list_ports.comports() if p.vid in ARDUINO_VIDS}
    for device in list(workers):
        if device not in present and not workers[device].is_alive():
            del workers[device]
    for device in present - set(workers):
        workers[device] = threading.Thread(target=buzzer_worker, args=(device, True), daemon=True)
        workers[device].start()


def watch_buzzers():
    workers = {}
    while True:
        scan_buzzers(workers)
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
        import serial  # 지정했는데 pyserial 이 없으면 바로 알 수 있게 확인
        for device in filter(None, (d.strip() for d in BUZZER_PORT.split(","))):
            threading.Thread(target=buzzer_worker, args=(device, False), daemon=True).start()
    else:
        try:
            import serial  # 화면만 열 때는 pyserial 불필요
            threading.Thread(target=watch_buzzers, daemon=True).start()
        except ImportError:
            log.info("pyserial 이 없어 부저 없이 화면만 엽니다")
    print(f"관제 화면: http://127.0.0.1:{PORT}/index.html")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
