# DHT11/DHT22 温湿度传感器示例

本示例演示如何使用 ThingsCloud MicroPython SDK 读取 DHT11/DHT22 传感器数据并上报到 ThingsCloud 平台。

## 硬件要求

- ESP32 或 ESP8266 开发板
- DHT11 或 DHT22 传感器
- 4.7k Ohm 电阻（DHT22 需要）

## 接线图

### ESP32

```
DHT传感器       ESP32
--------       -----
VCC    ------> 3.3V
GND    ------> GND
DATA   ------> GPIO 4
```

### ESP8266

```
DHT传感器       ESP8266
--------       -------
VCC    ------> 3.3V
GND    ------> GND
DATA   ------> D2 (GPIO 4)
```

## 配置

编辑 `main.py` 文件，修改以下配置：

```python
# WiFi 配置
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ThingsCloud 配置
THINGSCLOUD_SERVER = "YOUR_MQTT_HOST"  # 根据你的区域修改
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"           # 设备 AccessToken
PROJECT_KEY = "YOUR_PROJECT_KEY"             # 项目 ProjectKey

# 传感器配置
DHT_PIN = 4           # GPIO 引脚
DHT_TYPE = "DHT22"    # 改为 "DHT11" 如果使用 DHT11
REPORT_INTERVAL = 60  # 上报间隔（秒）
```

## 使用方法

1. 将 `thingscloud_mqtt_lib.py` 上传到设备
2. 将 `main.py` 上传到设备
3. 重启设备或运行脚本

## 上报的属性

| 属性标识符 | 类型 | 说明 |
|-----------|------|------|
| temperature | number | 温度（摄氏度） |
| humidity | number | 湿度（百分比） |

## 输出示例

```
==================================================
ThingsCloud DHT Sensor Example
==================================================
Connecting to WiFi...
WiFi connected!
IP Address: 192.168.1.100
DHT sensor initialized on GPIO 4
Connecting to ThingsCloud...
Server: YOUR_MQTT_HOST
Device Key: dht_sensor_a1b2c3d4
Connected to ThingsCloud!

Starting sensor monitoring...
Report interval: 60 seconds
--------------------------------------------------
[1] Reported - Temperature: 25.5C, Humidity: 60.2%
[2] Reported - Temperature: 25.6C, Humidity: 60.0%
```

## 故障排除

**传感器读取失败**

- 检查接线是否正确
- 确认传感器供电正常（3.3V）
- DHT22 需要在 DATA 和 VCC 之间加 4.7k 上拉电阻

**WiFi 连接失败**

- 确认 SSID 和密码正确
- 检查 WiFi 信号强度

**ThingsCloud 连接失败**

- 确认 AccessToken 和 ProjectKey 正确
- 检查服务器地址是否正确
- 确认设备已在平台创建
