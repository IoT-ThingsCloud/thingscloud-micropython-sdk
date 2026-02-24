"""
ThingsCloud MQTT Direct Connection Example
==========================================

This example demonstrates how to connect to ThingsCloud MQTT broker
using access_token (direct connection mode).

This is the recommended mode for development and debugging.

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
# Get these from ThingsCloud console: Device Details > Connection
PROJECT_KEY = "YOUR_PROJECT_KEY"
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"
SERVER = "YOUR_MQTT_HOST"
PORT = 1883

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


def main():
    """Main function demonstrating direct connection"""
    print("=" * 50)
    print("ThingsCloud MQTT Direct Connection Example")
    print("=" * 50)

    # Connect WiFi
    wlan = connect_wifi()
    if not wlan:
        return

    # Create ThingsCloud MQTT client
    # In direct connection mode, access_token is required
    client = ThingsCloudMQTTClient(
        project_key=PROJECT_KEY,
        server=SERVER,
        port=PORT,
        access_token=ACCESS_TOKEN
    )

    # Set callbacks
    client.on_connect(on_connect)
    client.on_disconnect(on_disconnect)

    # Connect to ThingsCloud
    print("\nConnecting to ThingsCloud...")
    print("Server:", SERVER)
    print("Port:", PORT)

    try:
        client.connect()
        print("\nConnection successful!")

        # Report initial attributes
        client.report_attributes({
            "device_status": "online",
            "connection_mode": "direct"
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
