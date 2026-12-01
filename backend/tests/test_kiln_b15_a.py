"""kiln-bug-15 红测甲：峰值预检开着，欠峰装载必须被闸拒，且拒因可见。

事故链：夹具键「峰值预检开关」置开 → 欠峰装载（实测 1170 < 窑规 1180，
但处于工艺峰 1190 的容差带内）→ 只有硬闸能拦。读反时按关闭行为放行，
本支亮红。
"""
from __future__ import annotations

import pytest

from app.seed import 确保种子
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
from app.services import 夹具 as 夹具服
from app.services import 窑规 as 窑规服


def _备料():
    确保种子()
    if not 坯批服.详情("BP-FIX-GATE"):
        坯批服.新建(
            {"编号": "BP-FIX-GATE", "釉系": "青瓷", "泥料": "高岭泥", "件数": 6}
        )
    if not 工艺服.详情("CRV-FIX-GATE"):
        工艺服.新建(
            {
                "编号": "CRV-FIX-GATE",
                "名称": "夹具闸验",
                "峰值温度": 1190,
                "保温分钟": 40,
                "升温斜率": 2.0,
                "最低硬度": 7.0,
            }
        )


def _开着开关():
    _备料()
    窑规服.改("峰值预检开", "1")
    assert 窑规服.整值("峰值预检开", 0) == 1


def test_甲_开着峰值预检_欠峰装载必拒():
    _开着开关()
    with pytest.raises(ValueError, match="峰值"):
        入窑服.装载(
            {
                "编号": "IN-B15-A1",
                "坯批编号": "BP-FIX-GATE",
                "工艺编号": "CRV-FIX-GATE",
                "窑位": "窑位-红甲",
                "实测峰值": 1170,
            }
        )


def test_甲_夹具事故_开着欠峰被拦且拒因可见():
    _开着开关()
    事故 = 夹具服.造峰值闸事故()
    assert 事故["开关真值"] == 1, "夹具键必须先把峰值预检开关置开"
    assert 事故["结果"] == "已拦住", f"开着预检仍放行欠峰：{事故}"
    assert 事故["错误"] and "峰值" in 事故["错误"], "拒因必须可见且指向峰值"


def test_甲_关掉预检_同批欠峰放行_证明闸由真值驱动():
    _备料()
    窑规服.改("峰值预检开", "0")
    批 = 入窑服.装载(
        {
            "编号": "IN-B15-A2",
            "坯批编号": "BP-FIX-GATE",
            "工艺编号": "CRV-FIX-GATE",
            "窑位": "窑位-红甲关",
            "实测峰值": 1170,
        }
    )
    assert 批["状态"] == "在窑"
