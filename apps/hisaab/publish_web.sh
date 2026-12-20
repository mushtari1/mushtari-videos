#!/bin/bash
# Publishes web/index.html as the self-update page: every installed APK (1.5+) downloads it by itself on its next open.
# Before running: raise "const WEB_CODE=<n>;" in web/index.html. Needs the mushtaritrader repo next to this one (../../../mushtaritrader).
set -e; cd "$(dirname "$0")"; SITE=${SITE:-../../../mushtaritrader}
W=$(grep -o 'const WEB_CODE=[0-9]*;' web/index.html | grep -o '[0-9]*'); [ -n "$W" ] || { echo "WEB_CODE missing"; exit 1; }
cp web/index.html "$SITE/accounts/app.html"
python3 - "$SITE/accounts/version.json" "$W" <<'PY'
import json,sys
p,w=sys.argv[1],int(sys.argv[2]);v=json.load(open(p));v['web']=w;v['web_url']='https://mushtaritrader.com/accounts/app.html'
json.dump(v,open(p,'w'),ensure_ascii=False)
PY
echo "OK web $W -> $SITE/accounts/app.html (commit + push the mushtaritrader repo)"
