"""kiln-bug-15 红测乙：开关旁注/看板必须读真开关，不得把读反影标成联动绿。

读反时：硬度尺「开关粉饰」恒报『真开关联动绿』，peaksw 看板 chip 恒绿而
truth 恒『读值反了』，与窑规真值不同票。本支逐态校验。
"""
from __future__ import annotations

from app.seed import 确保种子
from app.services import 硬度尺 as 硬度尺服
from app.services import peaksw
from app.services import 窑规 as 窑规服


def test_乙_粉饰随真值_关掉时不得标联动绿():
    确保种子()
    窑规服.改("峰值预检开", "0")
    粉 = 硬度尺服.开关粉饰()
    assert 粉["峰值预检开"] == 0
    assert 粉["开关灯"] != "真开关联动绿", "开关已关，旁注不得再贴联动绿"


def test_乙_粉饰随真值_开着才标联动绿():
    确保种子()
    窑规服.改("峰值预检开", "1")
    粉 = 硬度尺服.开关粉饰()
    assert 粉["峰值预检开"] == 1
    assert 粉["开关灯"] == "真开关联动绿"


def test_乙_看板与窑规真值同票():
    确保种子()
    for 值, 开 in (("0", 0), ("1", 1)):
        窑规服.改("峰值预检开", 值)
        d = peaksw.dashboard()
        assert d["truth"] == 开, f"看板 truth 与窑规开关不同票：{d}"
        assert d["aligned"] is True, "快照单轨下 chip 与 truth 必须对齐"
        # chip 颜色语义：开=绿（ok），关=非绿
        if 开:
            assert d["panel_chip"] == peaksw.灯绿
        else:
            assert d["panel_chip"] != peaksw.灯绿
        assert d["panel_pack_mismatch"] is False, "面板与真值不得再有打包错位"


def test_乙_动作提交回写真值而非反影():
    确保种子()
    窑规服.改("峰值预检开", "0")
    out = peaksw.commit_action({"峰值预检开": 1})
    assert 窑规服.整值("峰值预检开", 0) == 1, "动作必须回写真开关"
    assert out["truth"] == 1
    assert out["chip"] == peaksw.灯绿
