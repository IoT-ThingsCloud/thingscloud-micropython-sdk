"""
ThingsCloud MQTT Dynamic Certificate Example
============================================

This example demonstrates how to connect to ThingsCloud MQTT broker
using one-device-type-one-secret (dynamic certificate) mode.

This mode is recommended for production deployment, where devices
automatically obtain access_token from the server.

Prerequisites:
- Enable dynamic registration in ThingsCloud console
- Create a device type and get TypeKey
- Each device needs a unique DeviceKey

Author: ThingsCloud Team
License: MIT
"""

import time
import network
from thingscloud_mqtt_lib import ThingsCloudMQTTClient

# ==================== Configuration ====================

# WiFi Configuration
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ThingsCloud Configuration
PROJECT_KEY = "YOUR_PROJECT_KEY"
SERVER = "YOUR_MQTT_HOST"
PORT = 1883

# Dynamic Certificate Configuration
DEVICE_KEY = "your_device_key"  # Unique identifier for this device
TYPE_KEY = "your_type_key"      # Device type key from console
API_ENDPOINT = "your_api_endpoint"  # API endpoint

# ==================== End Configuration ====================


def connect_wifi():
    """Connect to WiFi network"""
    print("Connecting to WiFi...")
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    max_wait = 30
    while max_wait > 0:
        if wlan.isconnected():
            break
        max_wait -= 1
        print("Waiting for WiFi connection...")
        time.sleep(1)

    if wlan.isconnected():
        print("WiFi connected!")
        print("IP Address:", wlan.ifconfig()[0])
        return wlan
    else:
        print("Failed to connect to WiFi")
        return None


def on_connect():
    """Callback when connected to ThingsCloud"""
    print("Connected to ThingsCloud successfully!")


def on_disconnect():
    """Callback when disconnected from ThingsCloud"""
    print("Disconnected from ThingsCloud")


def on_fetch_cert(success, device_info):
    """Callback when certificate fetch completes"""
    if success:
        print("Certificate fetched successfully!")
        print("Device info:", device_info)
    else:
        print("Failed to fetch certificate:", device_info)


def main():
    """Main function demonstrating dynamic certificate connection"""
    print("=" * 50)
    print("ThingsCloud MQTT Dynamic Certificate Example")
    print("=" * 50)

    # Connect WiFi
    wlan = connect_wifi()
    if not wlan:
        return

    # Create ThingsCloud MQTT client
    # Note: access_token is NOT set here, it will be fetched dynamically
    client = ThingsCloudMQTTClient(
        project_key=PROJECT_KEY,
        server=SERVER,
        port=PORT
    )

    # Set callbacks
    client.on_connect(on_connect)
    client.on_disconnect(on_disconnect)
    client.on_fetch_cert(on_fetch_cert)

    # Connect using dynamic certificate mode
    print("\nConnecting to ThingsCloud...")
    print("Server:", SERVER)
    print("API Endpoint:", API_ENDPOINT)
    print("Device Key:", DEVICE_KEY)
    print("Type Key:", TYPE_KEY)

    try:
        # This will:
        # 1. Fetch access_token from API using device_key and type_key
        # 2. Connect to MQTT broker with the obtained access_token
        client.connect_with_device_cert(
            device_key=DEVICE_KEY,
            type_key=TYPE_KEY,
            api_endpoint=API_ENDPOINT
        )

        print("\nConnection successful!")

        # Report initial attributes
        client.report_attributes({
            "device_status": "online",
            "connection_mode": "dynamic_cert",
            "device_key": DEVICE_KEY
        })
        print("Reported initial attributes")

        # Keep connection alive
        print("\nMaintaining connection... (press Ctrl+C to exit)")
        while True:
            client.check_msg()
            time.sleep(1)

    except Exception as e:
        print("Connection failed:", e)
    finally:
        client.disconnect()
        print("Disconnected")


if __name__ == "__main__":
    main()
