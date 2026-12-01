"""AI 결과를 부저 명령으로 변환. 카메라가 live이고 최신 확정 위험일 때만 ON."""
import time


def danger_detected(payload, now=None):
    now = time.time() if now is None else now
    if payload.get("ok") is not True:
        return False
    for camera in payload.get("cameras", []):
        if camera.get("status") != "live" or camera.get("duplicate_of"):
            continue
        analysis = camera.get("analysis") or {}
        ts = analysis.get("ts")
        if not isinstance(ts, (int, float)) or not 0 <= now - ts < 3:
            continue
        result = analysis.get("danger") or {}
        if result.get("state") == "ok" and result.get("positive") is True:
            return True
    return False
