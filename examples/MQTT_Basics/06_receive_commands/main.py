"""
ThingsCloud Receive Commands Example
====================================

This example demonstrates how to receive and handle commands
from ThingsCloud cloud platform.

Commands are used for device control, such as:
- Switch on/off
- Set parameters
- Request status
- Execute actions

MQTT Topics:
- command/send/+ (subscribe)
- command/reply/<id> (publish for reply)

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


# Device state
device_state = {
    "switch": False,
    "brightness": 50,
    "mode": "auto"
}


def on_command(command):
    """
    Callback for commands from cloud

    Args:
        command: Dictionary containing method, params, and id
                 {
                     "method": "command_name",
                     "params": {...},
                     "id": 123
                 }
    """
    global device_state

    method = command.get("method", "")
    params = command.get("params", {})
    cmd_id = command.get("id", 0)

    print("\n" + "=" * 40)
    print("Received command:")
    print("  Method: {}".format(method))
    print("  Params: {}".format(params))
    print("  ID: {}".format(cmd_id))
    print("=" * 40)

    # Handle different command methods
    if method == "setSwitch":
        handle_set_switch(params, cmd_id)
    elif method == "toggleSwitch":
        handle_toggle_switch(cmd_id)
    elif method == "setBrightness":
        handle_set_brightness(params, cmd_id)
    elif method == "setMode":
        handle_set_mode(params, cmd_id)
    elif method == "getStatus":
        handle_get_status(cmd_id)
    elif method == "reset":
        handle_reset(cmd_id)
    else:
        # Unknown command
        print("Unknown command method:", method)
        client.reply_command(method, {
            "status": "error",
            "message": "Unknown command: {}".format(method)
        }, reply_id=cmd_id)


def handle_set_switch(params, cmd_id):
    """Handle setSwitch command"""
    global device_state

    switch = params.get("switch")

    if switch is None:
        client.reply_command("setSwitch", {
            "status": "error",
            "message": "Missing 'switch' parameter"
        }, reply_id=cmd_id)
        return

    # Update device state
    device_state["switch"] = bool(switch)
    print("Switch set to:", "ON" if device_state["switch"] else "OFF")

    # Here you would control actual hardware
    # e.g., relay.value(1 if device_state["switch"] else 0)

    # Reply to command
    client.reply_command("setSwitch", {
        "status": "success",
        "switch": device_state["switch"]
    }, reply_id=cmd_id)

    # Report new state
    client.report_attributes({"switch": device_state["switch"]})


def handle_toggle_switch(cmd_id):
    """Handle toggleSwitch command"""
    global device_state

    # Toggle switch state
    device_state["switch"] = not device_state["switch"]
    print("Switch toggled to:", "ON" if device_state["switch"] else "OFF")

    # Reply to command
    client.reply_command("toggleSwitch", {
        "status": "success",
        "switch": device_state["switch"]
    }, reply_id=cmd_id)

    # Report new state
    client.report_attributes({"switch": device_state["switch"]})


def handle_set_brightness(params, cmd_id):
    """Handle setBrightness command"""
    global device_state

    brightness = params.get("brightness")

    if brightness is None:
        client.reply_command("setBrightness", {
            "status": "error",
            "message": "Missing 'brightness' parameter"
        }, reply_id=cmd_id)
        return

    # Validate brightness (0-100)
    brightness = max(0, min(100, int(brightness)))
    device_state["brightness"] = brightness
    print("Brightness set to:", brightness)

    # Reply to command
    client.reply_command("setBrightness", {
        "status": "success",
        "brightness": device_state["brightness"]
    }, reply_id=cmd_id)

    # Report new state
    client.report_attributes({"brightness": device_state["brightness"]})


def handle_set_mode(params, cmd_id):
    """Handle setMode command"""
    global device_state

    mode = params.get("mode")

    if mode is None:
        client.reply_command("setMode", {
            "status": "error",
            "message": "Missing 'mode' parameter"
        }, reply_id=cmd_id)
        return

    # Validate mode
    valid_modes = ["auto", "manual", "sleep"]
    if mode not in valid_modes:
        client.reply_command("setMode", {
            "status": "error",
            "message": "Invalid mode. Valid modes: {}".format(valid_modes)
        }, reply_id=cmd_id)
        return

    device_state["mode"] = mode
    print("Mode set to:", mode)

    # Reply to command
    client.reply_command("setMode", {
        "status": "success",
        "mode": device_state["mode"]
    }, reply_id=cmd_id)

    # Report new state
    client.report_attributes({"mode": device_state["mode"]})


def handle_get_status(cmd_id):
    """Handle getStatus command"""
    print("Status requested")

    # Reply with current status
    client.reply_command("getStatus", {
        "status": "success",
        "device_state": device_state.copy(),
        "uptime": time.ticks_ms() // 1000
    }, reply_id=cmd_id)


def handle_reset(cmd_id):
    """Handle reset command"""
    global device_state

    print("Resetting device...")

    # Reset device state
    device_state = {
        "switch": False,
        "brightness": 50,
        "mode": "auto"
    }

    # Reply to command
    client.reply_command("reset", {
        "status": "success",
        "message": "Device reset to default state"
    }, reply_id=cmd_id)

    # Report new state
    client.report_attributes(device_state)


# Global client reference for callbacks
client = None


def main():
    """Main function demonstrating receiving commands"""
    global client

    print("=" * 50)
    print("ThingsCloud Receive Commands Example")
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

    # Set callback for commands
    client.on_command_send(on_command)

    try:
        client.connect()
        print("Connected to ThingsCloud\n")

        # Report initial state
        client.report_attributes(device_state)
        print("Reported initial device state")

        print("\nWaiting for commands from cloud...")
        print("You can send commands from:")
        print("  - ThingsCloud Console > Device Details > Debug")
        print("  - ThingsCloud API")
        print("\nSupported commands:")
        print("  - setSwitch: {\"switch\": true/false}")
        print("  - toggleSwitch: {}")
        print("  - setBrightness: {\"brightness\": 0-100}")
        print("  - setMode: {\"mode\": \"auto\"/\"manual\"/\"sleep\"}")
        print("  - getStatus: {}")
        print("  - reset: {}")
        print("-" * 50)

        while True:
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
