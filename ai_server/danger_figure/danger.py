"""피규어를 찾아 위험/안전과 인원수를 돌려준다.

위험 = 테트라포드 위·틈에 낌·바닥에 떨어짐, 안전 = 방파제 윗면(앉음·섬·누움).

    from ai_server.danger_figure import predict_danger
    predict_danger("photo.jpg")
    # {"total_count": 3, "safe_count": 1, "danger_count": 2,
    #  "persons": [위험 피규어만 {"bbox", "confidence"}], "figures": [전부 {"bbox", "confidence", "status"}]}

입력: JPEG/PNG 경로 또는 BGR uint8 NumPy 배열 (bbox 는 그 입력의 픽셀 좌표). HEIC 는 JPEG 로 바꿔서 넣는다.
"""
import json
import sys
from pathlib import Path

import cv2

WEIGHTS = Path(__file__).with_name("best.pt")
_model = None


def _load():
    global _model
    if _model is None:
        if not WEIGHTS.exists():
            raise FileNotFoundError(f"가중치 없음: {WEIGHTS}")  # 다른 모델로 조용히 대체하지 않음
        from ultralytics import YOLO
        _model = YOLO(str(WEIGHTS))
    return _model


def predict_danger(image, conf=0.5):
    if isinstance(image, (str, Path)):
        path = image
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f"이미지를 읽을 수 없음: {path}")
    model = _load()
    figures = []
    # agnostic_nms: 한 피규어에 위험·안전 박스가 겹쳐 두 명으로 세는 것을 막음
    for b in model.predict(image, conf=conf, agnostic_nms=True, verbose=False)[0].boxes:
        figures.append({"bbox": [round(float(v), 1) for v in b.xyxy[0]], "confidence": round(float(b.conf), 3),
                        "status": model.names[int(b.cls)]})
    persons = [{"bbox": f["bbox"], "confidence": f["confidence"]} for f in figures if f["status"] == "danger"]
    return {"total_count": len(figures), "safe_count": len(figures) - len(persons), "danger_count": len(persons),
            "persons": persons, "figures": figures}


if __name__ == "__main__":
    print(json.dumps(predict_danger(sys.argv[1]), ensure_ascii=False, indent=2))
