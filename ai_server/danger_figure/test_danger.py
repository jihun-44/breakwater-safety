"""python test_danger.py — 샘플 사진 3장으로 위험/안전/인원수 판정 확인."""
from pathlib import Path
from danger import predict_danger

S = Path(__file__).parent / "samples"
d = predict_danger(S / "danger.jpg")
assert d["danger_count"] >= 1, f"위험 사진에서 위험을 못 찾음 {d}"
s = predict_danger(S / "sitting_safe.jpg")
assert s["danger_count"] == 0 and s["safe_count"] == 1 and s["total_count"] == 1, f"윗면 인형 1개를 안전 1명으로 세야 함 {s}"
e = predict_danger(S / "empty.jpg")
assert e["total_count"] == 0, f"빈 사진에서 오탐 {e}"
print("ok", d["total_count"], d["danger_count"])
