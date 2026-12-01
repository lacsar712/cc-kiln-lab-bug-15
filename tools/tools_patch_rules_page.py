#!/usr/bin/env python3 -I
"""kiln-bug-15：窑规页对峰值预检开行着色，真值可见。"""
import pathlib

PATHS = [
    pathlib.Path("/workspace/backend/app/static/窑规.html"),
    pathlib.Path("/workspace/frontend/窑规.html"),
    pathlib.Path("/workspace/static/窑规.html"),
]

OLD = '''    box.append(table(["键","值","说明","操作"], rows.map((r)=>[
      r.键, r.值, r.说明,'''

NEW = '''    box.append(table(["键","值","说明","操作"], rows.map((r)=>[
      r.键==="峰值预检开"
        ? el("span", { className: "chip " + (r.值==="1" ? "ok" : "warn"), text: r.键 })
        : r.键,
      el("strong", { text: String(r.值), className: r.键==="峰值预检开" ? "peaksw-truth" : "" }),
      r.说明,'''

for p in PATHS:
    text = p.read_text(encoding="utf-8")
    if "peaksw-truth" in text:
        print("skip", p)
        continue
    if OLD not in text:
        raise SystemExit(f"锚点缺失：{p}")
    p.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    print("patched", p)
