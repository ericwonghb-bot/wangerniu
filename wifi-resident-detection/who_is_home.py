#!/usr/bin/env python3
"""谁在家：扫描局域网，按住户手机的 MAC 地址判断谁在家。

只用 Python 标准库，可在 Linux / macOS / Windows 上运行。

用法：
    python who_is_home.py scan             列出局域网里所有设备，帮你找到每个人手机的 MAC
    python who_is_home.py once             检查一次，打印谁在家
    python who_is_home.py watch            持续监测，有人到家/离家时打印并写入日志
    可加 -c 指定配置文件（默认 config.json）
"""

from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import platform
import re
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

SYSTEM = platform.system()  # "Linux" / "Darwin" / "Windows"

DEFAULT_CONFIG = {
    "subnet": "auto",
    "scan_interval_seconds": 60,
    "away_after_minutes": 10,
    "state_file": "state.json",
    "event_log": "events.csv",
    "residents": [],
}

_MAC_RE = re.compile(r"([0-9a-fA-F]{1,2}(?:[:-][0-9a-fA-F]{1,2}){5})")
_IP_RE = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})")


# ---------------------------------------------------------------- 工具函数

def normalize_mac(mac: str) -> str:
    """统一 MAC 格式为 aa:bb:cc:dd:ee:ff（macOS 会省略前导 0，Windows 用 -）。"""
    parts = re.split(r"[:-]", mac.strip())
    if len(parts) != 6:
        raise ValueError(f"不是合法的 MAC 地址: {mac!r}")
    return ":".join(p.zfill(2).lower() for p in parts)


def is_unicast_device_mac(mac: str) -> bool:
    """过滤掉广播、组播等不是真实设备的地址。"""
    first = int(mac.split(":")[0], 16)
    return mac not in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00") and not first & 1


def local_ip() -> str:
    """取本机在局域网中的 IP（不会真的发包）。"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    finally:
        s.close()


def resolve_subnet(value: str) -> ipaddress.IPv4Network:
    if value and value != "auto":
        return ipaddress.ip_network(value, strict=False)
    # 家用路由器绝大多数是 /24，例如 192.168.1.x
    return ipaddress.ip_network(f"{local_ip()}/24", strict=False)


# ---------------------------------------------------------------- 扫描

def ping(ip: str, timeout_s: float = 1.0) -> bool:
    if SYSTEM == "Windows":
        cmd = ["ping", "-n", "1", "-w", str(int(timeout_s * 1000)), ip]
    elif SYSTEM == "Darwin":
        cmd = ["ping", "-c", "1", "-W", str(int(timeout_s * 1000)), ip]
    else:
        cmd = ["ping", "-c", "1", "-W", str(max(1, int(timeout_s))), ip]
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=timeout_s + 2).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def poke(ip: str) -> None:
    """发一个 UDP 小包，迫使系统做 ARP 解析。
    很多手机（尤其 iPhone）不回 ping，但一定会回 ARP。"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.sendto(b"\x00", (ip, 9))  # 9 = discard 端口
    except OSError:
        pass


def parse_ip_neigh(text: str) -> dict[str, tuple[str, bool]]:
    """解析 Linux `ip neigh` 输出 -> {mac: (ip, 是否刚确认在线)}。"""
    result: dict[str, tuple[str, bool]] = {}
    for line in text.splitlines():
        m = re.match(r"(\S+) .*lladdr (\S+) (.*)$", line.strip())
        if not m or ":" in m.group(1):  # 跳过 IPv6
            continue
        ip, mac, states = m.group(1), normalize_mac(m.group(2)), m.group(3).split()
        if "FAILED" in states or "INCOMPLETE" in states or not is_unicast_device_mac(mac):
            continue
        fresh = "REACHABLE" in states
        prev = result.get(mac)
        if prev is None or (fresh and not prev[1]):
            result[mac] = (ip, fresh)
    return result


def parse_arp_a(text: str) -> dict[str, tuple[str, bool]]:
    """解析 macOS / Windows 的 `arp -a` 输出 -> {mac: (ip, False)}。
    这两个系统的 ARP 表不区分新旧条目，所以标记为未确认。"""
    result: dict[str, tuple[str, bool]] = {}
    for line in text.splitlines():
        if "incomplete" in line.lower():
            continue
        ip_m, mac_m = _IP_RE.search(line), _MAC_RE.search(line)
        if not ip_m or not mac_m:
            continue
        mac = normalize_mac(mac_m.group(1))
        if is_unicast_device_mac(mac):
            result.setdefault(mac, (ip_m.group(1), False))
    return result


def parse_proc_net_arp(text: str) -> dict[str, tuple[str, bool]]:
    """解析 Linux /proc/net/arp。它不区分新旧条目，所以全部视为在线。"""
    result: dict[str, tuple[str, bool]] = {}
    for line in text.splitlines()[1:]:
        cols = line.split()
        if len(cols) < 4 or cols[2] != "0x2":  # 0x2 = 已解析
            continue
        mac = normalize_mac(cols[3])
        if is_unicast_device_mac(mac):
            result.setdefault(mac, (cols[0], True))
    return result


def read_arp_table() -> dict[str, tuple[str, bool]]:
    if SYSTEM == "Linux":
        try:
            out = subprocess.run(["ip", "-4", "neigh"], capture_output=True, text=True).stdout
            return parse_ip_neigh(out)
        except OSError:
            try:
                return parse_proc_net_arp(Path("/proc/net/arp").read_text())
            except OSError:
                pass
    try:
        out = subprocess.run(["arp", "-a"], capture_output=True, text=True).stdout
    except OSError:
        sys.exit("找不到 arp / ip 命令，无法读取 ARP 表。")
    return parse_arp_a(out)


def scan(subnet: ipaddress.IPv4Network) -> dict[str, str]:
    """扫描一次网段，返回此刻在线的设备 {mac: ip}。"""
    hosts = [str(h) for h in subnet.hosts()]
    for ip in hosts:
        poke(ip)
    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:
        answered = {ip for ip, ok in zip(hosts, pool.map(ping, hosts)) if ok}
    time.sleep(1)  # 等 ARP 回复写进表

    online: dict[str, str] = {}
    for mac, (ip, fresh) in read_arp_table().items():
        if ipaddress.ip_address(ip) not in subnet:
            continue
        # Linux 能区分 ARP 新旧条目；其他系统只能把表里的设备都算上，
        # 由 away_after_minutes 宽限期来消化残留条目带来的延迟。
        if fresh or ip in answered or SYSTEM != "Linux":
            online[mac] = ip
    return online


# ---------------------------------------------------------------- 配置与状态

def load_config(path: Path) -> dict:
    if not path.exists():
        sys.exit(f"找不到配置文件 {path}。请先复制 config.example.json 为 config.json 并填写。")
    cfg = {**DEFAULT_CONFIG, **json.loads(path.read_text(encoding="utf-8"))}
    for r in cfg["residents"]:
        r["macs"] = [normalize_mac(m) for m in r.get("macs", [])]
    return cfg


def load_state(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def save_state(path: Path, state: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def update_state(state: dict, residents: list[dict], online: dict[str, str],
                 now: float, away_after_s: float) -> list[tuple[str, str]]:
    """根据本次扫描更新每个人的状态，返回变化事件 [(名字, "到家"/"离家")]。"""
    events = []
    for r in residents:
        name = r["name"]
        s = state.setdefault(name, {"home": None, "last_seen": None, "first_check": now})
        seen = any(mac in online for mac in r["macs"])
        if seen:
            s["last_seen"] = now
            s["ip"] = next(online[m] for m in r["macs"] if m in online)
            if s["home"] is not True:
                if s["home"] is False:
                    events.append((name, "到家"))
                s["home"] = True
        else:
            # 从没见过的人，也要等满宽限期才判定不在家，避免手机刚好休眠造成误判
            ref = s["last_seen"] or s.get("first_check", now)
            gone_long = now - ref >= away_after_s
            if s["home"] is not False and gone_long:
                if s["home"] is True:
                    events.append((name, "离家"))
                s["home"] = False
    return events


def fmt_time(ts: float | None) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S") if ts else "从未"


def print_status(state: dict, residents: list[dict]) -> None:
    for r in residents:
        s = state.get(r["name"], {})
        mark = {True: "🏠 在家", False: "🚶 不在家"}.get(s.get("home"), "❔ 未知")
        print(f"  {r['name']:<8} {mark:<8} 最后看到: {fmt_time(s.get('last_seen'))}")


def append_events(path: Path, events: list[tuple[str, str]], now: float) -> None:
    new = not path.exists()
    with path.open("a", encoding="utf-8-sig" if new else "utf-8") as f:
        if new:
            f.write("时间,住户,事件\n")
        for name, ev in events:
            f.write(f"{fmt_time(now)},{name},{ev}\n")


# ---------------------------------------------------------------- 命令

def cmd_scan(args) -> None:
    subnet = resolve_subnet(args.subnet or "auto")
    print(f"正在扫描 {subnet} ...（约 10~30 秒）")
    online = scan(subnet)
    known = {}
    if Path(args.config).exists():
        for r in load_config(Path(args.config))["residents"]:
            for m in r["macs"]:
                known[m] = r["name"]
    print(f"\n发现 {len(online)} 台设备：\n")
    print(f"  {'IP':<16}{'MAC':<19}{'主机名':<28}已登记住户")
    for mac, ip in sorted(online.items(), key=lambda x: ipaddress.ip_address(x[1])):
        try:
            host = socket.gethostbyaddr(ip)[0]
        except OSError:
            host = "-"
        print(f"  {ip:<16}{mac:<19}{host[:26]:<28}{known.get(mac, '')}")
    print("\n提示：手机开关一下 Wi-Fi，再扫一次，新出现的那台就是它。")


def check(cfg: dict, state_path: Path, log_path: Path) -> tuple[list[tuple[str, str]], dict]:
    subnet = resolve_subnet(cfg["subnet"])
    now = time.time()
    state = load_state(state_path)
    online = scan(subnet)
    events = update_state(state, cfg["residents"], online, now,
                          cfg["away_after_minutes"] * 60)
    save_state(state_path, state)
    if events:
        append_events(log_path, events, now)
    return events, state


def cmd_once(args) -> None:
    cfg = load_config(Path(args.config))
    _, state = check(cfg, Path(cfg["state_file"]), Path(cfg["event_log"]))
    print(f"[{fmt_time(time.time())}] 当前状态：")
    print_status(state, cfg["residents"])


def cmd_watch(args) -> None:
    cfg = load_config(Path(args.config))
    if not cfg["residents"]:
        sys.exit("配置里还没有住户，请先用 scan 找到 MAC 并填进 config.json。")
    print(f"开始监测 {len(cfg['residents'])} 位住户，每 {cfg['scan_interval_seconds']} 秒扫描一次，"
          f"连续 {cfg['away_after_minutes']} 分钟看不到才算离家。按 Ctrl+C 停止。\n")
    first = True
    while True:
        events, state = check(cfg, Path(cfg["state_file"]), Path(cfg["event_log"]))
        for name, ev in events:
            print(f"[{fmt_time(time.time())}] {name} {ev}")
        if first:
            print_status(state, cfg["residents"])
            first = False
        time.sleep(cfg["scan_interval_seconds"])


def main() -> None:
    p = argparse.ArgumentParser(description="按手机 Wi-Fi 判断哪个住户在家")
    p.add_argument("-c", "--config", default="config.json", help="配置文件路径")
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("scan", help="列出局域网所有设备")
    sp.add_argument("--subnet", help="要扫描的网段，如 192.168.1.0/24（默认自动）")
    sub.add_parser("once", help="检查一次")
    sub.add_parser("watch", help="持续监测")
    args = p.parse_args()
    try:
        {"scan": cmd_scan, "once": cmd_once, "watch": cmd_watch}[args.cmd](args)
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
