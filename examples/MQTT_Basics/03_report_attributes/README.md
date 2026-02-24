# Report Attributes Example

上报属性示例。

## 说明

本示例演示如何向 ThingsCloud 上报设备属性（如传感器数据、设备状态等）。

## MQTT 主题

- 发布：`attributes`
- 订阅：`attributes/response`

## 使用方法

1. 修改 `main.py` 中的配置
2. 运行程序
3. 设备将定时上报模拟的温湿度数据

## API

```python
client.report_attributes({
    "temperature": 25.5,
    "humidity": 60,
    "status": "normal"
})
```

## 适用场景

- 传感器数据上报
- 设备状态同步
- 周期性数据采集
