"""kiln-bug-15 红测丙：两路争窑互改开关，读值不得互盖成反；单轨只认真值。

双改竞态：两线程交替把开关置 1/置 0。无论最终谁赢，看板真值必须等于窑规
落库值，且入窑峰值闸行为必须与该真值同票——禁止出现“库里开、闸按关”或
“chip 绿、truth 反”的读反双改。另证快照单轨：匣旁/双写不再读旧反影轨。
"""
from __future__ import annotations

import threading

import pytest

from app.seed import 确保种子
from app.services import peaksw
from app.services import peaksw_cutover as cut
from app.services import peaksw_dualwrite as dual
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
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


def _闸行为(编号: str, 窑位: str) -> bool:
    """返回当前闸是否拦下欠峰（True=拦）。"""
    try:
        入窑服.装载(
            {
                "编号": 编号,
                "坯批编号": "BP-FIX-GATE",
                "工艺编号": "CRV-FIX-GATE",
                "窑位": 窑位,
                "实测峰值": 1170,
            }
        )
        return False
    except ValueError as exc:
        if "峰值" in str(exc):
            return True
        raise


def test_丙_争窑双改_无丢失更新_落库态与闸始终同票():
    _备料()
    障碍 = threading.Barrier(2)
    终态: list[int] = []

    def 争(写值: int):
        障碍.wait()
        for _ in range(25):
            窑规服.改("峰值预检开", str(写值))
        终态.append(窑规服.整值("峰值预检开", 0))

    t1 = threading.Thread(target=争, args=(1,))
    t0 = threading.Thread(target=争, args=(0,))
    t1.start()
    t0.start()
    t1.join()
    t0.join()

    # 双改结束后：库里只许是 0 或 1（无脏值/反影串值），且每次写入都完整落库
    assert set(终态) <= {0, 1}
    库值 = 窑规服.整值("峰值预检开", 0)
    assert peaksw.truth_flag() == 库值, "看板真值必须等于窑规落库值"

    # 静态下闸行为与开关严格同票（同事务读同一行，不存在读反双改）
    for 值 in (1, 0):
        窑规服.改("峰值预检开", str(值))
        拦 = _闸行为(f"IN-B15-C-静-{值}", f"窑位-静丙-{值}")
        assert 拦 is (值 == 1), f"静态闸行为与开关反票：开关={值}"
        assert peaksw.dashboard()["truth"] == 值


def test_丙_并发读闸_每次装载读到的开关与拒因同票():
    """并发翻转开关期间反复装载：被拦必因峰值闸、且那一刻开关确为开。"""
    _备料()
    # 每次装载会把坯批转在窑，预建独立待装坯批，排除状态干扰
    for i in range(15):
        bid = f"BP-B15-C-{i}"
        if not 坯批服.详情(bid):
            坯批服.新建(
                {"编号": bid, "釉系": "青瓷", "泥料": "高岭泥", "件数": 2}
            )
    停 = threading.Event()
    观察 = []
    锁 = threading.Lock()

    def 翻():
        v = 0
        while not 停.is_set():
            窑规服.改("峰值预检开", str(v))
            v = 1 - v

    def 装(i: int):
        try:
            入窑服.装载(
                {
                    "编号": f"IN-B15-C-竞-{i}",
                    "坯批编号": f"BP-B15-C-{i}",
                    "工艺编号": "CRV-FIX-GATE",
                    "窑位": f"窑位-竞丙-{i}",
                    "实测峰值": 1170,
                }
            )
            with 锁:
                观察.append(("放", 窑规服.整值("峰值预检开", 0)))
        except ValueError as exc:
            因 = str(exc)
            assert "峰值" in 因, f"只允许峰值闸拒因，实际：{因}"
            with 锁:
                观察.append(("拦", 窑规服.整值("峰值预检开", 0)))

    t = threading.Thread(target=翻)
    t.start()
    try:
        for i in range(15):
            装(i)
    finally:
        停.set()
        t.join()

    assert 观察, "并发装载须产生观测"
    # 每次拒因只能来自峰值闸；放行/拦停与各自观测时刻的真值不矛盾：
    # 拦的时刻开关必为开（放行时刻可能正遇上翻转，故只强约束拦停侧）
    for 结局, 真值 in 观察:
        if 结局 == "拦":
            assert 真值 == 1, f"闸拦停时开关却非开：{结局, 真值}"


def test_丙_双写切流皆读快照单轨_不碰旧反影():
    _备料()
    窑规服.改("峰值预检开", "1")
    d板 = dual.dual_board()
    c板 = cut.board()
    assert d板["truth"] == 1 and c板["truth"] == 1
    assert d板["active_read"] == "snapshot_track"
    assert c板["active_read"] == "snapshot_track"

    窑规服.改("峰值预检开", "0")
    assert dual.dual_board()["truth"] == 0
    assert cut.board()["truth"] == 0
    # 旧反影只许归档存在，禁止再被当活值读
    assert peaksw.dashboard()["active_read"] == "snapshot_track"
    with pytest.raises(AssertionError):
        # 镜像活旗：mismatch 恒 False（单轨无错位），旧实现恒 True 应红
        assert dual.mirror_live_flag("x")["mismatch"] is True


def test_丙_归档旧反影_不参与活读():
    _备料()
    snap = peaksw.reconcile_lane("kiln-bug-15 归档")
    assert snap["active_read"] == "snapshot_track"
    assert snap["truth"] == 窑规服.整值("峰值预检开", 0)
    # 归档表里保留读反影存档，但活值不再来自规则键值反影
    assert all("archive" in k for k in (r["键"] for r in snap["archive"]))
