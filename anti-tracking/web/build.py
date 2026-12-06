#!/usr/bin/env python3
"""把最新的跟踪软件名单嵌入网页：python build.py  → 生成 index.html

名单来自 AssoEchap/stalkerware-indicators（CC BY 4.0）。需要 PyYAML：pip install pyyaml
"""
import json
import os
import sys
import urllib.request

import yaml

IOC_URL = "https://raw.githubusercontent.com/AssoEchap/stalkerware-indicators/master/ioc.yaml"
here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else None
text = open(src, encoding="utf-8").read() if src else urllib.request.urlopen(IOC_URL, timeout=30).read().decode()
rows = []
for e in yaml.safe_load(text):
    name = str(e.get("name", "")).strip()
    names = sorted({str(n) for n in (e.get("names") or []) if str(n) != name})
    pkgs = sorted({str(p) for p in (e.get("packages") or [])})
    if name:
        rows.append([name, names, pkgs])
rows.sort(key=lambda r: r[0].lower())
data = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tpl = open(os.path.join(here, "template.html"), encoding="utf-8").read()
assert "/*IOC*/[]" in tpl
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(tpl.replace("/*IOC*/[]", data, 1))
print(f"index.html：{len(rows)} 款跟踪软件，{sum(len(r[2]) for r in rows)} 个包名")
