# Custom Data Stream Example

自定义数据流示例。

## 说明

本示例演示如何使用自定义 MQTT 主题进行数据通信，支持 JSON 格式数据和二进制原始数据。

## MQTT 主题

- 发布：`custom/data/<stream_name>`
- 订阅：`custom/data/<stream_name>/response`

## 使用方法

1. 修改 `main.py` 中的配置
2. 运行程序
3. 设备将定时发送不同类型的数据流

## 数据类型

本示例演示三种数据类型：

1. **传感器数组数据**：多个传感器的读数
2. **波形数据**：模拟的采样数据
3. **二进制数据**：原始字节数据

## API

```python
# 发送 JSON 数据
client.publish("custom/data/stream_name", {"key": "value"})

# 发送二进制数据
client.publish("custom/binary/stream_name", bytes_data)

# 接收自定义数据
client.set_callback(on_custom_message)
client.subscribe("custom/data/#")
```

## 适用场景

- 高频数据流
- 自定义协议
- 二进制数据传输
- 批量数据上传
