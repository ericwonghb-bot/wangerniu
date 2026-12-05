"""用合成数据测试 wifi_sense（不需要 ESP32）。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

import wifi_sense as ws

HERE = Path(__file__).parent


def synth_lines(n, motion=0.0, profile_seed=0, seed=1, rate=25.0, t0=1.8e9):
    """生成本项目固件格式的 CSI 行。motion>0 时模拟人在动；profile_seed 模拟不同人对信号的遮挡差异。"""
    rng = np.random.default_rng(seed)
    base = 20 + 8 * np.sin(np.arange(64) / 5.0)
    base *= 1 + 0.25 * np.sin(np.arange(64) / 3.0 + profile_seed)  # 不同人站位/体型的差异
    base[[0, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37]] = 0  # 保护带和直流子载波
    phase = rng.uniform(0, 2 * np.pi, 64)
    freq = rng.uniform(0.3, 1.5, 64)
    out = []
    for i in range(n):
        t = i / rate
        amp = base * (1 + motion * np.sin(2 * np.pi * freq * t + phase)) * rng.uniform(0.9, 1.1)
        ang = rng.uniform(0, 2 * np.pi, 64)
        iq = np.stack([amp * np.sin(ang), amp * np.cos(ang)], 1) + rng.normal(0, 0.3, (64, 2))
        iq = np.clip(np.round(iq), -128, 127).astype(int)
        iq[base == 0] = 0
        vals = ",".join(map(str, iq.ravel()))
        out.append(f"{t0 + t:.3f} CSI_DATA,-45,128,[{vals}]")
    return out


class ParseTests(unittest.TestCase):
    def test_own_format(self):
        amp = ws.parse_line("CSI_DATA,-40,128,[" + ",".join(["3", "4"] * 64) + "]")
        self.assertEqual(amp.shape, (64,))
        self.assertAlmostEqual(float(amp[0]), 5.0)

    def test_esp_csi_format(self):
        line = 'CSI_DATA,12,aa:bb:cc:dd:ee:ff,-50,11,1,7,1,0,0,0,0,0,0,-95,0,6,0,0,0,0,384,0,"[' \
               + ",".join(["0", "1"] * 192) + ']"'
        self.assertEqual(ws.parse_line(line).shape, (64,))

    def test_csi_tool_format(self):
        line = "CSI_DATA,STA,AA:BB,-50,11,[" + " ".join(["6", "8"] * 64) + " ]"
        self.assertAlmostEqual(float(ws.parse_line(line)[5]), 10.0)

    def test_not_csi(self):
        self.assertIsNone(ws.parse_line("# connected"))
        self.assertIsNone(ws.parse_line("CSI_DATA,-40,4,[1,2,3,4]"))

    def test_timestamp(self):
        self.assertEqual(ws.line_timestamp("1800000000.500 CSI_DATA,..."), 1800000000.5)


class DetectionTests(unittest.TestCase):
    def scores(self, lines):
        st = ws.csi_stream(lines, live=False)
        return [ws.motion_score(w) for _, w in ws.windows(st)]

    def test_motion_higher_than_empty(self):
        empty = self.scores(synth_lines(1000, motion=0.0))
        moving = self.scores(synth_lines(1000, motion=0.3, seed=2))
        thr = np.percentile(empty, 99) * 1.5
        self.assertGreater(min(moving), thr)
        self.assertGreater(np.mean(moving), 3 * np.mean(empty))


class CliTests(unittest.TestCase):
    """端到端：用合成录音跑 calibrate / monitor / train。"""

    def run_cli(self, *args, cwd):
        r = subprocess.run([sys.executable, str(HERE / "wifi_sense.py"), *args],
                           cwd=cwd, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "empty.txt").write_text("\n".join(synth_lines(2000)), encoding="utf-8")
            # 先空屋 40 秒、有人动 40 秒、再空屋 80 秒
            mixed = synth_lines(1000, t0=2e9) + synth_lines(1000, motion=0.3, seed=3, t0=2e9 + 40) \
                + synth_lines(2000, seed=4, t0=2e9 + 80)
            (d / "mixed.txt").write_text("\n".join(mixed), encoding="utf-8")
            self.run_cli("calibrate", "--file", "empty.txt", "--seconds", "60", cwd=d)
            self.assertIn("threshold", json.loads((d / "calibration.json").read_text()))
            out = self.run_cli("monitor", "--file", "mixed.txt", "--hold", "20", cwd=d)
            self.assertIn("===== 有人 =====", out)
            self.assertIn("===== 没人了 =====", out)
            self.assertEqual(out.count("===== 有人"), 1)

            for name, prof in (("爸爸", 0.0), ("妈妈", 2.5)):
                for k in range(2):
                    p = d / "data" / name
                    p.mkdir(parents=True, exist_ok=True)
                    lines = synth_lines(750, motion=0.3, profile_seed=prof, seed=10 + k + int(prof * 10))
                    (p / f"{k}.txt").write_text("\n".join(lines), encoding="utf-8")
            out = self.run_cli("train", cwd=d)
            self.assertIn("每次留出一个录音文件做测试", out)
            acc = int(out.split("估计准确率：")[1].split("%")[0])
            self.assertGreaterEqual(acc, 90)
            out = self.run_cli("monitor", "--file", "mixed.txt", "--identify", "--hold", "20", cwd=d)
            self.assertIn("可能是", out)


if __name__ == "__main__":
    unittest.main()
