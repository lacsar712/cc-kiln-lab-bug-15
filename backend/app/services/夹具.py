"""离线夹具：读 fixtures 造事故样本。"""
from __future__ import annotations

import json
from pathlib import Path

from app.db import 夹具目录
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
from app.services import 旁路 as 旁路服


def _读(名: str) -> dict:
    path = Path(夹具目录) / 名
    if not path.is_file():
        raise ValueError(f"夹具不存在：{名}")
    return json.loads(path.read_text(encoding="utf-8"))


def 装正常() -> dict:
    data = _读("入窑样例_正常.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    return 入窑服.装载(data["装载"])


def 造色差旁路() -> dict:
    data = _读("入窑样例_色差旁路.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    批 = 入窑服.装载(data["装载"])
    匣 = 旁路服.入匣(data["旁路"])
    return {"入窑": 批, "旁路": 匣}


def 造峰值不足() -> dict:
    """夹具意图：装载应被窑规峰值拦住。"""
    data = _读("入窑样例_峰值不足.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    try:
        入窑服.装载(data["装载"])
        return {"结果": "未拦住", "错误": None}
    except ValueError as exc:
        return {"结果": "已拦住", "错误": str(exc)}


def 造峰值闸事故(前缀: str = "") -> dict:
    """kiln-bug-15：开着峰值预检开关，再装欠峰批，闸须以窑规拒因拦停。

    实测 1170 高于工艺峰 1190 的容差线（1170=1190-20，未超容差），
    只可能被窑规「最低峰值温度 1180」硬闸拦；若放行即开关读反。
    前缀用于多次造事故时隔离独立坯批/入窑编号。
    """
    from app.services import 窑规 as 窑规服

    data = _读("入窑样例_峰值闸开.json")
    if 前缀:
        data = json.loads(json.dumps(data, ensure_ascii=False))
        data["坯批编号"] = f"{前缀}{data['坯批编号']}"
        data["工艺编号"] = f"{前缀}{data['工艺编号']}"
        data["坯批"]["编号"] = data["坯批编号"]
        data["工艺"]["编号"] = data["工艺编号"]
        data["装载"]["编号"] = f"{前缀}{data['装载']['编号']}"
        data["装载"]["坯批编号"] = data["坯批编号"]
        data["装载"]["工艺编号"] = data["工艺编号"]
        data["装载"]["窑位"] = f"{前缀}{data['装载']['窑位']}"
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    开 = 窑规服.整值("峰值预检开", 1)
    try:
        批 = 入窑服.装载(data["装载"])
        return {"结果": "未拦住", "错误": None, "开关真值": 开, "入窑": 批}
    except ValueError as exc:
        return {"结果": "已拦住", "错误": str(exc), "开关真值": 开}
