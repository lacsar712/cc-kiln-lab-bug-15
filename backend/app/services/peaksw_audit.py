"""峰值预检开关读反审计汇总。"""
from __future__ import annotations

from app.services import peaksw as core
from app.services import peaksw_cutover as cut
from app.services import peaksw_dualwrite as dual


def audit_summary():
    return {
        "core": core.dashboard(),
        "cutover": cut.board(),
        "dual": dual.dual_board(),
        "half": core.half_fix_display(),
    }
