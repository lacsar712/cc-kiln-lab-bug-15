#!/usr/bin/env python3 -I
"""kiln-bug-15 迁移验证：遗留库（含读反影活键）启动后自动归档，活值切快照。"""
import os
import sys
import tempfile
from pathlib import Path

tmp = Path(tempfile.mkdtemp())
os.environ["数据目录"] = str(tmp / "data")
os.environ["夹具目录"] = "/workspace/fixtures"
sys.path.insert(0, "/workspace/backend")

import app.db as db  # noqa: E402
db.数据目录 = tmp / "data"
db.夹具目录 = Path("/workspace/fixtures")
db.库路径 = tmp / "data" / "窑火.db"

import sqlite3  # noqa: E402
from app.db import 初始化库  # noqa: E402
初始化库()
# 模拟修复前的遗留反影数据
conn = sqlite3.connect(db.库路径)
conn.execute("CREATE TABLE IF NOT EXISTS 规则键值(键 TEXT PRIMARY KEY, 值 TEXT NOT NULL)")
for k, v in [("peaksw_chip", "开关已亮"), ("peaksw_truth", "读值反了"),
             ("peaksw_active", "old_track"), ("peaksw_bypass", "1")]:
    conn.execute("INSERT OR REPLACE INTO 规则键值(键,值) VALUES (?,?)", (k, v))
conn.commit()
conn.close()

from app.seed import 确保种子  # noqa: E402
确保种子()

from app.services import peaksw  # noqa: E402
# 任何 peaksw 调用都会触发归档清扫
d = peaksw.dashboard()
assert d["active_read"] == "snapshot_track", d
assert d["truth"] == 1, d  # 窑规默认开
assert d["aligned"] is True

conn = sqlite3.connect(db.库路径)
活 = [r[0] for r in conn.execute(
    "SELECT 键 FROM 规则键值 WHERE 键 NOT LIKE 'peaksw_archive_%' AND 键 NOT LIKE 'peaksw_lane_note'")]
档 = sorted(r[0] for r in conn.execute(
    "SELECT 键 FROM 规则键值 WHERE 键 LIKE 'peaksw_archive_%'"))
conn.close()
assert 活 == [], f"遗留活反影未清：{活}"
assert 档 == ["peaksw_archive_active", "peaksw_archive_bypass",
             "peaksw_archive_chip", "peaksw_archive_truth"], 档
print("PASS 遗留库迁移：活反影清零，归档齐备：", 档)
