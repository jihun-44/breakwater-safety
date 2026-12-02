#!/bin/bash
# ai_server/serve.sh 자동 복구 확인: 가짜 app.py 로 (1) 카메라 오류 → 재시작, (2) 정상이면 그대로, (3) 서버가 스스로 죽으면 재시작 안 함
cd "$(dirname "$0")/.." || exit 1
SERVE="$PWD/ai_server/serve.sh"
PORT=8766
killport() { lsof -ti "tcp:$PORT" -sTCP:LISTEN | xargs kill 2>/dev/null; }  # app.py 는 상대 경로로 실행되므로 포트로 찾아 끈다
T=$(mktemp -d); trap 'killport; rm -rf "$T"' EXIT
cat > "$T/app.py" <<'PY'
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
d = os.path.dirname(os.path.abspath(__file__))
open(d + "/starts", "a").write("x\n")
n = len(open(d + "/starts").read().split())
mode = open(d + "/mode").read().strip()
if mode == "crash":
    sys.exit(3)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        bad = mode == "flaky" and n == 1   # flaky: 첫 실행만 카메라 오류
        body = json.dumps({"cameras": [{"status": "error" if bad else "live"}]}).encode()
        self.send_response(200); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8766), H).serve_forever()
PY
run() {  # run <모드> <초> → starts 줄 수와 종료 코드 출력
  : > "$T/starts"; echo "$1" > "$T/mode"
  ( cd "$T" && . "$SERVE" && PY=python3 URL="http://127.0.0.1:$PORT/" WATCH_SEC=0.3 WATCH_BAD=3 serve_with_recovery ) >/dev/null 2>&1 &
  local pid=$!; sleep "$2"; local alive=0; kill -0 $pid 2>/dev/null && alive=1
  kill $pid 2>/dev/null; killport; wait $pid 2>/dev/null; killport; sleep 1
  echo "$(wc -l < "$T/starts" | tr -d ' ') $alive"
}
fail=0
check() { [ "$2" = "$3" ] && echo "ok   $1" || { echo "FAIL $1: $3 (기대 $2)"; fail=1; }; }
# app.py 는 포트를 인자로 받는데 serve.sh 는 인자 없이 실행 → 기본 포트(8766)를 쓰도록 위에서 맞춰 둠
check "카메라 오류 → 다시 시작해서 정상" "2 1" "$(run flaky 8)"
check "정상이면 다시 시작 안 함"           "1 1" "$(run ok 4)"
check "서버가 스스로 죽으면 다시 켜지 않고 끝" "1 0" "$(run crash 4)"
exit $fail
