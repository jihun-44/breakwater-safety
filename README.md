# Wave On — 방파제 안전 관제

카메라로 모형의 피규어 위험·안전 상태와 인원수를 확인하고, 아두이노 온습도 센서와 부저를 연결하는 프로젝트입니다.

## 시작하기

맥에서 `git pull`(처음이면 `git clone`) 뒤, 웹캠을 꽂고 **`Wave On 시작.command`를 더블클릭**합니다. 화면 서버(8000)와 AI 서버(5050)가 켜집니다.

- 처음 한 번은 필요한 라이브러리를 설치합니다(몇 분, 인터넷 필요). `setup.sh`는 필요 없습니다.
- 카메라 접근 창이 뜨면 허용하고, 화면이 열리면 **AI 서버 → 연결**을 누릅니다.
- 하늘색 테트라포드가 보이는 웹캠을 자동으로 골라 최대 2대를 씁니다(이때 `config.json`의 `cameras`는 무시). 웹캠을 다시 꽂으면 창을 닫고 다시 실행하세요.
- 부저 보드를 쓰려면 터미널에서 `BUZZER_PORT=/dev/cu.usbmodem실제번호 bash "Wave On 시작.command"` ([부저 설명](arduino/위험부저/README.md)).
- 압축 파일로 받아 더블클릭이 안 되면 터미널에서 `bash "Wave On 시작.command"`. 윈도우는 지원하지 않습니다.

AI 서버만 실행하려면 `bash ai_server/run.sh`를 사용합니다. `app.py`는 `ai_server/`에 있습니다.

- [AI 서버·카메라 사용 설명](ai_server/README.md)
- [부저 업로드·실행 설명](arduino/위험부저/README.md)
- [폴더 구조와 정리 기준](docs/구조.md)

## 폴더 역할

| 경로 | 역할 |
| --- | --- |
| `index.html` | 관제 페이지: 화면·스타일·브라우저 코드 |
| `obs.json` | 페이지가 읽는 최신 기상 관측값 |
| `Wave On 시작.command` | Mac 실행 진입점 |
| `ai_server/` | 카메라·AI 분석·화면 서버·센서 및 부저 통신 |
| `ai_server/danger_figure/` | 현재 피규어 위험·안전·인원 판정 모델 |
| `ai_server/models/` | 기존 TM 분석·사람 탐지 모드의 모델 |
| `web_models/` | 브라우저 분석용 모델 — 페이지가 직접 참조 |
| `arduino/` | 온습도 센서 및 D10·D11 부저 스케치 |
| `tools/` | 기상 데이터 갱신 등 보조 도구 |
| `tests/` | 모델 확인 코드와 샘플 사진 |
| `docs/` | 프로젝트 구조 안내 |
| `.github/workflows/` | GitHub 관측값 자동 갱신 |

## 개발 확인

프로젝트 루트에서 준비된 Python 환경으로 `tests/test_danger.py`를 실행하면 위험·안전·빈 장면 샘플을 확인합니다.
기상 갱신은 `KMA_KEY` 환경변수를 설정한 뒤 `python3 tools/fetch_obs.py`로 실행합니다.
이 도구는 현재 터미널 위치와 관계없이 프로젝트의 `obs.json`에 저장합니다.

아두이노 부저는 보드에 스케치를 업로드하고 `BUZZER_PORT`를 지정해야 동작합니다.
현재 모델과 부저는 실제 카메라·보드로 시연 전 동작 확인이 필요합니다.
