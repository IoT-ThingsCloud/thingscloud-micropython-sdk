"""
ThingsCloud Report Events Example
=================================

This example demonstrates how to report events to ThingsCloud.

Events are used to represent occurrences or incidents that happen
on the device, such as alerts, alarms, button presses, etc.

MQTT Topic: event/report/<id> (publish)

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

# Event report interval in seconds
EVENT_INTERVAL = 15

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


def main():
    """Main function demonstrating event reporting"""
    print("=" * 50)
    print("ThingsCloud Report Events Example")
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

    try:
        client.connect()
        print("Connected to ThingsCloud\n")

        event_count = 0
        last_event = 0

        print("Starting to report events every {} seconds...".format(EVENT_INTERVAL))
        print("-" * 50)

        while True:
            current_time = time.time()

            # Report at interval
            if current_time - last_event >= EVENT_INTERVAL:
                event_count += 1

                # Simulate different types of events
                event_type = event_count % 4

                if event_type == 0:
                    # Temperature alert event
                    method = "temperature_alert"
                    params = {
                        "level": "warning",
                        "temperature": round(35 + random.uniform(0, 10), 1),
                        "threshold": 35,
                        "message": "Temperature exceeds threshold"
                    }
                elif event_type == 1:
                    # Button press event
                    method = "button_press"
                    params = {
                        "button_id": 1,
                        "press_type": "short",
                        "duration_ms": random.randint(50, 200)
                    }
                elif event_type == 2:
                    # Device status event
                    method = "device_status"
                    params = {
                        "status": "normal",
                        "uptime_seconds": int(current_time),
                        "free_memory": random.randint(20000, 40000)
                    }
                else:
                    # Custom event
                    method = "sensor_reading"
                    params = {
                        "sensor_type": "DHT22",
                        "values": {
                            "temperature": round(25 + random.uniform(-5, 5), 1),
                            "humidity": round(60 + random.uniform(-10, 10), 1)
                        }
                    }

                # Report event
                client.report_event(method, params, event_id=event_count)
                print("[{}] Event: {}".format(event_count, method))
                print("    Params:", params)

                last_event = current_time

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
