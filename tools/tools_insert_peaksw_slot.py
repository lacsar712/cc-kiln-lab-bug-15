#!/usr/bin/env python3 -I
"""kiln-bug-15：三棵前端树的业务页头部插入峰值开关胶囊插槽。"""
import pathlib

ROOTS = [
    pathlib.Path("/workspace/backend/app/static"),
    pathlib.Path("/workspace/frontend"),
    pathlib.Path("/workspace/static"),
]
PAGES = ["index.html", "入窑装载.html", "工艺曲线.html", "窑规.html", "旁路匣.html",
         "坯批名册.html", "出窑贯验.html"]
SLOT = '<div id="peakswSwitch" class="peaksw-slot" title="峰值预检开关真值（快照单轨）"></div>'
ANCHOR = '<button id="btnLogout"'

changed = []
for root in ROOTS:
    for name in PAGES:
        p = root / name
        text = p.read_text(encoding="utf-8")
        if 'id="peakswSwitch"' in text:
            continue
        if ANCHOR not in text:
            raise SystemExit(f"锚点缺失：{p}")
        text = text.replace(ANCHOR, SLOT + "\n    " + ANCHOR, 1)
        p.write_text(text, encoding="utf-8")
        changed.append(str(p))
print("\n".join(changed))
