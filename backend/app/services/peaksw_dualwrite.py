"""峰值预检开关双写（kiln-bug-15 修复）：双写轨已撤，并快照单轨。

旧实现双写两轨、读旧反影；修口取快照一路后，本模块只做单轨只读委派，
不再产生第二套活值，archive_count 仅反映归档反影条数。
"""
from __future__ import annotations

from app.services import peaksw as core


def dual_board():
    d = core.dashboard()
    d["dual_chip"] = core.panel_chip()
    d["archive_count"] = len(core.archive_rows())
    return d


def apply_dualwrite(note: str = "") -> dict:
    out = core.reconcile_lane(note or "dualwrite-retired")
    out["dual_chip"] = core.panel_chip()
    out["archive"] = core.archive_rows()
    return out


def mirror_live_flag(live: str = "") -> dict:
    """单轨下镜像即真值本身，不存在错位。"""
    return {"live_flag": live or "", "dual_chip": core.panel_chip(), "mismatch": False}
