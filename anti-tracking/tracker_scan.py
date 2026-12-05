#!/usr/bin/env python3
"""蓝牙追踪器扫描：发现一直跟着你的 AirTag / SmartTag / Tile / 谷歌 Find My 追踪器。

原理：追踪器会不停广播蓝牙信号。本程序反复扫描，记录每个追踪器出现的时间和地点；
同一个追踪器在较长时间里一直出现，或在你换了地方之后还在，就提示“可能在跟踪你”。

用法：
    pip install bleak
    python tracker_scan.py                 # 持续扫描，默认 15 分钟以上算“一直跟着”
    python tracker_scan.py --minutes 10    # 调整阈值
    python tracker_scan.py --log scan.csv  # 同时把每次发现写进 CSV

扫描时每换一个地方（上车、到公司、回家）就按一下回车，程序会记下“新地点”。
在两个以上地点都出现的追踪器最可疑。
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import sys
import threading
import time
from dataclasses import dataclass, field

APPLE = 0x004C


def _uuid16(u: str) -> str:
    """把 128 位 UUID 字符串取出 16 位短 UUID（小写 4 位十六进制）。"""
    u = u.lower()
    if len(u) == 36 and u.endswith("-0000-1000-8000-00805f9b34fb"):
        return u[4:8]
    return u[-4:] if len(u) <= 6 else u


def classify(manufacturer_data: dict[int, bytes] | None,
             service_data: dict[str, bytes] | None,
             service_uuids: list[str] | None) -> tuple[str, bool] | None:
    """根据广播内容判断是不是追踪器。

    返回 (类型说明, 是否处于“离开主人”状态)；不是追踪器返回 None。
    “离开主人”状态的追踪器才可能被人拿来跟踪别人，风险更高。
    """
    manufacturer_data = manufacturer_data or {}
    sd = {_uuid16(k): v for k, v in (service_data or {}).items()}
    su = {_uuid16(u) for u in (service_uuids or [])}

    apple = manufacturer_data.get(APPLE)
    if apple and len(apple) >= 2 and apple[0] == 0x12:
        # 0x12 = Find My 离线查找广播；长度 0x19 为“与主人分离”模式
        separated = apple[1] == 0x19
        return ("苹果 Find My 设备（AirTag 等）", separated)

    if "fd5a" in sd or "fd5a" in su:
        return ("三星 SmartTag", True)

    if "feaa" in sd and sd["feaa"][:1] in (b"\x40", b"\x41"):
        # 谷歌 Find My Device 网络：0x41 表示开启了“防止不明跟踪”的分离模式
        return ("谷歌 Find My Device 追踪器", sd["feaa"][:1] == b"\x41")

    if su & {"feed", "feec"} or {"feed", "feec"} & set(sd):
        return ("Tile 追踪器", True)

    if su & {"fe33", "fe65"} or {"fe33", "fe65"} & set(sd):
        return ("Chipolo 追踪器", True)

    return None


@dataclass
class Sighting:
    address: str
    kind: str
    separated: bool
    first_seen: float
    last_seen: float
    count: int = 0
    rssi: int = -100
    locations: set[int] = field(default_factory=set)

    def minutes(self) -> float:
        return (self.last_seen - self.first_seen) / 60


class Tracker:
    """记录所有追踪器的出现情况，并判断哪些可能在跟着你。"""

    def __init__(self, min_minutes: float = 15, min_count: int = 3):
        self.min_minutes = min_minutes
        self.min_count = min_count
        self.location = 1
        self.devices: dict[str, Sighting] = {}
        self.alerted: set[str] = set()

    def new_location(self) -> int:
        self.location += 1
        return self.location

    def see(self, address: str, kind: str, separated: bool, rssi: int, now: float | None = None) -> Sighting:
        now = time.time() if now is None else now
        s = self.devices.get(address)
        if s is None:
            s = self.devices[address] = Sighting(address, kind, separated, now, now)
        s.last_seen = now
        s.count += 1
        s.rssi = rssi
        s.separated = s.separated or separated
        s.locations.add(self.location)
        return s

    def is_following(self, s: Sighting) -> bool:
        if s.count < self.min_count:
            return False
        return len(s.locations) >= 2 or s.minutes() >= self.min_minutes

    def new_alerts(self) -> list[Sighting]:
        out = []
        for addr, s in self.devices.items():
            if addr not in self.alerted and self.is_following(s):
                self.alerted.add(addr)
                out.append(s)
        return out


def distance_hint(rssi: int) -> str:
    if rssi >= -60:
        return "很近（1 米内）"
    if rssi >= -75:
        return "较近（几米内）"
    return "较远"


def render(tr: Tracker) -> str:
    rows = sorted(tr.devices.values(), key=lambda s: (not tr.is_following(s), -s.minutes()))
    lines = [f"\n=== {time.strftime('%H:%M:%S')}  当前地点 #{tr.location}  发现追踪器 {len(rows)} 个 ==="]
    for s in rows:
        flag = "⚠ 可能在跟着你" if tr.is_following(s) else ("离开主人" if s.separated else "在主人身边")
        lines.append(f"{flag:<10} {s.kind:<22} {s.address}  已出现 {s.minutes():5.1f} 分钟 "
                     f"/ {s.count} 次 / {len(s.locations)} 个地点  信号 {s.rssi} dBm（{distance_hint(s.rssi)}）")
    if not rows:
        lines.append("附近没有发现追踪器。")
    return "\n".join(lines)


def _stdin_watcher(tr: Tracker) -> None:
    for _ in sys.stdin:
        n = tr.new_location()
        print(f"\n>>> 已记为新地点 #{n}。在多个地点都出现的追踪器最可疑。")


async def run(args: argparse.Namespace) -> None:
    try:
        from bleak import BleakScanner
    except ImportError:
        sys.exit("缺少 bleak：请先运行  pip install bleak")

    tr = Tracker(args.minutes, args.min_count)
    log = None
    if args.log:
        f = open(args.log, "a", newline="", encoding="utf-8")
        log = csv.writer(f)
        if f.tell() == 0:
            log.writerow(["time", "address", "kind", "separated", "rssi", "location"])

    def on_adv(device, adv):
        r = classify(adv.manufacturer_data, adv.service_data, adv.service_uuids)
        if not r:
            return
        kind, separated = r
        tr.see(device.address, kind, separated, adv.rssi)
        if log:
            log.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), device.address, kind, separated, adv.rssi, tr.location])

    threading.Thread(target=_stdin_watcher, args=(tr,), daemon=True).start()
    print("开始扫描附近的蓝牙追踪器。换地方时按回车；按 Ctrl+C 结束。")
    async with BleakScanner(on_adv):
        while True:
            await asyncio.sleep(args.interval)
            print(render(tr))
            for s in tr.new_alerts():
                print(f"\a\n!!! 注意：{s.kind} {s.address} 已经跟了你 {s.minutes():.0f} 分钟、"
                      f"{len(s.locations)} 个地点。信号{distance_hint(s.rssi)}。"
                      "请检查包、衣服口袋和车辆；如确认被跟踪，先拍照留证再报警。")


def main() -> None:
    p = argparse.ArgumentParser(description="扫描并发现一直跟着你的蓝牙追踪器")
    p.add_argument("--minutes", type=float, default=15, help="出现多少分钟以上算一直跟着（默认 15）")
    p.add_argument("--min-count", type=int, default=3, help="至少被扫到多少次才判断（默认 3）")
    p.add_argument("--interval", type=float, default=30, help="多少秒刷新一次结果（默认 30）")
    p.add_argument("--log", help="把每次发现写进这个 CSV 文件")
    args = p.parse_args()
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
