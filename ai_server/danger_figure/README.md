# 피규어 위험·안전 판정과 인원수

방파제 모형의 피규어를 찾아 **위험 / 안전**을 판정하고 인원수를 셉니다.

- 위험: 테트라포드 위에 올라감 · 틈에 낌 · 바닥에 떨어짐 (끼임/추락은 구분하지 않음)
- 안전: 방파제 윗면에 있음 (앉음 · 섬 · 누움)

```python
from ai_server.danger_figure import predict_danger
predict_danger("photo.jpg")
# {"total_count": 3, "safe_count": 1, "danger_count": 2,
#  "persons": [위험 피규어만 {"bbox": [x1, y1, x2, y2], "confidence": 0.93}],
#  "figures": [전부 {"bbox", "confidence", "status": "danger" | "safe"}]}
```

```bash
pip install -r ai_server/requirements.txt
python ai_server/danger_figure/danger.py tests/samples/danger.jpg   # 결과 JSON 출력
python tests/test_danger.py                 # ok 가 나오면 정상
```

입력은 JPEG/PNG 경로 또는 BGR NumPy 배열이고 `bbox` 는 그 입력의 픽셀 좌표입니다. 위험 구역을 그릴 필요 없이 모델이 직접 판단합니다.

## 모델

YOLO11n(`best.pt`, 5.5MB), 2클래스 `danger` / `safe`. 회색 방파제 모형을 USB 웹캠 2대(위에서 내려다보는 각도)로 찍은 사진 159장과 인형 없는 사진으로 학습했습니다(2026-12-01). 라벨은 한 장씩 눈으로 확인해 붙였습니다. 인형이 서로 겹치거나 화면 끝에서 잘리는 장면은 합성 사진을 더해 학습했습니다.

## 한계

- **지금 모형과 카메라 각도 기준**입니다. 모형·각도·조명이 크게 바뀌면 그 화면의 사진을 추가해 다시 학습해야 합니다.
- 검증 사진 20장(인형 78개 중 77개 검출, 위험·안전 오분류 0)과 합성 시험(겹침 190개 중 180개, 잘림 127개 중 122개 검출)은 학습과 비슷한 장면이라 실제보다 높게 나온 수치입니다.
- 총 인원은 두 카메라가 같은 모형을 비춘다고 보고 많이 본 쪽으로 셉니다(`config.json` `overlap.mode: "same"`). 카메라마다 다른 인형만 보이면 적게 셀 수 있습니다.
- 대부분 가려지거나 작게 보이는 피규어는 놓칠 수 있습니다.
- 마지막 학습(위험 자리 사진 54장 추가) 모델은 **실제 카메라에서 아직 확인하지 않았습니다.**
