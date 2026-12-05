import unittest

import who_is_home as w

IP_NEIGH = """\
192.168.1.1 dev wlan0 lladdr 12:22:33:44:55:66 REACHABLE
192.168.1.20 dev wlan0 lladdr AA:BB:CC:DD:EE:01 STALE
192.168.1.21 dev wlan0 lladdr aa:bb:cc:dd:ee:02 REACHABLE
192.168.1.30 dev wlan0  FAILED
192.168.1.31 dev wlan0 lladdr aa:bb:cc:dd:ee:09 INCOMPLETE
fe80::1 dev wlan0 lladdr 12:22:33:44:55:66 router STALE
"""

ARP_MAC = """\
? (192.168.1.1) at 12:22:33:44:55:66 on en0 ifscope [ethernet]
? (192.168.1.20) at a:bb:c:dd:e:1 on en0 ifscope [ethernet]
? (192.168.1.40) at (incomplete) on en0 ifscope [ethernet]
? (192.168.1.255) at ff:ff:ff:ff:ff:ff on en0 ifscope [ethernet]
? (224.0.0.251) at 1:0:5e:0:0:fb on en0 ifscope permanent [ethernet]
"""

ARP_WIN = """\
Interface: 192.168.1.5 --- 0x7
  Internet Address      Physical Address      Type
  192.168.1.1           12-22-33-44-55-66     dynamic
  192.168.1.21          aa-bb-cc-dd-ee-02     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
"""


class ParseTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(w.normalize_mac("A-B-0C-dd-E-1"), "0a:0b:0c:dd:0e:01")

    def test_ip_neigh(self):
        r = w.parse_ip_neigh(IP_NEIGH)
        self.assertEqual(r["aa:bb:cc:dd:ee:01"], ("192.168.1.20", False))
        self.assertEqual(r["aa:bb:cc:dd:ee:02"], ("192.168.1.21", True))
        self.assertNotIn("aa:bb:cc:dd:ee:09", r)
        self.assertEqual(r["12:22:33:44:55:66"], ("192.168.1.1", True))

    def test_arp_mac(self):
        r = w.parse_arp_a(ARP_MAC)
        self.assertEqual(set(r), {"12:22:33:44:55:66", "0a:bb:0c:dd:0e:01"})

    def test_arp_windows(self):
        r = w.parse_arp_a(ARP_WIN)
        self.assertEqual(r["aa:bb:cc:dd:ee:02"][0], "192.168.1.21")
        self.assertNotIn("ff:ff:ff:ff:ff:ff", r)


PROC_ARP = """\
IP address       HW type     Flags       HW address            Mask     Device
192.168.1.1      0x1         0x2         12:22:33:44:55:66     *        wlan0
192.168.1.40     0x1         0x0         00:00:00:00:00:00     *        wlan0
"""


class ProcArpTests(unittest.TestCase):
    def test_proc(self):
        self.assertEqual(w.parse_proc_net_arp(PROC_ARP),
                         {"12:22:33:44:55:66": ("192.168.1.1", True)})


class StateTests(unittest.TestCase):
    R = [{"name": "爸爸", "macs": ["aa:bb:cc:dd:ee:01"]},
         {"name": "妈妈", "macs": ["aa:bb:cc:dd:ee:02", "aa:bb:cc:dd:ee:03"]}]

    def test_flow(self):
        st, away = {}, 600
        # 第一次：爸爸在，妈妈没看到 -> 不产生事件，妈妈先保持未知
        ev = w.update_state(st, self.R, {"aa:bb:cc:dd:ee:01": "1.1.1.1"}, 0, away)
        self.assertEqual(ev, [])
        self.assertTrue(st["爸爸"]["home"])
        self.assertIsNone(st["妈妈"]["home"])
        # 妈妈的第二台设备出现 -> 第一次确认在家，不算"到家"事件
        ev = w.update_state(st, self.R, {"aa:bb:cc:dd:ee:03": "1.1.1.3"}, 60, away)
        self.assertEqual(ev, [])
        self.assertTrue(st["妈妈"]["home"])
        # 爸爸短暂没看到（未满宽限期）-> 仍在家
        ev = w.update_state(st, self.R, {"aa:bb:cc:dd:ee:03": "1.1.1.3"}, 300, away)
        self.assertEqual(ev, [])
        # 爸爸超过 10 分钟没看到 -> 离家
        ev = w.update_state(st, self.R, {"aa:bb:cc:dd:ee:03": "1.1.1.3"}, 601, away)
        self.assertEqual(ev, [("爸爸", "离家")])
        # 爸爸回来 -> 到家
        ev = w.update_state(st, self.R, {"aa:bb:cc:dd:ee:01": "1.1.1.1",
                                         "aa:bb:cc:dd:ee:03": "1.1.1.3"}, 900, away)
        self.assertEqual(ev, [("爸爸", "到家")])


if __name__ == "__main__":
    unittest.main()
