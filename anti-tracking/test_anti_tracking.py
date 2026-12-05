"""用模拟数据测试两个工具（不需要蓝牙硬件或手机）。运行：python -m unittest"""
import unittest

import stalkerware_check as sc
import tracker_scan as ts

FULL = "0000{}-0000-1000-8000-00805f9b34fb"


class ClassifyTest(unittest.TestCase):
    def test_airtag_separated(self):
        r = ts.classify({0x004C: bytes([0x12, 0x19]) + bytes(25)}, {}, [])
        self.assertEqual(r, ("苹果 Find My 设备（AirTag 等）", True))

    def test_airtag_near_owner(self):
        self.assertEqual(ts.classify({0x004C: bytes([0x12, 0x02, 0x00, 0x01])}, {}, [])[1], False)

    def test_iphone_not_tracker(self):
        self.assertIsNone(ts.classify({0x004C: bytes([0x10, 0x05, 0x01])}, {}, []))

    def test_smarttag(self):
        self.assertEqual(ts.classify({}, {FULL.format("fd5a"): b"\x01"}, [])[0], "三星 SmartTag")

    def test_google(self):
        self.assertEqual(ts.classify({}, {FULL.format("feaa"): b"\x41" + bytes(20)}, []),
                         ("谷歌 Find My Device 追踪器", True))
        self.assertIsNone(ts.classify({}, {FULL.format("feaa"): b"\x10abc"}, []))  # 普通 Eddystone

    def test_tile(self):
        self.assertEqual(ts.classify({}, {}, [FULL.format("feed")])[0], "Tile 追踪器")

    def test_nothing(self):
        self.assertIsNone(ts.classify(None, None, None))


class TrackerTest(unittest.TestCase):
    def test_follow_by_time(self):
        tr = ts.Tracker(min_minutes=15)
        for t in (0, 300, 600, 960):
            tr.see("AA", "x", True, -70, now=t)
        self.assertTrue(tr.is_following(tr.devices["AA"]))
        self.assertEqual([s.address for s in tr.new_alerts()], ["AA"])
        self.assertEqual(tr.new_alerts(), [])  # 同一个设备只提醒一次

    def test_short_not_following(self):
        tr = ts.Tracker(min_minutes=15)
        for t in (0, 60, 120):
            tr.see("BB", "x", True, -70, now=t)
        self.assertFalse(tr.is_following(tr.devices["BB"]))

    def test_follow_by_location(self):
        tr = ts.Tracker(min_minutes=15)
        tr.see("CC", "x", True, -70, now=0)
        tr.see("CC", "x", True, -70, now=30)
        tr.new_location()
        tr.see("CC", "x", True, -70, now=60)
        self.assertTrue(tr.is_following(tr.devices["CC"]))
        self.assertIn("可能在跟着你", ts.render(tr))


IOC = """- name: TheTruthSpy
  names:
  - Copy9
  type: stalkerware
  packages:
  - com.thetruth
  - com.fone
  certificates:
  - 31A6
- name: 'mSpy'
  packages:
  - com.mspy.lite
  websites:
  - mspy.com
"""


class FakeAdb:
    OUT = {
        ("pm", "list", "packages", "-i"):
            "package:com.android.settings installer=null\npackage:com.thetruth installer=null\n"
            "package:com.tencent.mm installer=com.huawei.appmarket\npackage:com.weird.helper installer=null\n",
        ("pm", "list", "packages", "-3", "-i"):
            "package:com.thetruth installer=null\npackage:com.tencent.mm installer=com.huawei.appmarket\n"
            "package:com.weird.helper installer=null\n",
        ("settings", "get", "secure", "enabled_accessibility_services"):
            "com.weird.helper/.Svc:com.android.talkback/.TalkBack\n",
        ("dumpsys", "device_policy"): "  Admin: ComponentInfo{com.thetruth/com.thetruth.Admin}\n",
        ("settings", "get", "secure", "enabled_notification_listeners"): "null\n",
    }

    def shell(self, *cmd):
        return self.OUT[cmd]


class StalkerwareTest(unittest.TestCase):
    def test_parse_ioc(self):
        self.assertEqual(sc.parse_ioc(IOC), {"com.thetruth": "TheTruthSpy", "com.fone": "TheTruthSpy",
                                             "com.mspy.lite": "mSpy"})

    def test_check(self):
        f = sc.check(FakeAdb(), sc.parse_ioc(IOC))
        self.assertEqual(f[0], ("高", "com.thetruth", "已知跟踪软件：TheTruthSpy"))
        levels = {(lv, pkg) for lv, pkg, _ in f}
        self.assertIn(("中", "com.weird.helper"), levels)      # 无障碍
        self.assertIn(("中", "com.thetruth"), levels)          # 设备管理员
        self.assertIn(("低", "com.weird.helper"), levels)      # 手动安装
        self.assertNotIn(("低", "com.tencent.mm"), levels)     # 应用商店安装
        self.assertIn("高风险 1 个", sc.report(f))


if __name__ == "__main__":
    unittest.main()
