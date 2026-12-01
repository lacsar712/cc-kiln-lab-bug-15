#!/usr/bin/env python3 -I
"""kiln-bug-15 端到端巡验：五页、开关翻转、闸同票、夹具事故、归档联查。"""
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

from app.main import app  # noqa: E402

c = app.test_client()
r = c.post("/api/登录", json={"账号": "admin", "密码": "123456"})
assert r.status_code == 200, r.data

# 1) 五页 + 窑规旁路均可达且含胶囊插槽
for path in ["/", "/窑规", "/入窑装载", "/工艺曲线", "/旁路匣", "/坯批名册", "/出窑贯验"]:
    page = c.get(path)
    assert page.status_code == 200, (path, page.status_code)
    assert 'id="peakswSwitch"' in page.get_data(as_text=True), f"缺胶囊插槽：{path}"
print("PASS 五页可达且胶囊插槽在")

# 2) 看板默认开、单轨、对齐
d = c.get("/api/peaksw/看板").get_json()
assert d["truth"] == 1 and d["active_read"] == "snapshot_track" and d["aligned"] is True, d
assert d["panel_chip"] == "真开关联动绿", d
print("PASS 看板默认真值开/单轨/对齐:", d)

# 3) 关掉开关：看板转非绿，粉饰不得贴绿
c.post("/api/窑规", json={"键": "峰值预检开", "值": "0"})
d0 = c.get("/api/peaksw/看板").get_json()
assert d0["truth"] == 0 and d0["panel_chip"] != "真开关联动绿", d0
from app.services import 硬度尺
粉 = 硬度尺.开关粉饰()
assert 粉["开关灯"] != "真开关联动绿" and 粉["峰值预检开"] == 0, 粉
print("PASS 关态看板非绿、粉饰不贴绿:", d0["panel_chip"], 粉["开关灯"])

# 4) 关态下欠峰放行（夹具事故），再开态必拦
事故关 = c.post("/api/夹具/峰值闸事故", json={"前缀": "E0-"}).get_json()
assert 事故关["开关真值"] == 0 and 事故关["结果"] == "未拦住", 事故关
c.post("/api/窑规", json={"键": "峰值预检开", "值": "1"})
事故开 = c.post("/api/夹具/峰值闸事故", json={"前缀": "E1-"}).get_json()
assert 事故开["开关真值"] == 1 and 事故开["结果"] == "已拦住", 事故开
assert "峰值" in 事故开["错误"], 事故开
print("PASS 闸与开关同票：关放行 / 开拦停，拒因=", 事故开["错误"])

# 5) 动作端点回写真值
out = c.post("/api/peaksw/动作", json={"峰值预检开": 0}).get_json()
assert out["truth"] == 0 and out["active_read"] == "snapshot_track", out
print("PASS 动作回写真值:", out)

# 6) 归档：先模拟一行历史读反影，对账须归档且活读不碰
import sqlite3  # noqa: E402
conn = sqlite3.connect(db.库路径)
conn.execute("CREATE TABLE IF NOT EXISTS 规则键值(键 TEXT PRIMARY KEY, 值 TEXT NOT NULL)")
conn.execute("INSERT OR REPLACE INTO 规则键值(键,值) VALUES ('peaksw_truth','读值反了')")
conn.execute("INSERT OR REPLACE INTO 规则键值(键,值) VALUES ('peaksw_active','old_track')")
conn.commit()
conn.close()

from app.services import peaksw, peaksw_dualwrite, peaksw_cutover  # noqa: E402
snap = peaksw.reconcile_lane("e2e 归档")
keys = [r["键"] for r in snap["archive"]]
assert keys and all(k.startswith("peaksw_archive_") for k in keys), keys
assert "peaksw_archive_truth" in keys and "peaksw_archive_active" in keys, keys
assert peaksw.dashboard()["active_read"] == "snapshot_track"
assert peaksw_dualwrite.dual_board()["truth"] == 0
assert peaksw_cutover.board()["truth"] == 0
assert peaksw_dualwrite.mirror_live_flag("x")["mismatch"] is False
print("PASS 旧反影归档不活读，双写/切流读单轨:", keys)

# 7) 规则键值表里不得再有未归档活反影
conn = sqlite3.connect(db.库路径)
活 = [r[0] for r in conn.execute("SELECT 键 FROM 规则键值 WHERE 键 NOT LIKE 'peaksw_archive_%' AND 键 NOT LIKE 'peaksw_lane_note'")]
conn.close()
assert 活 == [], f"仍有未归档活键：{活}"
print("PASS 规则键值无活反影残留")

print("\n全部端到端巡验通过")
