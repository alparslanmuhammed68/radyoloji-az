#!/bin/sh
# Ortak kaynaktan web (artifact) ve uygulama surumunu uretir.
set -e
SRC=/home/claude/src/index.src.html
python3 - "$SRC" <<'PY'
import sys
src=open(sys.argv[1]).read()
fonts=open('/home/claude/fonts2/fonts.css').read().strip()
out=src.replace('/*FONTS*/',fonts)
for p in ['/home/claude/radyoloji-az/index.html','/home/claude/radyoloji-az-repo/web/index.html']:
    open(p,'w').write(out)
print('yazildi')
PY
for d in /home/claude/radyoloji-az/fonts /home/claude/radyoloji-az-repo/web/fonts; do rm -rf "$d"; mkdir -p "$d"; cp /home/claude/fonts2/*.woff2 "$d"/; done
printf 'window.RAZ_CONFIG={firebase:{apiKey:"",projectId:""}};\n' > /home/claude/radyoloji-az/config.js
