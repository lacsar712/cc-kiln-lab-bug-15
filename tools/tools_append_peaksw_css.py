#!/usr/bin/env python3 -I
"""kiln-bug-15：三棵树追加峰值开关胶囊样式。"""
import pathlib

CSS = """
/* kiln-bug-15 峰值预检开关胶囊：真值着色，关=琥珀非绿 */
.peaksw-slot { display: flex; align-items: center; gap: 8px; margin: 0 6px; }
.peaksw-slot .peaksw-note { color: var(--muted); font-size: 12px; }
.peaksw-slot .chip { font-weight: 600; }
"""
for p in [
    pathlib.Path("/workspace/backend/app/static/css/kiln.css"),
    pathlib.Path("/workspace/frontend/css/kiln.css"),
    pathlib.Path("/workspace/static/css/kiln.css"),
]:
    text = p.read_text(encoding="utf-8")
    if "peaksw-slot" not in text:
        p.write_text(text.rstrip() + "\n" + CSS, encoding="utf-8")
        print("styled", p)
