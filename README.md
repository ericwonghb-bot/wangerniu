# 谁在家（who_is_home）

本仓库有两种方案：

| 方案 | 目录 | 需要什么 | 能做什么 |
|---|---|---|---|
| **看手机** | 本目录 `who_is_home.py` | 家里一台常开的电脑 | 判断**哪个住户**在家（最准） |
| **不用手机，靠 Wi-Fi 信号感知** | [`csi/`](csi/README.md) | 一块 ESP32 开发板（约 20~30 元） | 判断屋里**有没有人**；实验性地猜**是谁** |

下面是「看手机」方案的说明。

用家里的 Wi-Fi 判断**哪个住户在家**：每个人的手机连上家里 Wi-Fi 就算在家，连续一段时间看不到就算离家。

- 不需要改路由器，也不需要 Home Assistant。找一台一直开着、连着家里网络的电脑（旧笔记本、树莓派、NAS、台式机都行）运行即可
- 只用 Python 标准库，Windows / macOS / Linux 都能跑（Python 3.9 及以上）
- 到家、离家都会记到 `events.csv`，可以用 Excel 打开

## 使用步骤

### 1. 关掉手机的「随机 MAC 地址」（重要）

现在的手机默认给每个 Wi-Fi 用随机 MAC，有的系统还会定期更换，这会让工具认不出人。请**只针对家里这个 Wi-Fi**关掉：

- **iPhone**：设置 → 无线局域网 → 点家里 Wi-Fi 旁边的 ⓘ → 「私有无线局域网地址」选**关闭**（或「固定」）
- **安卓**：设置 → WLAN → 家里 Wi-Fi → 隐私（或「MAC 地址类型」）→ 选**使用设备 MAC**

### 2. 找到每个人手机的 MAC

```bash
python who_is_home.py scan
```

它会列出局域网里所有设备的 IP、MAC 和主机名。如果认不出哪台是谁，就让那个人把手机 Wi-Fi 关掉再打开，然后再扫一次，新出现的那台就是。

你也可以直接在手机上看：iPhone 在「设置 → 通用 → 关于本机 → 无线局域网地址」，安卓在「设置 → 关于手机 → 状态信息」。

### 3. 填写配置

把 `config.example.json` 复制成 `config.json`，然后改里面的住户：

```json
{
  "subnet": "auto",
  "scan_interval_seconds": 60,
  "away_after_minutes": 10,
  "residents": [
    { "name": "爸爸", "macs": ["aa:bb:cc:dd:ee:01"] },
    { "name": "妈妈", "macs": ["aa:bb:cc:dd:ee:02", "aa:bb:cc:dd:ee:03"] }
  ]
}
```

| 字段 | 说明 |
|---|---|
| `subnet` | 要扫描的网段。`auto` 会按本机 IP 自动用 /24（例如 192.168.1.0/24）；如果你家网段不是这种，就手动填 |
| `scan_interval_seconds` | 每隔多少秒扫一次 |
| `away_after_minutes` | 连续多少分钟看不到才判定为离家。手机锁屏后会间歇性断开 Wi-Fi，建议 10 分钟以上 |
| `residents` | 每个住户一项。一个人可以填多个 MAC（手机、平板、手表），**任意一个**在线就算在家 |

### 4. 运行

```bash
python who_is_home.py once     # 检查一次，打印谁在家
python who_is_home.py watch    # 一直监测，有人到家/离家就打印出来
```

运行时会生成这些文件：
- `state.json`：每个人当前的状态和最后一次被看到的时间
- `events.csv`：到家和离家的记录

## 原理

1. 向网段内每个 IP 发一个 ping 和一个 UDP 小包。很多 iPhone 不回 ping，但一定会回 ARP（局域网里用来查 MAC 的协议）。
2. 读本机的 ARP 表，得到「IP ↔ MAC」的对应。
3. 用登记的 MAC 去匹配，看到了就更新这个人的「最后看到时间」。超过 `away_after_minutes` 还没看到，就判定为离家。

## 局限

- **判断的是手机在不在家，不是人在不在家。** 手机忘在家里会被当成在家；手机没电或关了 Wi-Fi 会被当成离家。
- **macOS 和 Windows 上，离家判定会多延迟几分钟到二十分钟左右。** 这两个系统的 ARP 表会保留一段已经离开的设备。Linux 能区分「刚确认在线」和「旧记录」，判断最准。
- 运行工具的电脑要和手机在同一个局域网里。如果路由器开了「访客网络」或「AP 隔离」，手机连在那上面就扫不到。

## 隐私

请只用于你自己家，并告诉家里人或住户你在记录他们手机的在线情况。`config.json`、`state.json` 和 `events.csv` 里有家人设备的地址和出入记录，`.gitignore` 已经把它们排除了，不会被提交到 Git。

## 测试

```bash
python -m unittest -v test_who_is_home
```
