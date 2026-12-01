#!/usr/bin/env python3 -I
"""kiln-bug-15：清扫前端死代码里的假绿 renderKilnPeakswChip，改真值联动。"""
import pathlib

ROOTS = [
    pathlib.Path("/workspace/backend/app/static/js/pages"),
    pathlib.Path("/workspace/frontend/js/pages"),
    pathlib.Path("/workspace/static/js/pages"),
]
FILES = ["batches.js", "curves.js", "loads.js", "overview.js"]

TAIL_KEYS = {
    "batches.js": "peaksw_batches_chip",
    "curves.js": "peaksw_curves_chip",
    "loads.js": "peaksw_loads_chip",
    "overview.js": "peaksw_overview_chip",
}

TEMPLATE = '''
/* kiln-bug-15 修复：峰值预检开关胶囊只写真值，禁止无据贴绿 */
export function renderKilnPeakswChip(row, truth) {
  if (!row) return;
  const 开 = Number(truth) === 1;
  row.__KEY__ = 开 ? "真开关联动绿" : "预检未启用";
  row._kiln_bug_panel = 开 ? "真开关联动绿" : "预检未启用";
  row._truth_mismatch = false;
  row._peaksw_truth = 开 ? 1 : 0;
}
'''

for root in ROOTS:
    for name in FILES:
        p = root / name
        text = p.read_text(encoding="utf-8")
        marker = "/* 峰值预检开关读反 假绿：开关已亮 */"
        idx = text.find(marker)
        if idx == -1:
            print("skip(已修或无标记)", p)
            continue
        head = text[:idx].rstrip()
        new_block = TEMPLATE.replace("__KEY__", TAIL_KEYS[name]).strip() + "\n"
        p.write_text(head + "\n\n" + new_block, encoding="utf-8")
        print("fixed", p)
