# ThingsCloud MQTT Basics Examples

本目录包含 ThingsCloud MicroPython SDK 的 MQTT 基础用法示例，涵盖了 MQTT 通信的各种场景。

## 示例列表

```
MQTT_Basics/
├── 01_direct_connect/              # 直接连接
│   ├── main.py
│   └── README.md
├── 02_dynamic_cert/                # 一型一密连接
│   ├── main.py
│   └── README.md
├── 03_report_attributes/           # 上报属性
│   ├── main.py
│   └── README.md
├── 04_report_events/               # 上报事件
│   ├── main.py
│   └── README.md
├── 05_receive_pushed_attributes/   # 接收下发属性
│   ├── main.py
│   └── README.md
├── 06_receive_commands/            # 接收下发命令
│   ├── main.py
│   └── README.md
├── 07_custom_data_stream/          # 自定义数据流
│   ├── main.py
│   └── README.md
└── README.md                       # 本文件
```

| 目录 | 说明 |
|------|------|
| [01_direct_connect](01_direct_connect) | 使用 access_token 直接连接 |
| [02_dynamic_cert](02_dynamic_cert) | 一型一密动态获取证书连接 |
| [03_report_attributes](03_report_attributes) | 上报属性 |
| [04_report_events](04_report_events) | 上报事件 |
| [05_receive_pushed_attributes](05_receive_pushed_attributes) | 接收下发属性 |
| [06_receive_commands](06_receive_commands) | 接收下发命令 |
| [07_custom_data_stream](07_custom_data_stream) | 自定义数据流 |

## 使用方法

### 1. 准备工作

1. 将 `thingscloud_mqtt_lib.py` 复制到 MicroPython 设备
2. 修改示例文件中的配置：
   - WiFi SSID 和密码
   - ThingsCloud 项目配置（ProjectKey、AccessToken 等）

### 2. 认证模式

#### 模式一：直接连接（推荐用于开发调试）

使用 AccessToken 直接连接 MQTT：

```python
client = ThingsCloudMQTTClient(
    project_key="YOUR_PROJECT_KEY",
    server="YOUR_MQTT_HOST",
    port=1883,
    access_token="YOUR_ACCESS_TOKEN"
)
client.connect()
```

#### 模式二：一型一密（推荐用于量产部署）

使用 DeviceKey 和 TypeKey 动态获取 AccessToken：

```python
client = ThingsCloudMQTTClient(
    project_key="YOUR_PROJECT_KEY",
    server="YOUR_MQTT_HOST",
    port=1883
)
client.connect_with_device_cert(
    device_key="your_device_key",
    type_key="your_type_key",
    api_endpoint="your_api_endpoint"
)
```

### 3. 示例详解

#### 01_direct_connect - 直接连接

演示如何使用 AccessToken 直接连接到 ThingsCloud MQTT 服务器。

适用场景：
- 开发调试阶段
- 快速原型验证
- 单设备测试

#### 02_dynamic_cert - 动态证书连接

演示如何使用一型一密模式，通过 DeviceKey 和 TypeKey 动态获取 AccessToken 后连接。

适用场景：
- 量产设备部署
- 设备自动注册
- 批量设备管理

#### 03_report_attributes - 上报属性

演示如何向 ThingsCloud 上报设备属性（如传感器数据、设备状态等）。

MQTT 主题：`attributes` (发布)

```python
client.report_attributes({
    "temperature": 25.5,
    "humidity": 60,
    "status": "normal"
})
```

#### 04_report_events - 上报事件

演示如何向 ThingsCloud 上报设备事件（如告警、按钮按下等）。

MQTT 主题：`event/report/<id>` (发布)

```python
client.report_event("alert", {
    "level": "warning",
    "message": "Temperature exceeds threshold"
})
```

#### 05_receive_pushed_attributes - 接收下发属性

演示如何接收从 ThingsCloud 云端下发的属性（如配置更新、控制参数等）。

MQTT 主题：`attributes/push` (订阅)

```python
def on_attributes_push(attributes):
    print("Received:", attributes)
    # 处理下发的属性

client.on_attributes_push(on_attributes_push)
```

#### 06_receive_commands - 接收下发命令

演示如何接收和处理从 ThingsCloud 云端下发的命令，并回复执行结果。

MQTT 主题：
- `command/send/+` (订阅)
- `command/reply/<id>` (发布回复)

```python
def on_command(command):
    method = command.get("method")
    params = command.get("params")
    cmd_id = command.get("id")

    # 执行命令...

    # 回复命令
    client.reply_command(method, {"status": "success"}, reply_id=cmd_id)

client.on_command_send(on_command)
```

#### 07_custom_data_stream - 自定义数据流

演示如何使用自定义 MQTT 主题进行数据通信，支持：
- JSON 格式数据
- 二进制原始数据
- 自定义协议

```python
# 发送自定义数据
client.publish("custom/data/stream_name", {"key": "value"})

# 接收自定义数据
client.set_callback(on_custom_message)
client.subscribe("custom/data/#")
```

## MQTT 主题说明

| 功能 | 主题 | 方向 |
|------|------|------|
| 属性上报 | `attributes` | 发布 |
| 属性上报响应 | `attributes/response` | 订阅 |
| 获取属性 | `attributes/get/<id>` | 发布 |
| 获取属性响应 | `attributes/get/response/+` | 订阅 |
| 属性下发 | `attributes/push` | 订阅 |
| 命令下发 | `command/send/+` | 订阅 |
| 命令回复 | `command/reply/<id>` | 发布 |
| 事件上报 | `event/report/<id>` | 发布 |
| 自定义数据流 | `custom/data/<stream>` | 发布/订阅 |

## 常见问题

### 连接失败

1. 检查 WiFi 是否正常连接
2. 确认 AccessToken 和 ProjectKey 正确
3. 确认服务器地址和端口正确
4. 检查设备是否已在平台创建

### 消息未收到

1. 确认已正确设置回调函数
2. 确认在主循环中调用 `client.check_msg()`
3. 检查订阅的主题是否正确

### 一型一密失败

1. 确认在控制台开启了设备的动态注册功能
2. 确认 TypeKey 和 DeviceKey 正确
3. 检查 API Endpoint 地址是否正确

## 相关链接

- [ThingsCloud 官网](https://www.thingscloud.xyz)
- [ThingsCloud 文档](https://www.thingscloud.xyz/docs)
- [MQTT 接入文档](https://www.thingscloud.xyz/docs/guide/connect-device/mqtt.html)
