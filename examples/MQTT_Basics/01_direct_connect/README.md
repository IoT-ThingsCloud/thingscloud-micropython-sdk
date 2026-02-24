# MQTT Direct Connection Example

MQTT 直接连接示例，使用 access_token 认证。

## 说明

本示例演示如何使用 AccessToken 直接连接到 ThingsCloud MQTT 服务器。

## 使用方法

1. 修改 `main.py` 中的配置：
   - `WIFI_SSID`: WiFi 名称
   - `WIFI_PASSWORD`: WiFi 密码
   - `PROJECT_KEY`: 项目密钥
   - `ACCESS_TOKEN`: 设备访问令牌
   - `SERVER`: MQTT 服务器地址

2. 运行程序

## 适用场景

- 开发调试阶段
- 快速原型验证
- 单设备测试

## 获取凭证

在 ThingsCloud 控制台创建设备后，在设备详情页的「连接」页面获取：
- AccessToken
- ProjectKey
- MQTT 接入点
