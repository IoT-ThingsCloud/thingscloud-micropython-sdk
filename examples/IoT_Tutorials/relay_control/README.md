# 继电器控制示例

本示例演示如何使用 ThingsCloud MicroPython SDK 接收平台下发的命令，控制继电器开关。

## 硬件要求

- ESP32 或 ESP8266 开发板
- 继电器模块（5V 或 3.3V）
- 可选：LED 指示灯

## 接线图

### ESP32

```
继电器模块      ESP32
---------      -----
VCC    ------> 5V 或 3.3V（根据继电器模块）
GND    ------> GND
IN     ------> GPIO 5

可选 LED        ESP32
---------      -----
+      ------> GPIO 2
-      ------> GND
```

### ESP8266

```
继电器模块      ESP8266
---------      -------
VCC    ------> 5V 或 3.3V
GND    ------> GND
IN     ------> D1 (GPIO 5)
```

## 配置

编辑 `main.py` 文件，修改以下配置：

```python
# WiFi 配置
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ThingsCloud 配置
THINGSCLOUD_SERVER = "YOUR_MQTT_HOST"
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"
PROJECT_KEY = "YOUR_PROJECT_KEY"

# 继电器配置
RELAY_PIN = 5            # GPIO 引脚
RELAY_ACTIVE_LOW = True  # 大多数继电器模块是低电平触发
LED_PIN = 2              # 状态 LED 引脚

# 心跳配置
HEARTBEAT_INTERVAL = 300  # 状态上报间隔（秒）
```

## 使用方法

1. 将 `thingscloud_mqtt_lib.py` 上传到设备
2. 将 `main.py` 上传到设备
3. 重启设备或运行脚本
4. 从 ThingsCloud 平台发送命令

## 支持的命令

### setSwitch - 设置开关状态

```json
{
    "method": "setSwitch",
    "params": {
        "switch": true
    }
}
```

| 参数 | 类型 | 说明 |
|------|------|------|
| switch | boolean | true=开启，false=关闭 |

### toggleSwitch - 切换开关状态

```json
{
    "method": "toggleSwitch",
    "params": {}
}
```

### getStatus - 获取当前状态

```json
{
    "method": "getStatus",
    "params": {}
}
```

## 上报的属性

| 属性标识符 | 类型 | 说明 |
|-----------|------|------|
| switch | boolean | 开关状态 |
| relay_state | string | 继电器状态（"on" / "off"） |

## 从平台发送命令

### 方式一：控制台调试

1. 登录 ThingsCloud 控制台
2. 进入设备详情页
3. 点击「调试」选项卡
4. 选择「下发命令」
5. 输入命令 JSON 并发送

### 方式二：属性下发

1. 进入设备详情页
2. 点击「属性」选项卡
3. 找到 `switch` 属性
4. 点击编辑，修改值并保存

## 输出示例

```
==================================================
ThingsCloud Relay Control Example
==================================================
Connecting to WiFi...
WiFi connected!
IP Address: 192.168.1.100
Hardware initialized
Relay pin: GPIO5, Active low: True
Connecting to ThingsCloud...
Connected to ThingsCloud!

Waiting for commands from ThingsCloud...
You can send commands from:
  - ThingsCloud Console > Device Details > Debug
  - ThingsCloud API
--------------------------------------------------

[1] Received command: {'method': 'setSwitch', 'params': {'switch': True}, 'id': 123}
Relay turned ON
Reported status: {'switch': True, 'relay_state': 'on'}

[2] Received command: {'method': 'toggleSwitch', 'params': {}, 'id': 124}
Relay turned OFF
Reported status: {'switch': False, 'relay_state': 'off'}
```

## 故障排除

**继电器不动作**

- 检查接线是否正确
- 确认继电器供电电压
- 检查 `RELAY_ACTIVE_LOW` 配置是否正确

**继电器动作相反**

- 修改 `RELAY_ACTIVE_LOW` 配置：
  - 如果继电器常开，设置为 `True`
  - 如果继电器常闭，设置为 `False`

**收不到命令**

- 确认 MQTT 连接正常
- 检查设备是否在线
- 确认命令格式正确
