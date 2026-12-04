/*
 * csi_sender —— 让 ESP32 连上家里 Wi-Fi，把收到的路由器信号的 CSI（信道状态信息）
 * 通过 USB 串口输出给电脑上的 wifi_sense.py。
 *
 * 适用：ESP32 / ESP32-S3 / ESP32-C3（Arduino-ESP32 核心 2.x 或 3.x）
 * 不适用：ESP32-C5 / C6（它们的 CSI 配置结构不同）
 *
 * 用法：
 *   1. 在下面填上家里 Wi-Fi 名称和密码
 *   2. Arduino IDE 里选好开发板和端口，上传
 *   3. 关闭 Arduino 的串口监视器（否则电脑上的 Python 程序打不开串口）
 *
 * 输出格式（每行一个数据包）：
 *   CSI_DATA,<rssi>,<len>,[v0,v1,v2,...]
 */

#include <WiFi.h>
#include <WiFiUdp.h>
#include "esp_wifi.h"

// ======== 只需要改这里 ========
const char *WIFI_SSID = "你家的Wi-Fi名称";
const char *WIFI_PASS = "你家的Wi-Fi密码";
// ==============================

const uint32_t SERIAL_BAUD = 921600;
const uint32_t PROBE_INTERVAL_MS = 40;  // 每 40ms 向路由器发一次 DNS 查询，促使路由器回包（约 25 次/秒）

struct CsiPacket {
  int8_t rssi;
  uint16_t len;
  int8_t buf[128];  // 只开 LLTF：64 个子载波 × 2（虚部、实部）
};

static QueueHandle_t csiQueue;
static uint8_t apMac[6];
static WiFiUDP udp;
static IPAddress gateway;

// Wi-Fi 驱动的回调：只做拷贝，打印放在 loop() 里，避免阻塞驱动
static void onCsi(void *ctx, wifi_csi_info_t *info) {
  if (!info || !info->buf) return;
  if (memcmp(info->mac, apMac, 6) != 0) return;  // 只要路由器发来的包
  CsiPacket p;
  p.rssi = info->rx_ctrl.rssi;
  p.len = info->len > sizeof(p.buf) ? sizeof(p.buf) : info->len;
  memcpy(p.buf, info->buf, p.len);
  xQueueSend(csiQueue, &p, 0);  // 队列满了就丢，不等待
}

// 一个最小的 DNS 查询（查询 example.com 的 A 记录）。大多数家用路由器自带 DNS 转发，
// 会很快从缓存回复；就算不回，路由器每秒约 10 个信标帧也能提供 CSI。
static const uint8_t DNS_QUERY[] = {
  0x12, 0x34, 0x01, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
  7, 'e', 'x', 'a', 'm', 'p', 'l', 'e', 3, 'c', 'o', 'm', 0,
  0x00, 0x01, 0x00, 0x01
};

static void setupCsi() {
  wifi_csi_config_t cfg = {};
  cfg.lltf_en = true;
  cfg.htltf_en = false;
  cfg.stbc_htltf2_en = false;
  cfg.ltf_merge_en = false;
  cfg.channel_filter_en = false;
  cfg.manu_scale = false;
  cfg.shift = 0;
  ESP_ERROR_CHECK(esp_wifi_set_csi_config(&cfg));
  ESP_ERROR_CHECK(esp_wifi_set_csi_rx_cb(onCsi, nullptr));
  ESP_ERROR_CHECK(esp_wifi_set_csi(true));
}

void setup() {
  Serial.begin(SERIAL_BAUD);
  delay(500);
  csiQueue = xQueueCreate(32, sizeof(CsiPacket));

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);  // 关掉省电，否则会漏掉很多包
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("# connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  memcpy(apMac, WiFi.BSSID(), 6);
  gateway = WiFi.gatewayIP();
  Serial.printf("\n# connected, ip=%s gateway=%s channel=%d\n",
                WiFi.localIP().toString().c_str(), gateway.toString().c_str(), WiFi.channel());
  udp.begin(40000);
  setupCsi();
}

void loop() {
  static uint32_t lastProbe = 0;
  if (millis() - lastProbe >= PROBE_INTERVAL_MS) {
    lastProbe = millis();
    udp.beginPacket(gateway, 53);
    udp.write(DNS_QUERY, sizeof(DNS_QUERY));
    udp.endPacket();
  }
  while (udp.parsePacket() > 0) {}  // 丢掉 DNS 回复：只需要它产生的无线帧，内容不用

  CsiPacket p;
  while (xQueueReceive(csiQueue, &p, 0) == pdTRUE) {
    Serial.printf("CSI_DATA,%d,%u,[", p.rssi, p.len);
    for (uint16_t i = 0; i < p.len; i++) {
      Serial.print(p.buf[i]);
      Serial.write(i + 1 < p.len ? ',' : ']');
    }
    Serial.write('\n');
  }

  if (WiFi.status() != WL_CONNECTED) {  // 断线自动重连
    Serial.println("# wifi lost, reconnecting");
    WiFi.reconnect();
    delay(2000);
  }
  delay(1);
}
