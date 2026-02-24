# 🚀 ThingsCloud MicroPython SDK

MicroPython SDK for ThingsCloud IoT platform, helping developers quickly connect ESP32/ESP8266 devices to ThingsCloud.

[中文文档](README.md)

## ✨ Features

- 📡 Lightweight MQTT client optimized for ThingsCloud
- 🔧 Simple and easy-to-use API without MQTT knowledge
- 📊 Complete functionality: attribute reporting, command receiving, event reporting
- 🔐 Two authentication modes: direct connection and dynamic certificate
- 📁 Complete example code for quick start

## 🖥 Supported Hardware

This SDK supports all hardware platforms running MicroPython, including but not limited to:

| Chip/Board | Description |
|------------|-------------|
| **ESP32** | Espressif ESP32 series, with WiFi and Bluetooth |
| **ESP8266** | Espressif ESP8266 series, low-cost WiFi solution |
| **STM32** | STMicroelectronics STM32 series microcontrollers |
| **RP2040** | Raspberry Pi Pico series (requires network module) |
| **RPi Pico W** | Raspberry Pi Pico W (built-in WiFi) |
| **Pyboard** | Official MicroPython development board |

> 💡 **Note**: When using non-ESP32/ESP8266 platforms, you need to configure network connectivity modules yourself.

## 📥 Installation

1. Copy `thingscloud_mqtt_lib.py` to your MicroPython device
2. Copy example files as needed

Upload files using Thonny IDE or uPyCraft IDE.

## 🚀 Quick Start

### 1. Get Device Credentials

After creating a device in ThingsCloud console, get from device details page:

- **AccessToken**: Device access token (MQTT username)
- **ProjectKey**: Project key (MQTT password)
- **MQTT Endpoint**: Server address and port

### 2. Authentication Modes

SDK supports two authentication modes:

#### Mode 1: Direct Connection (Recommended for Development)

Connect directly using AccessToken, suitable for development and debugging:

```python
from thingscloud_mqtt_lib import ThingsCloudMQTTClient
import time

# Create client
client = ThingsCloudMQTTClient(
    project_key="YOUR_PROJECT_KEY",
    server="YOUR_MQTT_HOST",
    port=1883,
    access_token="YOUR_ACCESS_TOKEN"
)

# Connect to ThingsCloud
client.connect()

# Report attributes
client.report_attributes({
    "temperature": 25.5,
    "humidity": 60
})

# Keep connection and process messages
while True:
    client.check_msg()
    time.sleep(1)
```

#### Mode 2: Dynamic Certificate (Recommended for Production)

Use DeviceKey and TypeKey to dynamically fetch AccessToken, suitable for production deployment:

```python
from thingscloud_mqtt_lib import ThingsCloudMQTTClient

# Create client (no access_token needed)
client = ThingsCloudMQTTClient(
    project_key="YOUR_PROJECT_KEY",
    server="YOUR_MQTT_HOST",
    port=1883
)

# Connect using dynamic certificate mode
# Device will be automatically created and AccessToken obtained
client.connect_with_device_cert(
    device_key="your_device_key",       # Device unique identifier
    type_key="your_type_key",           # Device type identifier
    api_endpoint="your_api_endpoint"
)

# After connection, use normally
client.report_attributes({"temperature": 25.5})
```

### 3. Report Attributes

After connection, the device can report attribute data to the cloud at any time:

```python
# Report single attribute
client.report_attributes({"temperature": 25.5})

# Report multiple attributes
client.report_attributes({
    "temperature": 25.5,
    "humidity": 60,
    "status": "online"
})

# Set report response callback (optional)
def on_attributes_response(response):
    if response.get("result") == 1:
        print("Report successful")
    else:
        print("Report failed:", response)

client.on_attributes_response(on_attributes_response)
```

### 4. Receive Pushed Attributes

The device can receive attributes pushed from the cloud for configuration updates or remote control:

```python
def on_attributes_push(attributes):
    print("Received pushed attributes:", attributes)

    # Handle pushed attributes
    if "switch" in attributes:
        switch_state = attributes["switch"]
        print(f"Setting switch state: {switch_state}")
        # Execute switch control logic...

    if "report_interval" in attributes:
        interval = attributes["report_interval"]
        print(f"Updating report interval: {interval}s")

# Set attribute push callback
client.on_attributes_push(on_attributes_push)
```

### 5. Receive Commands

The device can receive commands from the cloud, execute them, and reply with results:

```python
def on_command(command):
    method = command.get("method")
    params = command.get("params")
    cmd_id = command.get("id")

    print(f"Received command: {method}, params: {params}")

    # Execute command logic...

    # Reply to command
    client.reply_command(method, {"status": "success"}, reply_id=cmd_id)

# Set command callback
client.on_command_send(on_command)
```

## 📂 Examples

### Directory Structure

```
examples/
├── MQTT_Basics/                    # MQTT Basic Examples
│   ├── 01_direct_connect/          # Direct connection
│   ├── 02_dynamic_cert/            # Dynamic certificate connection
│   ├── 03_report_attributes/       # Report attributes
│   ├── 04_report_events/           # Report events
│   ├── 05_receive_pushed_attributes/ # Receive pushed attributes
│   ├── 06_receive_commands/        # Receive commands
│   ├── 07_custom_data_stream/      # Custom data stream
│   └── README.md
└── IoT_Tutorials/                  # IoT Application Tutorials
    ├── dht_sensor/                 # DHT Temperature & Humidity Sensor
    └── relay_control/              # Relay Control
```

### MQTT_Basics - MQTT Basic Examples

Covering various MQTT communication scenarios:
- Direct connection and dynamic certificate connection
- Attribute and event reporting
- Receive pushed attributes and commands from cloud
- Custom data stream communication

### IoT_Tutorials - IoT Application Tutorials

#### DHT11/DHT22 Temperature & Humidity Sensor

- Periodic DHT11/DHT22 sensor reading
- Automatic temperature and humidity reporting
- Configurable reporting interval
- Support for both authentication modes

#### Relay Control

- Receive switch commands from ThingsCloud
- Control relay on/off
- Automatic status reporting
- Heartbeat support

## 📖 API Reference

### ThingsCloudMQTTClient

#### Initialization

```python
client = ThingsCloudMQTTClient(
    project_key,      # Project ProjectKey (required)
    server,           # MQTT server address (required)
    port=1883,        # Port number
    access_token=None # Device AccessToken (optional, for dynamic cert mode)
)
```

#### Connection Methods

```python
# Mode 1: Direct connection (requires access_token set first)
client.connect()

# Mode 2: Dynamic certificate mode
client.connect_with_device_cert(
    device_key="your_device_type",
    type_key="your_type_key",
    api_endpoint="your_api_endpoint"
)

client.disconnect()        # Disconnect
client.is_connected()      # Check connection status
client.check_msg()         # Check messages (non-blocking)
client.wait_msg()          # Wait for messages (blocking)
```

#### Attributes

```python
# Report attributes
client.report_attributes({"temperature": 25.5})

# Get attributes
client.get_attributes(["temperature"])  # Get specific attributes
client.get_attributes()                  # Get all attributes

# Set attribute push callback
client.on_attributes_push(callback)
# callback(attributes_dict)

# Set attribute report response callback
client.on_attributes_response(callback)
# callback(response_dict)
```

#### Commands

```python
# Set command receive callback
client.on_command_send(callback)
# callback(command_dict)
# command_dict: {"method": "...", "params": {...}, "id": ...}

# Reply to command
client.reply_command(method, params, reply_id)
```

#### Events

```python
# Report event
client.report_event("alert", {"level": "warning"})
```

#### Certificate Fetch Callback

```python
# Set certificate fetch result callback (dynamic cert mode)
client.on_fetch_cert(callback)
# callback(success, device_info)
```

## 📡 MQTT Topics

- [MQTT Integration Guide](https://www.thingscloud.xyz/docs/guide/connect-device/mqtt.html)


## ❓ FAQ

**Q: Connection failed?**

A: Check the following:
1. WiFi connection is normal
2. AccessToken and ProjectKey are correct
3. Server address and port are correct
4. Device is created in the platform

**Q: How to use dynamic certificate mode?**

A: Dynamic certificate mode is suitable for production devices. Only need to configure ProjectKey, TypeKey and DeviceKey, the device will automatically obtain AccessToken. You need to enable dynamic registration in the console.

**Q: How to debug?**

A: Use the device debug feature in ThingsCloud console to view message traffic.

## 📄 License

MIT License

## 🔗 Links

- [ThingsCloud Website](https://www.thingscloud.xyz)
- [ThingsCloud Documentation](https://www.thingscloud.xyz/docs)
- [MQTT Integration Guide](https://www.thingscloud.xyz/docs/guide/connect-device/mqtt.html)
