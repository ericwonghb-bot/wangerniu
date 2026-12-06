# 防跟踪工具

检查自己有没有被人跟踪的两个小工具，都是命令行程序，在电脑上运行（Windows / macOS / Linux）。

| 工具 | 检查什么 | 需要什么 |
| --- | --- | --- |
| `tracker_scan.py` | 身上、包里、车上有没有被放蓝牙追踪器（AirTag、三星 SmartTag、Tile、Chipolo、谷歌 Find My 追踪器） | 带蓝牙的电脑，`pip install bleak` |
| `stalkerware_check.py` | 安卓手机有没有被偷偷装了监控 / 跟踪软件 | 电脑装好 ADB，手机开 USB 调试并用数据线连接 |
| `web/index.html` | 手机网页版：蓝牙雷达扫描、跟踪软件名单查询、安卓 / iPhone 逐项自查、留证与求助 | 手机浏览器直接打开 |

## 0. 手机网页版 `web/index.html`

不用电脑，手机打开就能用，结果只保存在本机浏览器里：
- **追踪器**：手机自带提醒的位置（iPhone“识别找到的物品”、安卓“未知追踪器提醒”），加上一份动手检查清单。在安卓 Chrome 上开启实验功能（`chrome://flags/#enable-experimental-web-platform-features`）后，还能用网页直接扫描蓝牙追踪器，判断规则和 `tracker_scan.py` 相同。iPhone 和其他浏览器不允许网页扫描蓝牙。
- **手机软件**：输入应用名或包名，查是不是已知跟踪软件（149 款、618 个包名）；分安卓 / iPhone 逐项检查设置。
- **留证与求助**：发现后先留证据、换安全手机联系、报警（110 / 911 / 112）、妇女维权热线 12338。

更新名单：`pip install pyyaml && python web/build.py`，会从 `web/template.html` 重新生成 `web/index.html`。

## 1. 蓝牙追踪器扫描 `tracker_scan.py`

```bash
pip install -r requirements.txt
python tracker_scan.py                 # 默认：同一追踪器跟了 15 分钟以上就提醒
python tracker_scan.py --minutes 10 --log scan.csv
```

- 程序每 30 秒列出附近的追踪器，显示类型、出现了多久、在几个地点出现过、信号强弱（大概距离）。
- **每换一个地方就按一次回车**（上车、到公司、回家）。别人的追踪器通常只在一个地方出现；跟着你走的追踪器会在多个地点都出现，这是最可靠的判断依据。
- 苹果 Find My 设备会显示“在主人身边”还是“离开主人”。离开主人、又一直跟着你的最可疑。
- 用笔记本电脑带在身上扫描效果最好。信号显示“很近”时，检查包、衣服口袋、外套夹层和车辆（座椅下、后备箱、保险杠内侧）。

## 2. 安卓跟踪软件检查 `stalkerware_check.py`

```bash
python stalkerware_check.py              # 自动下载最新跟踪软件名单
python stalkerware_check.py --ioc ioc.yaml   # 离线使用本地名单
```

检查内容：
- 已安装应用是否在已知跟踪软件名单里。名单来自开源项目 [AssoEchap/stalkerware-indicators](https://github.com/AssoEchap/stalkerware-indicators)，目前约 600 个包名。
- 哪些应用开了“无障碍”权限、“设备管理员”权限、“读取所有通知”权限。
- 哪些应用不是从应用商店安装的。

结果分为 **高 / 中 / 低** 三级。“高”表示命中已知跟踪软件。“中”“低”只是提示，很多正常应用也有这些权限，请对照是不是你自己装的。程序只读取信息，不会修改或删除手机上的任何东西。

## 测试

```bash
python -m unittest      # 用模拟数据测试识别和判断逻辑，不需要硬件
```

## 局限

- 蓝牙扫描靠的是公开的广播格式，不能保证识别所有品牌的追踪器；关机、没电或带 GPS + 4G 的定位器不会被发现。
- 这个程序没有在真实的追踪器和手机上测试过，只用模拟数据测试了识别和判断逻辑。
- 跟踪软件名单只覆盖已知的软件；名单之外的需要结合“中”“低”提示自己判断。
- iPhone 用户：系统自带“发现 AirTag 跟随”提醒；检查监控软件可使用开源的 [MVT](https://github.com/mvt-project/mvt)。安卓用户也可以装 [AirGuard](https://github.com/seemoo-lab/AirGuard) 在手机上常驻检测。

## 如果确认被跟踪

先不要急着拆掉追踪器或卸载软件：对方可能会察觉，证据也会丢失。先拍照、截图留证，用一部安全的手机联系信任的人和警方。
