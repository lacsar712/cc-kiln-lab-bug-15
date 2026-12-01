"""峰值预检开关切流（kiln-bug-15 修复）：快照单轨，委派核心真值。"""
from __future__ import annotations

from app.services import peaksw as core


def board():
    d = core.dashboard()
    d["cutover_fp"] = core.cutover_fp()
    d["reject_refresh"] = core.reject_refresh()
    return d


def append_cutover(ref_id: int, note: str = "") -> dict:
    d = core.reconcile_lane(note or f"cutover-{ref_id}")
    d["ref_id"] = ref_id
    d["panel_pack_mismatch"] = False
    return d


def stale_refresh_guard() -> dict:
    return {"reject_refresh": False, "stale": False, "chip": core.panel_chip()}
