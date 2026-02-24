"""
ThingsCloud Report Attributes Example
=====================================

This example demonstrates how to report device attributes to ThingsCloud.

Attributes are used to represent the current state of a device,
such as sensor readings, status, configuration, etc.

MQTT Topic: attributes (publish)
Response Topic: attributes/response (subscribed automatically)

Author: ThingsCloud Team
License: MIT
"""

import time
import network
import random
from thingscloud_mqtt_lib import ThingsCloudMQTTClient

# ==================== Configuration ====================

# WiFi Configuration
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ThingsCloud Configuration
PROJECT_KEY = "YOUR_PROJECT_KEY"
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"
SERVER = "YOUR_MQTT_HOST"
PORT = 1883

# Report interval in seconds
REPORT_INTERVAL = 10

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


def on_attributes_response(response):
    """Callback for attributes report response"""
    if response.get("result") == 1:
        print("Attributes reported successfully")
    else:
        print("Attributes report failed:", response)


def main():
    """Main function demonstrating attribute reporting"""
    print("=" * 50)
    print("ThingsCloud Report Attributes Example")
    print("=" * 50)

    # Connect WiFi
    wlan = connect_wifi()
    if not wlan:
        return

    # Create and connect client
    client = ThingsCloudMQTTClient(
        project_key=PROJECT_KEY,
        server=SERVER,
        port=PORT,
        access_token=ACCESS_TOKEN
    )

    # Set callback for attribute report response
    client.on_attributes_response(on_attributes_response)

    try:
        client.connect()
        print("Connected to ThingsCloud\n")

        report_count = 0
        last_report = 0

        print("Starting to report attributes every {} seconds...".format(REPORT_INTERVAL))
        print("-" * 50)

        while True:
            current_time = time.time()

            # Report at interval
            if current_time - last_report >= REPORT_INTERVAL:
                report_count += 1

                # Simulate sensor data
                temperature = round(20 + random.uniform(-5, 10), 1)
                humidity = round(50 + random.uniform(-20, 30), 1)

                # Report attributes
                attributes = {
                    "temperature": temperature,
                    "humidity": humidity,
                    "report_count": report_count,
                    "timestamp": int(current_time)
                }

                client.report_attributes(attributes)
                print("[{}] Reported: temp={}C, humidity={}%".format(
                    report_count, temperature, humidity))

                last_report = current_time

            # Process incoming messages
            client.check_msg()
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nStopping...")
    except Exception as e:
        print("Error:", e)
    finally:
        client.disconnect()
        print("Disconnected")


if __name__ == "__main__":
    main()
