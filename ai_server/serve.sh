# AI 서버 실행 + 자동 복구. 'Wave On 시작.command' 가 불러 쓴다. (필요: PY, URL 변수)
# 카메라가 '오류' 상태로 WATCH_SEC×WATCH_BAD(기본 5초×3=15초) 이어지면 서버를 다시 켠다.
# 서버가 스스로 꺼지면(코드 오류 등) 다시 켜지 않고 1 을 돌려준다.
serve_with_recovery() {
  local interval="${WATCH_SEC:-5}" limit="${WATCH_BAD:-3}" app bad stopped
  while true; do
    "$PY" app.py & app=$!
    bad=0; stopped=0
    while kill -0 "$app" 2>/dev/null; do
      sleep "$interval"
      if curl -s -m 3 "${URL}api/status" | "$PY" -c 'import json,sys; sys.exit(0 if any(c.get("status") == "error" for c in json.load(sys.stdin)["cameras"]) else 1)' 2>/dev/null; then
        bad=$((bad + 1))
      else
        bad=0   # 서버가 아직 켜지는 중이거나 카메라가 정상
      fi
      if [ "$bad" -ge "$limit" ]; then
        echo "⚠ 카메라가 끊겨 AI 서버를 다시 시작합니다..."
        kill "$app" 2>/dev/null; stopped=1; break
      fi
    done
    wait "$app" 2>/dev/null
    [ "$stopped" = 1 ] || return 1
    sleep 2   # 포트가 풀릴 시간
  done
}
