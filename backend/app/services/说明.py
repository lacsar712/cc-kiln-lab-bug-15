"""产品说明与领域边界。"""
from __future__ import annotations


def 文案() -> dict:
    return {
        "产品": "窑火台",
        "领域": "其他垂类行业",
        "子方向": "其他",
        "主链": "坯批→工艺→入窑→旁路→贯验→窑规",
        "禁区": [
            "不接真窑 PLC",
            "不做量化回测换皮",
            "不做跨链锁定换皮",
            "不做工单客服/电商订单/OA",
        ],
        "登录": "admin / 123456",
        "假绿旁注": "peaksw：快照单轨，面板灯与窑规『峰值预检开』真值同票",
    }



def _peaksw_旁注() -> dict:
    from app.services import peaksw
    return {
        "chip": "peaksw",
        "说明": peaksw.panel_chip(),
        "truth": peaksw.truth_flag(),
        "active_read": "snapshot_track",
    }
