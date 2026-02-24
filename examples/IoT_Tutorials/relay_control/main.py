"""
ThingsCloud Relay Control Example
=================================

This example demonstrates how to use ThingsCloud MicroPython SDK
to control a relay switch through commands from ThingsCloud platform.

Features:
- Receive switch commands from ThingsCloud
- Control relay on/off
- Report relay status back to cloud
- Support for multiple relay control

Hardware:
- ESP32 or ESP8266 development board
- Relay module (active high or active low)
- Optional: LED for status indication

Wiring:
- Relay IN pin -> GPIO 5 (can be changed)
- Relay VCC -> 5V or 3.3V (check relay module specs)
- Relay GND -> GND
- Optional: Status LED -> GPIO 2

Usage:
1. Copy thingscloud_mqtt_lib.py to your device
2. Update the configuration below with your credentials
3. Run this script
4. Send commands from ThingsCloud console or API

Command format (from ThingsCloud):
{
    "method": "setSwitch",
    "params": {
        "switch": true
    },
    "id": 123
}

Author: ThingsCloud Team
License: MIT
"""

import time
import network
from machine import Pin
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

# Relay Configuration
RELAY_PIN = 5           # GPIO pin connected to relay IN
RELAY_ACTIVE_LOW = True # Set to True if relay is active low (most relay modules)
LED_PIN = 2             # Status LED pin (built-in LED on most boards)

# Heartbeat Configuration
HEARTBEAT_INTERVAL = 300  # Report status every 5 minutes

# ==================== End Configuration ====================


class RelayControlApp:
    """Relay Control Application for ThingsCloud"""

    def __init__(self):
        self.wlan = None
        self.client = None
        self.relay = None
        self.led = None
        self.switch_state = False
        self.last_heartbeat = 0
        self.command_count = 0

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

    def init_hardware(self):
        """Initialize relay and LED"""
        # Initialize relay
        self.relay = Pin(RELAY_PIN, Pin.OUT)
        self.set_relay(False)  # Turn off relay initially

        # Initialize LED
        if LED_PIN is not None:
            self.led = Pin(LED_PIN, Pin.OUT)
            self.led.value(0)  # Turn off LED initially

        print("Hardware initialized")
        print(f"Relay pin: GPIO{RELAY_PIN}, Active low: {RELAY_ACTIVE_LOW}")

    def set_relay(self, state):
        """Set relay state"""
        if RELAY_ACTIVE_LOW:
            self.relay.value(0 if state else 1)  # Inverted logic
        else:
            self.relay.value(1 if state else 0)  # Normal logic

        self.switch_state = state

        # Update LED
        if self.led:
            self.led.value(1 if state else 0)

        state_str = "ON" if state else "OFF"
        print(f"Relay turned {state_str}")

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
        self.client.on_command_send(self._on_command)
        self.client.on_attributes_push(self._on_attributes_push)
        self.client.on_attributes_response(self._on_attributes_response)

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

        # Report initial state
        self.report_status()

        # Get current attributes from cloud (if any saved state)
        self.client.get_attributes(request_id=1)

    def _on_disconnect(self):
        """Callback when disconnected from ThingsCloud"""
        print("MQTT disconnected callback")

    def _on_command(self, command):
        """Callback for commands from ThingsCloud"""
        self.command_count += 1
        print(f"\n[{self.command_count}] Received command:", command)

        method = command.get("method", "")
        params = command.get("params", {})
        cmd_id = command.get("id", 0)

        # Handle different command methods
        if method == "setSwitch":
            self._handle_set_switch(params, cmd_id)
        elif method == "toggleSwitch":
            self._handle_toggle_switch(params, cmd_id)
        elif method == "getStatus":
            self._handle_get_status(params, cmd_id)
        else:
            print("Unknown command method:", method)
            # Reply with error
            self.client.reply_command(method, {
                "status": "error",
                "message": f"Unknown method: {method}"
            }, reply_id=cmd_id)

    def _handle_set_switch(self, params, cmd_id):
        """Handle setSwitch command"""
        switch = params.get("switch")

        if switch is None:
            print("Missing 'switch' parameter")
            self.client.reply_command("setSwitch", {
                "status": "error",
                "message": "Missing 'switch' parameter"
            }, reply_id=cmd_id)
            return

        # Set relay state
        self.set_relay(bool(switch))

        # Reply to command
        self.client.reply_command("setSwitch", {
            "status": "success",
            "switch": self.switch_state
        }, reply_id=cmd_id)

        # Report new state to cloud
        self.report_status()

    def _handle_toggle_switch(self, params, cmd_id):
        """Handle toggleSwitch command"""
        # Toggle relay state
        self.set_relay(not self.switch_state)

        # Reply to command
        self.client.reply_command("toggleSwitch", {
            "status": "success",
            "switch": self.switch_state
        }, reply_id=cmd_id)

        # Report new state to cloud
        self.report_status()

    def _handle_get_status(self, params, cmd_id):
        """Handle getStatus command"""
        # Reply with current status
        self.client.reply_command("getStatus", {
            "status": "success",
            "switch": self.switch_state,
            "uptime": time.ticks_ms() // 1000
        }, reply_id=cmd_id)

    def _on_attributes_push(self, attributes):
        """Callback for attributes pushed from cloud"""
        print("Received pushed attributes:", attributes)

        # Handle switch attribute if present
        if "switch" in attributes:
            switch = attributes["switch"]
            print(f"Setting switch to: {switch}")
            self.set_relay(bool(switch))

    def _on_attributes_response(self, response):
        """Callback for attributes report response"""
        if response.get("result") == 1:
            pass  # Success, no need to print every time
        else:
            print("Attributes report failed:", response)

    def report_status(self):
        """Report current status to ThingsCloud"""
        attributes = {
            "switch": self.switch_state,
            "relay_state": "on" if self.switch_state else "off"
        }

        try:
            self.client.report_attributes(attributes)
            print("Reported status:", attributes)
        except Exception as e:
            print("Failed to report status:", e)

    def heartbeat(self):
        """Send periodic heartbeat/status update"""
        current_time = time.time()

        if current_time - self.last_heartbeat >= HEARTBEAT_INTERVAL:
            self.report_status()
            self.last_heartbeat = current_time

    def run(self):
        """Main application loop"""
        print("=" * 50)
        print("ThingsCloud Relay Control Example")
        print("=" * 50)

        # Connect WiFi
        if not self.connect_wifi():
            print("WiFi connection failed, restarting...")
            time.sleep(5)
            machine.reset()

        # Initialize hardware
        self.init_hardware()

        # Connect to ThingsCloud
        if not self.connect_thingscloud():
            print("ThingsCloud connection failed, restarting...")
            time.sleep(5)
            machine.reset()

        print("\nWaiting for commands from ThingsCloud...")
        print("You can send commands from:")
        print("  - ThingsCloud Console > Device Details > Debug")
        print("  - ThingsCloud API")
        print("-" * 50)

        # Main loop
        while True:
            try:
                # Process MQTT messages
                self.client.check_msg()

                # Send heartbeat
                self.heartbeat()

                # Small delay to prevent CPU hogging
                time.sleep(0.1)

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
    app = RelayControlApp()
    app.run()


if __name__ == "__main__":
    main()
