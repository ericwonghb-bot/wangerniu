#!/usr/bin/env python3
"""Wi-Fi 感知：不用手机，靠 Wi-Fi 信号被人体扰动的程度，判断屋里有没有人，并（实验性地）猜是谁。

数据来源：一块运行 firmware/csi_sender 的 ESP32，通过 USB 串口输出 CSI（信道状态信息）。

命令：
    python wifi_sense.py ports                                   列出电脑上的串口
    python wifi_sense.py calibrate --port COM3                   屋里没人时校准（约 60 秒）
    python wifi_sense.py monitor   --port COM3                   实时监测有没有人
    python wifi_sense.py record    --port COM3 --label 爸爸      录一段某人在屋里的数据（训练用）
    python wifi_sense.py train                                   用录好的数据训练「认人」模型
    python wifi_sense.py monitor   --port COM3 --identify        监测，同时猜是谁（实验性）

所有带 --port 的命令也可以用 --file 录音文件.txt 回放已录好的数据。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator

import numpy as np

N_SUB = 64          # 只用 LLTF 的 64 个子载波，各种固件输出都包含这一段
WINDOW = 50         # 每个分析窗口的包数（约 2 秒）
STEP = 25           # 窗口每次前移的包数（约 1 秒出一次结果）
MIN_AMP = 1.0       # 平均幅度低于这个值的子载波（保护带、直流）不参与计算

_TS_RE = re.compile(r"^(\d{9,}\.\d+)\s")
_LIST_RE = re.compile(r"\[([-\d,\s]+)\]")


# ================================================================ 解析

def parse_line(line: str) -> np.ndarray | None:
    """从一行串口输出中解析出 64 个子载波的幅度。不是 CSI 数据行就返回 None。

    兼容本项目固件、乐鑫 esp-csi 的 csi_recv_router 示例、ESP32-CSI-Tool。
    ESP32 的原始数据是成对的 (虚部, 实部)，幅度 = sqrt(虚部² + 实部²)。
    """
    if "CSI_DATA" not in line:
        return None
    m = _LIST_RE.search(line)
    if not m:
        return None
    vals = [int(v) for v in re.split(r"[,\s]+", m.group(1).strip()) if v]
    if len(vals) < 2 * N_SUB:
        return None
    iq = np.asarray(vals[: 2 * N_SUB], dtype=np.float32).reshape(N_SUB, 2)
    return np.hypot(iq[:, 0], iq[:, 1])


def line_timestamp(line: str) -> float | None:
    m = _TS_RE.match(line)
    return float(m.group(1)) if m else None


# ================================================================ 数据源

def serial_lines(port: str, baud: int) -> Iterator[str]:
    try:
        import serial  # pyserial
    except ImportError:
        sys.exit("缺少 pyserial，请先运行：pip install -r requirements.txt")
    try:
        ser = serial.Serial(port, baud, timeout=1)
    except serial.SerialException as e:
        sys.exit(f"打不开串口 {port}：{e}\n（Arduino 的串口监视器开着的话请先关掉）")
    with ser:
        while True:
            raw = ser.readline()
            if raw:
                yield raw.decode("ascii", errors="ignore").strip()


def file_lines(path: Path) -> Iterator[str]:
    with path.open(encoding="utf-8", errors="ignore") as f:
        for line in f:
            yield line.strip()


def csi_stream(lines: Iterable[str], live: bool, rate: float = 25.0) -> Iterator[tuple[float, np.ndarray]]:
    """把文本行变成 (时间, 幅度) 序列。实时串口用当前时间；文件用录制时的时间戳，
    没有时间戳就按 rate（包/秒）推算。"""
    n = 0
    for line in lines:
        amp = parse_line(line)
        if amp is None:
            if live and line.startswith("#"):
                print(f"  ESP32: {line[1:].strip()}")
            continue
        t = time.time() if live else (line_timestamp(line) or n / rate)
        n += 1
        yield t, amp


def windows(stream: Iterable[tuple[float, np.ndarray]],
            size: int = WINDOW, step: int = STEP) -> Iterator[tuple[float, np.ndarray]]:
    """滑动窗口，产出 (窗口结束时间, size×64 的幅度矩阵)。"""
    buf: deque = deque(maxlen=size)
    since = 0
    for t, amp in stream:
        buf.append(amp)
        since += 1
        if len(buf) == size and since >= step:
            since = 0
            yield t, np.stack(buf)


def open_source(args) -> Iterator[tuple[float, np.ndarray]]:
    if args.file:
        return csi_stream(file_lines(Path(args.file)), live=False)
    if args.port:
        return csi_stream(serial_lines(args.port, args.baud), live=True)
    sys.exit("请用 --port 指定 ESP32 的串口（如 COM3 或 /dev/ttyUSB0），或用 --file 回放录音文件。")


# ================================================================ 特征

def motion_score(win: np.ndarray) -> float:
    """动作强度：各子载波幅度随时间的波动程度（先按每个包的平均幅度归一化，抵消自动增益带来的整体跳变）。"""
    valid = win.mean(axis=0) > MIN_AMP
    if valid.sum() < 8:
        return 0.0
    w = win[:, valid]
    w = w / np.maximum(w.mean(axis=1, keepdims=True), 1e-6)
    return float(w.std(axis=0).mean())


def features(win: np.ndarray) -> np.ndarray:
    """认人用的特征：归一化的平均幅度曲线（反映人站的位置和体型对信号的遮挡）、
    各子载波波动（反映动作）和总体动作强度。"""
    mean = win.mean(axis=0)
    norm = mean / max(mean.mean(), 1e-6)
    rel = win / np.maximum(win.mean(axis=1, keepdims=True), 1e-6)
    return np.concatenate([norm, rel.std(axis=0), [motion_score(win)]]).astype(np.float32)


# ================================================================ 认人模型（k 近邻）

class Identifier:
    def __init__(self, X: np.ndarray, y: list[str], k: int = 7):
        self.mu = X.mean(axis=0)
        self.sd = X.std(axis=0)
        self.sd[self.sd < 1e-6] = 1.0
        self.X = (X - self.mu) / self.sd
        self.y = np.asarray(y)
        self.k = min(k, len(y))

    def predict(self, f: np.ndarray) -> tuple[str, float]:
        d = np.linalg.norm(self.X - (f - self.mu) / self.sd, axis=1)
        top = Counter(self.y[np.argsort(d)[: self.k]]).most_common(1)[0]
        return top[0], top[1] / self.k

    def to_json(self) -> dict:
        return {"mu": self.mu.tolist(), "sd": self.sd.tolist(), "k": self.k,
                "X": (self.X * self.sd + self.mu).round(5).tolist(), "y": self.y.tolist()}

    @classmethod
    def from_json(cls, d: dict) -> "Identifier":
        return cls(np.asarray(d["X"], dtype=np.float32), d["y"], d["k"])


def load_dataset(data_dir: Path) -> dict[str, list[np.ndarray]]:
    """data/<名字>/*.txt -> {名字: [每个文件的特征矩阵]}，只保留有动作的窗口。"""
    out: dict[str, list[np.ndarray]] = {}
    for person in sorted(p for p in data_dir.iterdir() if p.is_dir()):
        for f in sorted(person.glob("*.txt")):
            feats = [features(w) for _, w in windows(csi_stream(file_lines(f), live=False))]
            if feats:
                out.setdefault(person.name, []).append(np.stack(feats))
    return out


def evaluate(dataset: dict[str, list[np.ndarray]]) -> tuple[float, str]:
    """估计准确率。每人都有 ≥2 个录音文件时，轮流拿一个文件做测试（更接近真实使用）；
    否则把每个文件前 70% 用来训练、后 30% 用来测试（会偏乐观）。"""
    leave_file_out = all(len(v) >= 2 for v in dataset.values())
    correct = total = 0
    if leave_file_out:
        for name, files in dataset.items():
            for i, test in enumerate(files):
                X, y = [], []
                for n2, f2 in dataset.items():
                    for j, tr in enumerate(f2):
                        if not (n2 == name and j == i):
                            X.append(tr)
                            y += [n2] * len(tr)
                model = Identifier(np.concatenate(X), y)
                hits = sum(model.predict(f)[0] == name for f in test)
                correct += hits
                total += len(test)
        how = "每次留出一个录音文件做测试"
    else:
        X, y, tests = [], [], []
        for name, files in dataset.items():
            for f in files:
                cut = max(1, int(len(f) * 0.7))
                X.append(f[:cut])
                y += [name] * cut
                tests += [(name, row) for row in f[cut:]]
        model = Identifier(np.concatenate(X), y)
        correct = sum(model.predict(row)[0] == name for name, row in tests)
        total = len(tests)
        how = "同一段录音前 70% 训练、后 30% 测试（偏乐观：建议每人在不同时间多录几段）"
    return (correct / total if total else 0.0), how


# ================================================================ 命令

def cmd_ports(args) -> None:
    try:
        from serial.tools import list_ports
    except ImportError:
        sys.exit("缺少 pyserial，请先运行：pip install -r requirements.txt")
    ports = list(list_ports.comports())
    if not ports:
        print("没有发现串口。请检查 ESP32 的 USB 线（有些线只能充电，不能传数据）和驱动（CH340 / CP210x）。")
    for p in ports:
        print(f"  {p.device:<16} {p.description}")


def cmd_calibrate(args) -> None:
    print(f"校准中：请保证屋里没人、没有东西在动（风扇、窗帘等），持续 {args.seconds} 秒……")
    scores, start = [], None
    for t, w in windows(open_source(args)):
        start = start if start is not None else t
        scores.append(motion_score(w))
        if t - start >= args.seconds:
            break
    if len(scores) < 10:
        sys.exit(f"数据太少（只收到 {len(scores)} 个窗口），请检查 ESP32 是否正常输出 CSI_DATA。")
    s = np.asarray(scores)
    cal = {
        "baseline_median": float(np.median(s)),
        "baseline_p99": float(np.percentile(s, 99)),
        "threshold": float(np.percentile(s, 99) * args.factor),
        "windows": len(s),
        "time": datetime.now().isoformat(timespec="seconds"),
    }
    Path(args.calibration).write_text(json.dumps(cal, indent=2), encoding="utf-8")
    print(f"完成。空屋动作强度中位数 {cal['baseline_median']:.4f}，阈值设为 {cal['threshold']:.4f}，"
          f"已保存到 {args.calibration}")


def cmd_record(args) -> None:
    out_dir = Path(args.data) / args.label
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{datetime.now():%Y%m%d_%H%M%S}.txt"
    print(f"录制「{args.label}」{args.seconds} 秒：请只让这一个人在屋里，正常走动、做事。")
    n, start = 0, time.time()
    src = file_lines(Path(args.file)) if args.file else serial_lines(args.port, args.baud) if args.port else None
    if src is None:
        sys.exit("请用 --port 指定 ESP32 的串口。")
    with out.open("w", encoding="utf-8") as f:
        for line in src:
            if parse_line(line) is None:
                continue
            f.write(f"{time.time():.3f} {line}\n")
            n += 1
            if time.time() - start >= args.seconds:
                break
    print(f"已保存 {n} 个数据包到 {out}")


def cmd_train(args) -> None:
    data_dir = Path(args.data)
    if not data_dir.is_dir():
        sys.exit(f"找不到数据目录 {data_dir}，请先用 record 命令录制每个人的数据。")
    ds = load_dataset(data_dir)
    if len(ds) < 2:
        sys.exit("至少需要两个人的录音才能训练。")
    for name, files in ds.items():
        print(f"  {name}: {len(files)} 段录音，{sum(len(f) for f in files)} 个窗口")
    acc, how = evaluate(ds)
    print(f"\n估计准确率：{acc:.0%}（瞎猜是 {1 / len(ds):.0%}）\n评估方法：{how}")
    X = np.concatenate([f for files in ds.values() for f in files])
    y = [n for n, files in ds.items() for f in files for _ in range(len(f))]
    Path(args.model).write_text(json.dumps(Identifier(X, y).to_json()), encoding="utf-8")
    print(f"模型已保存到 {args.model}")
    if acc < 0.7:
        print("准确率不高：可以每人多录几段（不同时间、不同活动），或只用「有没有人」功能。")


def cmd_monitor(args) -> None:
    cal_path = Path(args.calibration)
    if not cal_path.exists():
        sys.exit(f"找不到 {cal_path}，请先在屋里没人时运行 calibrate。")
    threshold = json.loads(cal_path.read_text(encoding="utf-8"))["threshold"]
    model = None
    if args.identify:
        if not Path(args.model).exists():
            sys.exit(f"找不到模型 {args.model}，请先 record 每个人的数据再 train。")
        model = Identifier.from_json(json.loads(Path(args.model).read_text(encoding="utf-8")))

    log = Path(args.event_log)
    occupied, last_motion, last_print = False, None, 0.0
    votes: deque = deque(maxlen=10)
    print(f"开始监测（阈值 {threshold:.4f}，最后一次检测到动作后 {args.hold} 秒内都算有人）。Ctrl+C 停止。\n")
    for t, w in windows(open_source(args)):
        score = motion_score(w)
        moving = score > threshold
        if moving:
            last_motion = t
            if model:
                votes.append(model.predict(features(w))[0])
        now_occupied = last_motion is not None and t - last_motion <= args.hold
        stamp = datetime.fromtimestamp(t).strftime("%H:%M:%S") if t > 1e9 else f"{t:7.1f}s"

        if now_occupied != occupied:
            occupied = now_occupied
            event = "有人" if occupied else "没人了"
            # 离开时记下这段时间里投票最多的人（仅 --identify 时）
            who = Counter(votes).most_common(1)[0][0] if (not occupied and votes) else ""
            print(f"[{stamp}] ===== {event} ====={'  （刚才可能是：' + who + '）' if who else ''}")
            write_event(log, t, event, who)
            if not occupied:
                votes.clear()
        if t - last_print >= args.every:
            last_print = t
            bar = "█" * min(40, int(score / max(threshold, 1e-9) * 10))
            who = ""
            if model and votes:
                name, cnt = Counter(votes).most_common(1)[0]
                who = f"  可能是：{name}（{cnt}/{len(votes)}）"
            print(f"[{stamp}] {'有人' if occupied else '没人'}  动作强度 {score:.4f} {bar}{who}")


def write_event(path: Path, t: float, event: str, who: str) -> None:
    new = not path.exists()
    with path.open("a", encoding="utf-8-sig" if new else "utf-8") as f:
        if new:
            f.write("时间,事件,可能是\n")
        when = datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S") if t > 1e9 else f"{t:.1f}s"
        f.write(f"{when},{event},{who}\n")


def main() -> None:
    p = argparse.ArgumentParser(description="用 ESP32 的 Wi-Fi CSI 检测屋里有没有人")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_src(sp):
        sp.add_argument("--port", help="ESP32 串口，如 COM3 或 /dev/ttyUSB0")
        sp.add_argument("--baud", type=int, default=921600)
        sp.add_argument("--file", help="回放录好的数据文件，代替 --port")

    sub.add_parser("ports", help="列出串口")

    sp = sub.add_parser("calibrate", help="屋里没人时校准")
    add_src(sp)
    sp.add_argument("--seconds", type=float, default=60)
    sp.add_argument("--factor", type=float, default=1.5, help="阈值 = 空屋第 99 百分位 × 这个系数（越大越不敏感）")
    sp.add_argument("--calibration", default="calibration.json")

    sp = sub.add_parser("monitor", help="实时监测")
    add_src(sp)
    sp.add_argument("--calibration", default="calibration.json")
    sp.add_argument("--hold", type=float, default=60, help="最后一次检测到动作后多少秒内仍算有人")
    sp.add_argument("--every", type=float, default=5, help="每隔几秒打印一次状态")
    sp.add_argument("--identify", action="store_true", help="同时猜是谁（实验性，需要先 train）")
    sp.add_argument("--model", default="model.json")
    sp.add_argument("--event-log", default="csi_events.csv")

    sp = sub.add_parser("record", help="录制某人的数据")
    add_src(sp)
    sp.add_argument("--label", required=True, help="这个人的名字")
    sp.add_argument("--seconds", type=float, default=120)
    sp.add_argument("--data", default="data")

    sp = sub.add_parser("train", help="训练认人模型")
    sp.add_argument("--data", default="data")
    sp.add_argument("--model", default="model.json")

    args = p.parse_args()
    handlers = {"ports": cmd_ports, "calibrate": cmd_calibrate, "monitor": cmd_monitor,
                "record": cmd_record, "train": cmd_train}
    try:
        handlers[args.cmd](args)
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
