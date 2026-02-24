# Receive Pushed Attributes Example

接收下发属性示例。

## 说明

本示例演示如何接收从 ThingsCloud 云端下发的属性（如配置更新、控制参数等）。

## MQTT 主题

- 订阅：`attributes/push`

## 使用方法

1. 修改 `main.py` 中的配置
2. 运行程序
3. 从 ThingsCloud 控制台或 API 下发属性

## 下发方式

1. **控制台**：设备详情 > 调试 > 属性下发
2. **API**：调用属性下发接口

## API

```python
def on_attributes_push(attributes):
    print("Received:", attributes)
    # 处理下发的属性

client.on_attributes_push(on_attributes_push)
```

## 适用场景

- 远程配置更新
- 参数设置
- 控制命令（通过属性）
