"""
ThingsCloud Receive Pushed Attributes Example
=============================================

This example demonstrates how to receive attributes pushed from
ThingsCloud cloud platform.

Attributes push allows the cloud to send configuration or control
data to the device. This is useful for:
- Remote configuration updates
- Setting thresholds or parameters
- Control commands (as attributes)

MQTT Topic: attributes/push (subscribe)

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


# Global variables to store received attributes
received_attributes = {}


def on_attributes_push(attributes):
    """
    Callback for attributes pushed from cloud

    Args:
        attributes: Dictionary of attribute key-value pairs
    """
    global received_attributes

    print("\n" + "=" * 40)
    print("Received pushed attributes:")
    for key, value in attributes.items():
        print("  {}: {}".format(key, value))
        received_attributes[key] = value
    print("=" * 40)

    # Handle specific attributes
    if "report_interval" in attributes:
        new_interval = attributes["report_interval"]
        print("Updating report interval to:", new_interval)

    if "threshold" in attributes:
        new_threshold = attributes["threshold"]
        print("Updating threshold to:", new_threshold)

    if "led_state" in attributes:
        led_state = attributes["led_state"]
        print("Setting LED to:", "ON" if led_state else "OFF")
        # Here you would control actual hardware
        # e.g., led.value(1 if led_state else 0)


def on_attributes_get_response(response, request_id):
    """Callback for attributes get response"""
    print("\nReceived attributes get response (request_id={}):".format(request_id))
    if "data" in response:
        for key, value in response["data"].items():
            print("  {}: {}".format(key, value))


def main():
    """Main function demonstrating receiving pushed attributes"""
    print("=" * 50)
    print("ThingsCloud Receive Pushed Attributes Example")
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

    # Set callback for pushed attributes
    client.on_attributes_push(on_attributes_push)
    client.on_attributes_get_response(on_attributes_get_response)

    try:
        client.connect()
        print("Connected to ThingsCloud\n")

        # Request current attributes from cloud
        print("Requesting current attributes from cloud...")
        client.get_attributes(request_id=1)

        print("\nWaiting for pushed attributes from cloud...")
        print("You can push attributes from:")
        print("  - ThingsCloud Console > Device Details > Debug")
        print("  - ThingsCloud API")
        print("  - Application integration")
        print("-" * 50)

        heartbeat_counter = 0

        while True:
            # Process incoming messages
            client.check_msg()

            # Send periodic heartbeat and report current state
            heartbeat_counter += 1
            if heartbeat_counter >= 60:  # Every 60 seconds
                heartbeat_counter = 0
                # Report current state (including any received attributes)
                client.report_attributes({
                    "online": True,
                    "last_update": int(time.time())
                })
                print("[Heartbeat] Reported status")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\nStopping...")
    except Exception as e:
        print("Error:", e)
    finally:
        client.disconnect()
        print("Disconnected")


if __name__ == "__main__":
    main()
