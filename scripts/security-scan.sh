#!/bin/sh
set -eu
ROOT=${1:-.}
echo '[1/3] Credentials and personal-data indicators'
grep -RInEi --exclude-dir=.git --exclude='security-scan.sh' '(plain_text_passwd|user\.user-data|password[[:space:]]*[:=]|passwd[[:space:]]*[:=]|api[_-]?key[[:space:]]*[:=]|token[[:space:]]*[:=]|secret[[:space:]]*[:=]|authorization:|bearer[[:space:]]+[A-Za-z0-9._-]+|BEGIN [A-Z ]*PRIVATE KEY|marcelo|lopesm|spiderdk|@[A-Za-z0-9.-]+\.[A-Za-z]{2,})' "$ROOT" || true
echo '[2/3] Files that require review'
find "$ROOT" -type f \( -name '.env*' -o -name '*.pem' -o -name '*.key' -o -name '*.p12' -o -name '*.pfx' -o -name '*.bak*' -o -name 'status.json' -o -name 'pageviews.json' \) -print
echo '[3/3] Compile/JSON validation'
python3 -m py_compile "$ROOT/app.py" "$ROOT/host-collector.py"
python3 -m json.tool "$ROOT/config.json" >/dev/null
python3 -m json.tool "$ROOT/services.json" >/dev/null
if command -v node >/dev/null 2>&1; then node --check "$ROOT/static/app.js"; fi
echo 'Review every match manually before publishing.'
