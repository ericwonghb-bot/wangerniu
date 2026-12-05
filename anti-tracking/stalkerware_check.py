#!/usr/bin/env python3
"""安卓手机跟踪软件检查：通过 ADB 查看手机里有没有被人偷偷装了监控 / 跟踪软件。

检查内容：
  1. 已安装的应用是否在已知跟踪软件名单里（名单来自 AssoEchap/stalkerware-indicators）
  2. 开启了“无障碍”权限的应用（跟踪软件常用它读屏幕、聊天记录）
  3. 有“设备管理员”权限的应用（可防止被卸载）
  4. 能读取所有通知的应用（可看到收到的消息）
  5. 不是从应用商店安装的应用（跟踪软件通常是手动装的安装包）

用法：
  1. 电脑安装 ADB（Android platform-tools），手机打开“开发者选项 → USB 调试”，用数据线连上电脑
  2. python stalkerware_check.py
     python stalkerware_check.py --ioc ioc.yaml   # 离线使用已下载好的名单
     python stalkerware_check.py -s 序列号         # 连了多台手机时指定一台

本程序只读取信息，不会修改或删除手机上的任何东西。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import urllib.request

IOC_URL = "https://raw.githubusercontent.com/AssoEchap/stalkerware-indicators/master/ioc.yaml"
STORE_INSTALLERS = {
    "com.android.vending",            # Google Play
    "com.huawei.appmarket", "com.xiaomi.market", "com.oppo.market", "com.heytap.market",
    "com.bbk.appstore", "com.sec.android.app.samsungapps", "com.tencent.android.qqdownloader",
    "com.meizu.mstore", "com.hihonor.appmarket", "com.amazon.venezia", "org.fdroid.fdroid",
}


# ---------- 跟踪软件名单 ----------

def parse_ioc(text: str) -> dict[str, str]:
    """解析 ioc.yaml，返回 {包名: 跟踪软件名称}。不依赖 PyYAML。"""
    result: dict[str, str] = {}
    name = None
    in_packages = False
    for line in text.splitlines():
        m = re.match(r"^-\s*name\s*:\s*(.+)$", line)
        if m:
            name, in_packages = m.group(1).strip().strip("'\""), False
            continue
        m = re.match(r"^\s+([A-Za-z0-9_]+)\s*:", line)
        if m:
            in_packages = m.group(1) == "packages"
            continue
        m = re.match(r"^\s+- (.+)$", line)
        if in_packages and m and name:
            result[m.group(1).strip().strip("'\"")] = name
    return result


def load_ioc(path: str | None) -> dict[str, str]:
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ioc.yaml")
    if path:
        with open(path, encoding="utf-8") as f:
            return parse_ioc(f.read())
    try:
        with urllib.request.urlopen(IOC_URL, timeout=30) as r:
            text = r.read().decode("utf-8")
        with open(cache, "w", encoding="utf-8") as f:
            f.write(text)
        return parse_ioc(text)
    except OSError as e:
        if os.path.exists(cache):
            print(f"（下载最新名单失败：{e}，改用本地缓存 {cache}）")
            with open(cache, encoding="utf-8") as f:
                return parse_ioc(f.read())
        sys.exit(f"无法下载跟踪软件名单：{e}\n可以手动下载 {IOC_URL} 后用 --ioc 指定。")


# ---------- 读取手机信息 ----------

class Adb:
    def __init__(self, serial: str | None = None):
        self.base = ["adb"] + (["-s", serial] if serial else [])

    def shell(self, *cmd: str) -> str:
        try:
            r = subprocess.run(self.base + ["shell", *cmd], capture_output=True, text=True, timeout=60)
        except FileNotFoundError:
            sys.exit("找不到 adb。请先安装 Android platform-tools，并把 adb 加入 PATH。")
        if r.returncode != 0:
            sys.exit(f"ADB 执行失败：{(r.stderr or r.stdout).strip()}\n"
                     "请确认手机已用数据线连接、开启 USB 调试，并在手机上点了“允许”。")
        return r.stdout


def parse_packages(out: str) -> dict[str, str | None]:
    """解析 `pm list packages -i` 的输出，返回 {包名: 安装来源}。"""
    pkgs: dict[str, str | None] = {}
    for line in out.splitlines():
        m = re.match(r"package:(\S+)(?:\s+installer=(\S+))?", line.strip())
        if m:
            inst = m.group(2)
            pkgs[m.group(1)] = None if inst in (None, "null") else inst
    return pkgs


def parse_component_list(out: str) -> list[str]:
    """解析 settings 里用冒号分隔的组件列表，返回包名列表。"""
    out = out.strip()
    if not out or out == "null":
        return []
    return sorted({c.split("/")[0] for c in out.split(":") if c})


def parse_device_admins(out: str) -> list[str]:
    return sorted(set(re.findall(r"ComponentInfo\{([^/}]+)/", out)))


# ---------- 检查与报告 ----------

def check(adb: Adb, ioc: dict[str, str]) -> list[tuple[str, str, str]]:
    """返回发现列表：(级别, 包名, 说明)。级别：高 / 中 / 低。"""
    findings: list[tuple[str, str, str]] = []
    all_pkgs = parse_packages(adb.shell("pm", "list", "packages", "-i"))
    third = parse_packages(adb.shell("pm", "list", "packages", "-3", "-i"))

    for pkg in all_pkgs:
        if pkg in ioc:
            findings.append(("高", pkg, f"已知跟踪软件：{ioc[pkg]}"))

    for pkg in parse_component_list(adb.shell("settings", "get", "secure", "enabled_accessibility_services")):
        if pkg in third:
            findings.append(("中", pkg, "开启了无障碍权限（能读取屏幕内容和操作手机）"))

    for pkg in parse_device_admins(adb.shell("dumpsys", "device_policy")):
        if pkg in third:
            findings.append(("中", pkg, "有设备管理员权限（可阻止被卸载）"))

    for pkg in parse_component_list(adb.shell("settings", "get", "secure", "enabled_notification_listeners")):
        if pkg in third:
            findings.append(("中", pkg, "能读取所有通知（可看到收到的消息）"))

    for pkg, inst in third.items():
        if inst not in STORE_INSTALLERS:
            findings.append(("低", pkg, f"不是从应用商店安装的（安装来源：{inst or '未知/手动安装'}）"))

    order = {"高": 0, "中": 1, "低": 2}
    return sorted(findings, key=lambda f: (order[f[0]], f[1]))


def report(findings: list[tuple[str, str, str]]) -> str:
    lines = ["\n======== 检查结果 ========"]
    if not findings:
        lines.append("没有发现可疑应用。")
    for level, pkg, why in findings:
        lines.append(f"[{level}] {pkg}\n      {why}")
    high = sum(1 for f in findings if f[0] == "高")
    mid = sum(1 for f in findings if f[0] == "中")
    lines.append(f"\n高风险 {high} 个，需留意 {mid} 个。")
    lines.append("说明：‘中’‘低’只是提示，很多正常应用（密码管理器、手环、输入法等）也会有这些权限，"
                 "请对照自己是否认识、是否自己安装。")
    if high or mid:
        lines.append("如果怀疑有人在监控你：先不要急着卸载（对方可能会察觉，证据也会丢失），"
                     "先截图留证，用另一部安全的手机联系信任的人、警方或反家暴援助机构。")
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description="检查安卓手机上有没有跟踪 / 监控软件（通过 ADB，只读）")
    p.add_argument("-s", "--serial", help="连接了多台设备时，指定设备序列号")
    p.add_argument("--ioc", help="使用本地的 ioc.yaml 名单文件，不联网下载")
    args = p.parse_args()
    ioc = load_ioc(args.ioc)
    print(f"已载入跟踪软件名单：{len(ioc)} 个包名。正在检查手机……")
    print(report(check(Adb(args.serial), ioc)))


if __name__ == "__main__":
    main()
