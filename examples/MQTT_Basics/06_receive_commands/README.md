# Receive Commands Example

接收下发命令示例。

## 说明

本示例演示如何接收和处理从 ThingsCloud 云端下发的命令，并回复执行结果。

## MQTT 主题

- 订阅：`command/send/+`
- 发布：`command/reply/<id>`

## 使用方法

1. 修改 `main.py` 中的配置
2. 运行程序
3. 从 ThingsCloud 控制台或 API 发送命令

## 支持的命令

| 命令 | 参数 | 说明 |
|------|------|------|
| `setSwitch` | `{"switch": true/false}` | 设置开关状态 |
| `toggleSwitch` | `{}` | 切换开关状态 |
| `setBrightness` | `{"brightness": 0-100}` | 设置亮度 |
| `setMode` | `{"mode": "auto/manual/sleep"}` | 设置模式 |
| `getStatus` | `{}` | 获取设备状态 |
| `reset` | `{}` | 重置设备 |

## API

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

## 适用场景

- 设备控制
- 远程操作
- 状态查询
