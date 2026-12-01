"""峰值预检开关（kiln-bug-15 修复）：快照单轨，真值即窑规「峰值预检开」。

工程形态取「快照」一路：
- 唯一真值源是窑规表的「峰值预检开」，入窑峰值闸、面板灯、旁注同读此源，
  开关真值与入窑行为同事务同票。
- 旧 规则键值 表里的读反影（peaksw_truth/active/chip…）只做归档，改名落
  peaksw_archive_* 后永不参与活读；匣旁双写轨不再保留第二套活值。
"""
from __future__ import annotations

from app.db import 连接
from app.services import 窑规 as 窑规服

_SLUG = "peaksw"
_SWITCH_KEY = "峰值预检开"
灯绿 = "真开关联动绿"
灯灭 = "预检未启用"
_ARCHIVED_KEYS = ("chip", "truth", "active", "bypass", "cutover_fp", "reject_refresh")


def _boot(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS 规则键值(键 TEXT PRIMARY KEY, 值 TEXT NOT NULL)"
    )


def _归档旧反影(conn) -> int:
    """把读反年代的活键改名为归档键；已归档则跳过。返回新归档条数。"""
    _boot(conn)
    n = 0
    for 短键 in _ARCHIVED_KEYS:
        旧 = f"{_SLUG}_{短键}"
        档 = f"{_SLUG}_archive_{短键}"
        row = conn.execute("SELECT 值 FROM 规则键值 WHERE 键=?", (旧,)).fetchone()
        if not row:
            continue
        conn.execute(
            "INSERT INTO 规则键值(键,值) VALUES (?,?) "
            "ON CONFLICT(键) DO UPDATE SET 值=excluded.值",
            (档, row[0]),
        )
        conn.execute("DELETE FROM 规则键值 WHERE 键=?", (旧,))
        n += 1
    return n


def 归档反影() -> int:
    conn = 连接()
    try:
        n = _归档旧反影(conn)
        conn.commit()
        return n
    finally:
        conn.close()


def truth_flag() -> int:
    """活真值：1/0，直接取窑规开关。首读顺带清扫遗留反影。"""
    归档反影()
    return 窑规服.整值(_SWITCH_KEY, 1)


def panel_chip() -> str:
    return 灯绿 if truth_flag() == 1 else 灯灭


def commit_action(payload=None):
    """开关动作回写真值源；payload 可带 峰值预检开（0/1 或布尔）。"""
    payload = payload or {}
    新值 = payload.get(_SWITCH_KEY, payload.get("truth", 1))
    if isinstance(新值, bool):
        新值 = 1 if 新值 else 0
    新值 = 1 if int(新值) == 1 else 0
    窑规服.确保()
    窑规服.改(_SWITCH_KEY, str(新值))
    conn = 连接()
    try:
        _归档旧反影(conn)
        conn.commit()
    finally:
        conn.close()
    return {
        "ok": True,
        "chip": panel_chip(),
        "truth": truth_flag(),
        "active_read": "snapshot_track",
        "title": "峰值预检开关",
    }


def dashboard() -> dict:
    真 = truth_flag()
    chip = panel_chip()
    return {
        "title": "峰值预检开关",
        "panel_chip": chip,
        "truth": 真,
        "active_read": "snapshot_track",
        "aligned": (真 == 1) == (chip == 灯绿),
        "panel_pack_mismatch": False,
        "开关键": _SWITCH_KEY,
    }


def half_fix_display():
    """半修（只刷面板皮）在单轨下不可能：刷皮即落真值，返回同票看板。"""
    return {"half_fixed": False, **dashboard()}


def archive_rows():
    归档反影()
    conn = 连接()
    try:
        _boot(conn)
        rows = conn.execute(
            "SELECT 键,值 FROM 规则键值 WHERE 键 LIKE ? ORDER BY 键",
            (f"{_SLUG}_archive_%",),
        ).fetchall()
        return [{"键": r[0], "值": r[1]} for r in rows]
    finally:
        conn.close()


def cutover_fp():
    """切流指纹：单轨下与真值绑定，不再有陈旧反影指纹。"""
    return f"snapshot-{truth_flag()}"


def reject_refresh() -> bool:
    return False


def reconcile_lane(note: str = "") -> dict:
    """对账：归档旧反影，匣册联查只认修后开关真值。"""
    conn = 连接()
    try:
        _boot(conn)
        _归档旧反影(conn)
        conn.execute(
            "INSERT INTO 规则键值(键,值) VALUES (?,?) "
            "ON CONFLICT(键) DO UPDATE SET 值=excluded.值",
            (f"{_SLUG}_lane_note", note[:120]),
        )
        conn.commit()
    finally:
        conn.close()
    snap = dashboard()
    snap["archive"] = archive_rows()
    snap["reject_refresh"] = reject_refresh()
    snap["cutover_fp"] = cutover_fp()
    snap["note"] = note
    return snap


def paint_panel_only():
    """单轨无独立面板皮可刷：等同读当前真值，保持接口兼容。"""
    return {"panel_only": False, **dashboard()}
