"""
ThingsCloud Custom Data Stream Example
======================================

This example demonstrates how to use custom data streams
with ThingsCloud MQTT.

Custom data streams allow you to:
- Send raw or binary data
- Use custom topic structures
- Implement custom protocols
- Stream high-frequency data

Custom Topics Format:
- Publish: custom/data/<stream_name>
- Subscribe: custom/data/<stream_name>/response

Author: ThingsCloud Team
License: MIT
"""

import time
import network
import random
import ujson as json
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

# Custom data stream settings
STREAM_NAME = "sensor_raw"
REPORT_INTERVAL = 5  # seconds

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


# Global client reference
client = None
stream_count = 0


def on_custom_message(topic, msg):
    """
    Callback for custom MQTT messages

    Args:
        topic: Topic string
        msg: Message bytes
    """
    print("\n" + "=" * 40)
    print("Received custom message:")
    print("  Topic:", topic)
    try:
        data = json.loads(msg)
        print("  Data:", data)
    except:
        print("  Raw:", msg)
    print("=" * 40)

    # Handle different custom topics
    if "config" in topic:
        handle_config_update(data)
    elif "control" in topic:
        handle_control_command(data)


def handle_config_update(config):
    """Handle configuration update from custom stream"""
    print("Processing config update:", config)


def handle_control_command(command):
    """Handle control command from custom stream"""
    print("Processing control command:", command)


def send_custom_data_stream(stream_name, data):
    """
    Send data to custom stream

    Args:
        stream_name: Name of the data stream
        data: Data to send (dict will be JSON encoded)
    """
    topic = "custom/data/{}".format(stream_name)

    if isinstance(data, dict):
        payload = json.dumps(data)
    else:
        payload = data

    client.publish(topic, payload)
    print("[Stream] Sent to {}: {}".format(stream_name, data))


def send_binary_data(stream_name, data_bytes):
    """
    Send binary data to custom stream

    Args:
        stream_name: Name of the data stream
        data_bytes: Bytes to send
    """
    topic = "custom/binary/{}".format(stream_name)
    client.publish(topic, data_bytes)
    print("[Binary] Sent {} bytes to {}".format(len(data_bytes), stream_name))


def generate_sensor_array():
    """Generate simulated sensor array data"""
    # Simulate an array of sensor readings (e.g., from multiple sensors)
    readings = []
    for i in range(8):
        readings.append({
            "id": i,
            "value": round(random.uniform(0, 100), 2),
            "status": "ok" if random.random() > 0.1 else "error"
        })
    return readings


def generate_waveform_data():
    """Generate simulated waveform data"""
    # Simulate a simple waveform (e.g., accelerometer or audio sample)
    samples = []
    for i in range(32):
        # Simple sine wave with noise
        t = i / 32 * 2 * 3.14159
        value = 50 + 40 * (1 + 0.1 * random.random())
        samples.append(int(value))
    return samples


def main():
    """Main function demonstrating custom data streams"""
    global client, stream_count

    print("=" * 50)
    print("ThingsCloud Custom Data Stream Example")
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

    # Set raw callback for custom topics
    client.set_callback(on_custom_message)

    try:
        client.connect()
        print("Connected to ThingsCloud\n")

        # Subscribe to custom topics
        client.subscribe("custom/data/+/response")
        client.subscribe("custom/config/#")
        client.subscribe("custom/control/#")
        print("Subscribed to custom topics")

        last_report = 0
        mode = 0  # 0: sensor array, 1: waveform, 2: binary

        print("\nStarting custom data stream...")
        print("Stream name:", STREAM_NAME)
        print("Report interval: {} seconds".format(REPORT_INTERVAL))
        print("-" * 50)

        while True:
            current_time = time.time()

            # Send data at interval
            if current_time - last_report >= REPORT_INTERVAL:
                stream_count += 1
                mode = stream_count % 3

                if mode == 0:
                    # Send sensor array data
                    data = {
                        "type": "sensor_array",
                        "timestamp": int(current_time),
                        "readings": generate_sensor_array(),
                        "stream_id": stream_count
                    }
                    send_custom_data_stream(STREAM_NAME, data)

                elif mode == 1:
                    # Send waveform data
                    data = {
                        "type": "waveform",
                        "timestamp": int(current_time),
                        "samples": generate_waveform_data(),
                        "sample_rate": 1000,
                        "stream_id": stream_count
                    }
                    send_custom_data_stream(STREAM_NAME, data)

                else:
                    # Send binary data (raw bytes)
                    # Example: header + sensor values
                    header = bytes([0xAA, 0x55, 0x01])  # Sync bytes + type
                    values = bytes([random.randint(0, 255) for _ in range(16)])
                    checksum = bytes([sum(values) & 0xFF])
                    binary_data = header + values + checksum
                    send_binary_data(STREAM_NAME + "_raw", binary_data)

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
