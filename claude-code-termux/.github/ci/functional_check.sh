#!/data/data/com.termux/files/usr/bin/bash
# Validación funcional nativa del binario ya compilado, dentro de Termux bionic.
set -euo pipefail
export PREFIX=/data/data/com.termux/files/usr
export PATH="$PREFIX/bin:$PREFIX/bin/applets:$PATH"
PYTHON="$(command -v python3 || command -v python)"
[ -n "$PYTHON" ] || { echo "python no encontrado" >&2; exit 1; }
BIN="${1:-dist/claude}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
[ -x "$BIN" ] || { echo "missing $BIN" >&2; exit 1; }
cp "$BIN" "$ROOT/work/claude-functional" 2>/dev/null || true
BIN="$ROOT/work/claude-functional"
chmod 700 "$BIN"

export HOME="$ROOT/work/home"
export XDG_DATA_HOME="$HOME/.local/share"
export XDG_CACHE_HOME="$HOME/.cache"
export XDG_CONFIG_HOME="$HOME/.config"
export XDG_STATE_HOME="$HOME/.local/state"
export TMPDIR="$ROOT/work/tmp"
mkdir -p "$HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$XDG_STATE_HOME" "$TMPDIR"

echo "== version =="
"$BIN" --version 2>&1 | tee "$ROOT/work/version.txt"
grep -q '2\.1\.332' "$ROOT/work/version.txt"

echo "== help =="
"$BIN" --help 2>&1 | tee "$ROOT/work/help.txt"
grep -qiE 'Usage|Options|Commands' "$ROOT/work/help.txt"

echo "== print with mock API =="
"$PYTHON" "$ROOT/.github/ci/mock_anthropic.py" 4599 > "$ROOT/work/mock.log" 2>&1 &
MOCK_PID=$!
trap 'kill "$MOCK_PID" 2>/dev/null || true' EXIT
for _ in $(seq 1 20); do
  if "$PYTHON" - "$ROOT/work/probe.json" <<'PY'
import json, urllib.request
try:
    r=urllib.request.urlopen(urllib.request.Request(
      'http://127.0.0.1:4599/v1/messages',
      data=b'{"model":"mock","max_tokens":4,"messages":[{"role":"user","content":"x"}]}',
      headers={'content-type':'application/json'}), timeout=2)
    print(json.dumps({'ok': r.status==200}))
except Exception as e:
    print(json.dumps({'ok': False}))
PY
  then grep -q '"ok": true' "$ROOT/work/probe.json" && break; fi
  sleep 0.5
done

set +e
timeout 90 env \
  ANTHROPIC_BASE_URL=http://127.0.0.1:4599 \
  ANTHROPIC_API_KEY=mock \
  DISABLE_AUTOUPDATER=1 \
  "$BIN" -p "Responde exactamente CLAUDE_MOCK_OK" --output-format json \
  > "$ROOT/work/prompt.json" 2> "$ROOT/work/prompt.err"
RC=$?
set -e
echo "prompt_rc=$RC"
cat "$ROOT/work/prompt.json"
cat "$ROOT/work/prompt.err" >&2
grep -q 'CLAUDE_MOCK_OK' "$ROOT/work/prompt.json" || { echo FUNCTIONAL_FAIL >&2; exit 1; }

echo FUNCTIONAL_OK
