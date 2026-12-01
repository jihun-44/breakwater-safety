# 위험 감지 부저 (Arduino UNO)

부저 두 개: 각각 D10–GND, D11–GND. `위험부저.ino`를 Arduino IDE로 업로드한다.
사용 부품은 수동 부저이며 `ACTIVE_BUZZER = false`를 유지한다.
부품의 정격 전류가 UNO 핀 허용 전류를 넘는 부저는 트랜지스터 구동 회로가 필요하다.
정격 전류는 부품 사양으로 확인한다.

이 스케치는 부저 전용 보드용이며, 업로드하면 보드에 있던 기존 스케치를 대체한다.

1. 업로드 후 Arduino IDE 시리얼 모니터에서 9600bps, 줄바꿈 사용.
   `BUZZER:1`을 보내면 약 3초 이내로 삐삐 울리고 멈춘다. `BUZZER:0`은 즉시 정지.
2. 시리얼 모니터를 닫는다. 서버가 실행 중이면 업로드 전 먼저 종료한다.
3. AI 서버 실행: `bash ~/Desktop/leehawon_latest/ai_server/run.sh`
4. 다른 터미널에서 포트 확인:
   `ls /dev/cu.usb*`
5. 기존 8000번 화면 서버를 Ctrl+C로 종료한 뒤, 실제 부저 보드 포트로 실행:

```bash
BUZZER_PORT=/dev/cu.usbmodem실제번호 bash ~/Desktop/leehawon_latest/ai_server/run.sh page_server.py
```

브라우저에서 http://127.0.0.1:8000/index.html 을 열고 AI 서버 카메라를 연결한다.
AI 서버가 최신 영상에 대해 위험을 확정하면 두 부저가 함께 울린다.
안전·판별 중·영상 끊김이면 OFF. 서버/USB 통신이 끊겨도 우노는 마지막 명령 3초 뒤 OFF.
화면의 기상 위험도나 수동 경보가 아닌 AI의 `analysis.danger` 결과를 사용한다.
화면 서버가 지정된 부저 보드 하나에만 명령을 보낸다. Arduino IDE 시리얼 모니터는 닫는다.

우노용 컴파일은 통과했다. 보드가 있는 팀원이 업로드하고 위험/안전 장면에서 소리를 확인해야 한다.
