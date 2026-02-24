"""
ThingsCloud DHT11/DHT22 Sensor Example
======================================

This example demonstrates how to use ThingsCloud MicroPython SDK
to report temperature and humidity data from DHT11/DHT22 sensors.

Hardware:
- ESP32 or ESP8266 development board
- DHT11 or DHT22 sensor
- 4.7k Ohm resistor (for DHT22 pull-up)

Wiring:
- DHT data pin -> GPIO 4 (can be changed)
- DHT VCC -> 3.3V
- DHT GND -> GND

Usage:
1. Copy thingscloud_mqtt_lib.py to your device
2. Update the configuration below with your credentials
3. Run this script

Author: ThingsCloud Team
License: MIT
"""

import time
import network
from machine import Pin
import dht
import machine

# Import ThingsCloud MQTT library
from thingscloud_mqtt_lib import ThingsCloudMQTTClient

# ==================== Configuration ====================

# WiFi Configuration
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ThingsCloud Configuration
# Get these from ThingsCloud console: Device Details > Connection
THINGSCLOUD_SERVER = "YOUR_MQTT_HOST"  # Change to your region endpoint
THINGSCLOUD_PORT = 1883
PROJECT_KEY = "YOUR_PROJECT_KEY"    # Project ProjectKey

# Choose one of the following authentication modes:

# Mode 1: Direct connection with access_token (recommended for development)
ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"  # Device AccessToken

# Mode 2: Dynamic certificate mode (one-device-type-one-secret)
# Uncomment and configure below for production deployment
# DEVICE_KEY = "your_device_key"  # Device unique identifier
# TYPE_KEY = "your_type_key"      # Device type key
# API_ENDPOINT = "your_api_endpoint"  # API endpoint

# Sensor Configuration
DHT_PIN = 4          # GPIO pin connected to DHT data pin
DHT_TYPE = "DHT22"   # Change to "DHT11" if using DHT11
REPORT_INTERVAL = 60 # Report interval in seconds

# ==================== End Configuration ====================


class DHTSensorApp:
    """DHT Sensor Application for ThingsCloud"""

    def __init__(self):
        self.wlan = None
        self.client = None
        self.sensor = None
        self.last_report = 0
        self.report_count = 0

    def connect_wifi(self):
        """Connect to WiFi network"""
        print("Connecting to WiFi...")
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        # Wait for connection
        max_wait = 30
        while max_wait > 0:
            if self.wlan.isconnected():
                break
            max_wait -= 1
            print("Waiting for WiFi connection...")
            time.sleep(1)

        if self.wlan.isconnected():
            print("WiFi connected!")
            print("IP Address:", self.wlan.ifconfig()[0])
            return True
        else:
            print("Failed to connect to WiFi")
            return False

    def init_sensor(self):
        """Initialize DHT sensor"""
        if DHT_TYPE == "DHT11":
            self.sensor = dht.DHT11(Pin(DHT_PIN))
        else:
            self.sensor = dht.DHT22(Pin(DHT_PIN))
        print("DHT sensor initialized on GPIO", DHT_PIN)

    def connect_thingscloud(self):
        """Connect to ThingsCloud MQTT broker"""
        print("Connecting to ThingsCloud...")
        print("Server:", THINGSCLOUD_SERVER)

        self.client = ThingsCloudMQTTClient(
            project_key=PROJECT_KEY,
            server=THINGSCLOUD_SERVER,
            port=THINGSCLOUD_PORT
        )

        # Set callbacks
        self.client.on_connect(self._on_connect)
        self.client.on_disconnect(self._on_disconnect)
        self.client.on_attributes_response(self._on_attributes_response)
        self.client.on_attributes_push(self._on_attributes_push)

        try:
            # Check which authentication mode to use
            if ACCESS_TOKEN and ACCESS_TOKEN != "YOUR_ACCESS_TOKEN":
                # Mode 1: Direct connection with access_token
                self.client.access_token = ACCESS_TOKEN
                self.client.connect()
            elif 'DEVICE_KEY' in globals() and 'TYPE_KEY' in globals() and 'API_ENDPOINT' in globals():
                # Mode 2: Dynamic certificate mode
                self.client.connect_with_device_cert(
                    device_key=DEVICE_KEY,
                    type_key=TYPE_KEY,
                    api_endpoint=API_ENDPOINT
                )
            else:
                print("Error: Please configure either ACCESS_TOKEN or DEVICE_KEY/TYPE_KEY/API_ENDPOINT")
                return False

            print("Connected to ThingsCloud!")
            return True
        except Exception as e:
            print("Failed to connect to ThingsCloud:", e)
            return False

    def _on_connect(self):
        """Callback when connected to ThingsCloud"""
        print("MQTT connected callback")

        # Get initial attributes from cloud
        self.client.get_attributes(request_id=1)

    def _on_disconnect(self):
        """Callback when disconnected from ThingsCloud"""
        print("MQTT disconnected callback")

    def _on_attributes_response(self, response):
        """Callback for attributes report response"""
        if response.get("result") == 1:
            print("Attributes report successful")
        else:
            print("Attributes report failed:", response)

    def _on_attributes_push(self, attributes):
        """Callback for attributes pushed from cloud"""
        print("Received pushed attributes:", attributes)

    def read_sensor(self):
        """Read sensor values"""
        try:
            self.sensor.measure()
            temperature = self.sensor.temperature()
            humidity = self.sensor.humidity()

            # Validate readings
            if DHT_TYPE == "DHT22":
                if not (-40 <= temperature <= 80):
                    print("Temperature out of range:", temperature)
                    return None, None
                if not (0 <= humidity <= 100):
                    print("Humidity out of range:", humidity)
                    return None, None
            else:  # DHT11
                if not (0 <= temperature <= 50):
                    print("Temperature out of range:", temperature)
                    return None, None
                if not (20 <= humidity <= 90):
                    print("Humidity out of range:", humidity)
                    return None, None

            return temperature, humidity

        except OSError as e:
            print("Failed to read sensor:", e)
            return None, None

    def report_data(self, temperature, humidity):
        """Report sensor data to ThingsCloud"""
        if temperature is None or humidity is None:
            return False

        attributes = {
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1)
        }

        try:
            self.client.report_attributes(attributes)
            self.report_count += 1
            print(f"[{self.report_count}] Reported - Temperature: {temperature:.1f}C, Humidity: {humidity:.1f}%")
            return True
        except Exception as e:
            print("Failed to report data:", e)
            return False

    def run(self):
        """Main application loop"""
        print("=" * 50)
        print("ThingsCloud DHT Sensor Example")
        print("=" * 50)

        # Connect WiFi
        if not self.connect_wifi():
            print("WiFi connection failed, restarting...")
            time.sleep(5)
            machine.reset()

        # Initialize sensor
        self.init_sensor()

        # Connect to ThingsCloud
        if not self.connect_thingscloud():
            print("ThingsCloud connection failed, restarting...")
            time.sleep(5)
            machine.reset()

        print("\nStarting sensor monitoring...")
        print(f"Report interval: {REPORT_INTERVAL} seconds")
        print("-" * 50)

        # Main loop
        while True:
            try:
                current_time = time.time()

                # Check if it's time to report
                if current_time - self.last_report >= REPORT_INTERVAL:
                    # Read sensor
                    temperature, humidity = self.read_sensor()

                    # Report to ThingsCloud
                    if temperature is not None and humidity is not None:
                        self.report_data(temperature, humidity)

                    self.last_report = current_time

                # Process MQTT messages
                self.client.check_msg()

                # Small delay to prevent CPU hogging
                time.sleep(1)

            except OSError as e:
                print("Connection error:", e)
                print("Reconnecting...")
                time.sleep(5)

                # Try to reconnect
                if not self.wlan.isconnected():
                    if not self.connect_wifi():
                        continue

                if not self.client.is_connected():
                    if not self.connect_thingscloud():
                        continue

            except Exception as e:
                print("Unexpected error:", e)
                time.sleep(5)


def main():
    """Main entry point"""
    app = DHTSensorApp()
    app.run()


if __name__ == "__main__":
    main()
