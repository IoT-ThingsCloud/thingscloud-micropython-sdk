# Report Events Example

上报事件示例。

## 说明

本示例演示如何向 ThingsCloud 上报设备事件（如告警、按钮按下等）。

## MQTT 主题

- 发布：`event/report/<id>`

## 使用方法

1. 修改 `main.py` 中的配置
2. 运行程序
3. 设备将定时上报不同类型的事件

## API

```python
client.report_event("alert", {
    "level": "warning",
    "message": "Temperature exceeds threshold"
})
```

## 事件类型

本示例模拟以下事件：
- `temperature_alert`: 温度告警
- `button_press`: 按钮按下
- `device_status`: 设备状态
- `sensor_reading`: 传感器读数

## 适用场景

- 告警通知
- 用户操作记录
- 设备异常报告
