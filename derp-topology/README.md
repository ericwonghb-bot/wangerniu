# 自建 DERP 拓扑

Tailscale 自建 DERP 中继的图解页面（`index.html`）：

- 协调服务器、两台 NAT 后设备、自建 derper 与 STUN 的连接拓扑
- 一次连接的四个步骤：拿 DERP Map → STUN → 直连 → 中继
- 策略文件 `derpMap` 示例（`OmitDefaultRegions: true`）和 VPS 上运行 `derper` 的命令与端口表

浏览器直接打开即可。
