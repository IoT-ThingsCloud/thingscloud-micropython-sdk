# Dynamic Certificate Connection Example

一型一密动态证书连接示例。

## 说明

本示例演示如何使用一型一密模式，通过 DeviceKey 和 TypeKey 动态获取 AccessToken 后连接 MQTT。

## 使用方法

1. 在 ThingsCloud 控制台开启设备的动态注册功能
2. 创建设备类型并获取 TypeKey
3. 修改 `main.py` 中的配置：
   - `WIFI_SSID`: WiFi 名称
   - `WIFI_PASSWORD`: WiFi 密码
   - `PROJECT_KEY`: 项目密钥
   - `DEVICE_KEY`: 设备唯一标识
   - `TYPE_KEY`: 设备类型标识
   - `API_ENDPOINT`: API 地址

4. 运行程序

## 适用场景

- 量产设备部署
- 设备自动注册
- 批量设备管理

## 工作原理

1. 设备使用 ProjectKey、DeviceKey、TypeKey 调用 API
2. API 验证后返回 AccessToken
3. 设备使用 AccessToken 连接 MQTT
