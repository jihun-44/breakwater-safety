# Wave On — 방파제 안전 관제

카메라로 모형의 피규어 위험·안전 상태와 인원수를 확인하고, 아두이노 온습도 센서와 부저를 연결하는 프로젝트입니다.

## 시작하기

`Wave On 시작.command`를 더블클릭하면 화면 서버(8000)와 AI 서버(5050)를 실행합니다.
처음 설치할 때는 `bash ai_server/setup.sh`를 실행합니다.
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
