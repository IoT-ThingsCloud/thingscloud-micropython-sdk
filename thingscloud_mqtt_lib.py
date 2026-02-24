"""
ThingsCloud MicroPython MQTT Library
=====================================

A lightweight MQTT library specifically designed for ThingsCloud IoT platform.
Based on umqttsimple, adapted for ThingsCloud MQTT protocol.

ThingsCloud MQTT Documentation:
https://www.thingscloud.xyz/docs/guide/connect-device/mqtt.html

Features:
- Direct connection mode: Use access_token + project_key
- Dynamic certificate mode: Use device_key + type_key to fetch access_token

Author: ThingsCloud Team
License: MIT
"""

try:
    import usocket as socket
except:
    import socket
import ustruct as struct
from ubinascii import hexlify
import ujson as json


class MQTTException(Exception):
    """MQTT Exception class"""
    pass


class ThingsCloudMQTTClient:
    """
    ThingsCloud MQTT Client

    This class wraps MQTTClient and provides ThingsCloud-specific functionality
    for easy integration with ThingsCloud IoT platform.

    Usage - Direct connection mode:
        client = ThingsCloudMQTTClient(
            access_token="your_access_token",
            project_key="your_project_key",
            server="YOUR_MQTT_HOST",
            port=1883
        )
        client.connect()
        client.report_attributes({"temperature": 25.5, "humidity": 60})

    Usage - Dynamic certificate mode (one device type, one secret):
        client = ThingsCloudMQTTClient(
            project_key="your_project_key",
            server="YOUR_MQTT_HOST",
            port=1883
        )
        # Will automatically fetch access_token using device_key and type_key
        client.connect_with_device_cert(
            device_key="your_device_key",
            type_key="your_type_key",
            api_endpoint="your_api_endpoint"
        )
    """

    # Subscribe topic prefixes
    SUBSCRIBE_PREFIX = {
        "ATTRIBUTES_RESPONSE": "attributes/response",
        "ATTRIBUTES_GET_RESPONSE": "attributes/get/response/",
        "ATTRIBUTES_PUSH": "attributes/push",
        "COMMAND_SEND": "command/send/",
        "COMMAND_REPLY_RESPONSE": "command/reply/response/",
        "EVENT_RESPONSE": "event/response/",
    }

    # Fixed keepalive interval (120 seconds)
    KEEPALIVE = 120

    def __init__(self, project_key, server, port=1883, access_token=None):
        """
        Initialize ThingsCloud MQTT Client

        Args:
            project_key: Project key (MQTT password)
            server: MQTT server hostname
            port: MQTT server port (default: 1883)
            access_token: Device access token (MQTT username), optional for dynamic cert mode
        """
        self.client_id = ""
        self.access_token = access_token
        self.project_key = project_key
        self.server = server
        self.port = port
        self.keepalive = self.KEEPALIVE

        # MQTT client state
        self.sock = None
        self.pid = 0
        self.connected = False

        # Callbacks
        self._on_connect = None
        self._on_disconnect = None
        self._on_attributes_push = None
        self._on_command_send = None
        self._on_attributes_response = None
        self._on_attributes_get_response = None
        self._on_fetch_cert = None

        # Last Will Testament
        self.lw_topic = None
        self.lw_msg = None
        self.lw_qos = 0
        self.lw_retain = False

    def _send_str(self, s):
        """Send a string with length prefix"""
        self.sock.write(struct.pack("!H", len(s)))
        self.sock.write(s)

    def _recv_len(self):
        """Receive variable length integer"""
        n = 0
        sh = 0
        while True:
            b = self.sock.read(1)[0]
            n |= (b & 0x7f) << sh
            if not b & 0x80:
                return n
            sh += 7

    def set_last_will(self, topic, msg, retain=False, qos=0):
        """
        Set Last Will Testament

        Args:
            topic: Last will topic
            msg: Last will message
            retain: Retain flag (default: False)
            qos: QoS level 0-2 (default: 0)
        """
        assert 0 <= qos <= 2
        assert topic
        self.lw_topic = topic
        self.lw_msg = msg
        self.lw_qos = qos
        self.lw_retain = retain

    def set_callback(self, callback):
        """
        Set raw MQTT message callback

        Args:
            callback: Function(topic, msg) called on message receive
        """
        self._raw_callback = callback

    def on_connect(self, callback):
        """
        Set connection callback

        Args:
            callback: Function() called on successful connection
        """
        self._on_connect = callback

    def on_disconnect(self, callback):
        """
        Set disconnection callback

        Args:
            callback: Function() called on disconnection
        """
        self._on_disconnect = callback

    def on_attributes_push(self, callback):
        """
        Set callback for receiving pushed attributes from cloud

        Args:
            callback: Function(attributes_dict) called when attributes pushed
        """
        self._on_attributes_push = callback

    def on_command_send(self, callback):
        """
        Set callback for receiving commands from cloud

        Args:
            callback: Function(command_dict) called when command received
                      command_dict contains: method, params, id
        """
        self._on_command_send = callback

    def on_attributes_response(self, callback):
        """
        Set callback for attributes report response

        Args:
            callback: Function(response_dict) called when response received
        """
        self._on_attributes_response = callback

    def on_attributes_get_response(self, callback):
        """
        Set callback for attributes get response

        Args:
            callback: Function(response_dict, request_id) called when response received
        """
        self._on_attributes_get_response = callback

    def on_fetch_cert(self, callback):
        """
        Set callback for device certificate fetch result

        Args:
            callback: Function(success, device_info) called when cert fetch completes
        """
        self._on_fetch_cert = callback

    def fetch_device_certificate(self, device_key, type_key, api_endpoint):
        """
        Fetch device certificate using one-device-type-one-secret mode

        Args:
            device_key: Device unique identifier
            type_key: Device type key
            api_endpoint: API endpoint URL

        Returns:
            Tuple of (success, access_token or error_message)
        """
        import urequests

        url = api_endpoint.rstrip('/') + '/device/v1/certificate'
        headers = {
            'Project-Key': self.project_key,
            'Content-Type': 'application/json'
        }
        data = {
            'device_key': device_key,
            'type_key': type_key
        }

        try:
            print("Fetching device certificate...")
            print("API Endpoint:", url)
            print("Device Key:", device_key)

            response = urequests.post(
                url,
                headers=headers,
                json=data,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                if result.get('result') == 1:
                    device_info = result.get('device', {})
                    access_token = device_info.get('access_token')

                    if access_token:
                        print("Device certificate fetched successfully")
                        if self._on_fetch_cert:
                            self._on_fetch_cert(True, device_info)
                        return True, access_token
                else:
                    error_msg = result.get('message', 'Unknown error')
                    print("Failed to fetch certificate:", error_msg)
                    if self._on_fetch_cert:
                        self._on_fetch_cert(False, {'error': error_msg})
                    return False, error_msg
            else:
                error_msg = "HTTP error: {}".format(response.status_code)
                print(error_msg)
                if self._on_fetch_cert:
                    self._on_fetch_cert(False, {'error': error_msg})
                return False, error_msg

        except Exception as e:
            error_msg = "Failed to fetch device certificate: {}".format(str(e))
            print(error_msg)
            if self._on_fetch_cert:
                self._on_fetch_cert(False, {'error': str(e)})
            return False, str(e)

        return False, "Unknown error"

    def connect_with_device_cert(self, device_key, type_key, api_endpoint, clean_session=True):
        """
        Connect using one-device-type-one-secret mode
        This will first fetch access_token from API, then connect to MQTT

        Args:
            device_key: Device unique identifier
            type_key: Device type key
            api_endpoint: API endpoint URL (e.g., "your_api_endpoint")
            clean_session: Clean session flag (default: True)

        Returns:
            Session present flag from broker

        Raises:
            Exception: If certificate fetch or connection fails
        """
        # Fetch device certificate
        success, result = self.fetch_device_certificate(device_key, type_key, api_endpoint)

        if not success:
            raise Exception("Failed to fetch device certificate: {}".format(result))

        # Update access_token
        self.access_token = result

        # Connect to MQTT
        return self.connect(clean_session)

    def connect(self, clean_session=True):
        """
        Connect to ThingsCloud MQTT broker

        Args:
            clean_session: Clean session flag (default: True)

        Returns:
            Session present flag from broker

        Raises:
            MQTTException: If connection fails
            Exception: If access_token is not set
        """
        if not self.access_token:
            raise Exception("access_token is required. Use connect_with_device_cert() or set access_token in constructor.")

        self.sock = socket.socket()
        addr = socket.getaddrinfo(self.server, self.port)[0][-1]
        self.sock.connect(addr)

        # Build CONNECT packet
        premsg = bytearray(b"\x10\0\0\0\0\0")
        msg = bytearray(b"\x04MQTT\x04\x02\0\0")

        sz = 10 + 2 + len(self.client_id)
        msg[6] = clean_session << 1

        # Username (access_token) and Password (project_key)
        sz += 2 + len(self.access_token) + 2 + len(self.project_key)
        msg[6] |= 0xC0

        if self.keepalive:
            assert self.keepalive < 65536
            msg[7] |= self.keepalive >> 8
            msg[8] |= self.keepalive & 0x00FF

        if self.lw_topic:
            sz += 2 + len(self.lw_topic) + 2 + len(self.lw_msg)
            msg[6] |= 0x4 | (self.lw_qos & 0x1) << 3 | (self.lw_qos & 0x2) << 3
            msg[6] |= self.lw_retain << 5

        i = 1
        while sz > 0x7f:
            premsg[i] = (sz & 0x7f) | 0x80
            sz >>= 7
            i += 1
        premsg[i] = sz

        self.sock.write(premsg, i + 2)
        self.sock.write(msg)
        self._send_str(self.client_id)

        if self.lw_topic:
            self._send_str(self.lw_topic)
            self._send_str(self.lw_msg)

        self._send_str(self.access_token)
        self._send_str(self.project_key)

        resp = self.sock.read(4)
        assert resp[0] == 0x20 and resp[1] == 0x02
        if resp[3] != 0:
            raise MQTTException(resp[3])

        self.connected = True

        # Subscribe to ThingsCloud topics
        self._subscribe_thingscloud_topics()

        if self._on_connect:
            self._on_connect()

        return resp[2] & 1

    def _subscribe_thingscloud_topics(self):
        """Subscribe to ThingsCloud default topics"""
        # Subscribe to attributes push
        self.subscribe(self.SUBSCRIBE_PREFIX["ATTRIBUTES_PUSH"])
        # Subscribe to attributes response
        self.subscribe(self.SUBSCRIBE_PREFIX["ATTRIBUTES_RESPONSE"])
        # Subscribe to attributes get response (with wildcard)
        self.subscribe(self.SUBSCRIBE_PREFIX["ATTRIBUTES_GET_RESPONSE"] + "+")
        # Subscribe to command send (with wildcard)
        self.subscribe(self.SUBSCRIBE_PREFIX["COMMAND_SEND"] + "+")

    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.sock:
            self.sock.write(b"\xe0\0")
            self.sock.close()
            self.sock = None
        self.connected = False

        if self._on_disconnect:
            self._on_disconnect()

    def ping(self):
        """Send MQTT PINGREQ"""
        self.sock.write(b"\xc0\0")

    def publish(self, topic, msg, retain=False, qos=0):
        """
        Publish message to topic

        Args:
            topic: Topic to publish to
            msg: Message payload (bytes or string)
            retain: Retain flag (default: False)
            qos: QoS level 0-2 (default: 0)
        """
        if isinstance(msg, dict):
            msg = json.dumps(msg)
        if isinstance(msg, str):
            msg = msg.encode('utf-8')

        pkt = bytearray(b"\x30\0\0\0")
        pkt[0] |= qos << 1 | retain
        sz = 2 + len(topic) + len(msg)
        if qos > 0:
            sz += 2
        assert sz < 2097152

        i = 1
        while sz > 0x7f:
            pkt[i] = (sz & 0x7f) | 0x80
            sz >>= 7
            i += 1
        pkt[i] = sz

        self.sock.write(pkt, i + 1)
        self._send_str(topic)
        if qos > 0:
            self.pid += 1
            pid = self.pid
            struct.pack_into("!H", pkt, 0, pid)
            self.sock.write(pkt, 2)
        self.sock.write(msg)

        if qos == 1:
            while True:
                op = self.wait_msg()
                if op == 0x40:
                    sz = self.sock.read(1)
                    assert sz == b"\x02"
                    rcv_pid = self.sock.read(2)
                    rcv_pid = rcv_pid[0] << 8 | rcv_pid[1]
                    if pid == rcv_pid:
                        return
        elif qos == 2:
            assert 0

    def subscribe(self, topic, qos=0):
        """
        Subscribe to topic

        Args:
            topic: Topic to subscribe to
            qos: QoS level 0-2 (default: 0)
        """
        pkt = bytearray(b"\x82\0\0\0")
        self.pid += 1
        struct.pack_into("!BH", pkt, 1, 2 + 2 + len(topic) + 1, self.pid)
        self.sock.write(pkt)
        self._send_str(topic)
        self.sock.write(qos.to_bytes(1, "little"))

        while True:
            op = self.wait_msg()
            if op == 0x90:
                resp = self.sock.read(4)
                assert resp[1] == pkt[2] and resp[2] == pkt[3]
                if resp[3] == 0x80:
                    raise MQTTException(resp[3])
                return

    def wait_msg(self):
        """
        Wait for incoming MQTT message and process it.
        Subscribed messages are delivered to appropriate callbacks.

        Returns:
            MQTT message type byte for internal messages
        """
        res = self.sock.read(1)
        self.sock.setblocking(True)

        if res is None:
            return None
        if res == b"":
            raise OSError(-1)
        if res == b"\xd0":  # PINGRESP
            sz = self.sock.read(1)[0]
            assert sz == 0
            return None

        op = res[0]
        if op & 0xf0 != 0x30:
            return op

        sz = self._recv_len()
        topic_len = self.sock.read(2)
        topic_len = (topic_len[0] << 8) | topic_len[1]
        topic = self.sock.read(topic_len)
        sz -= topic_len + 2

        if op & 6:
            pid = self.sock.read(2)
            pid = pid[0] << 8 | pid[1]
            sz -= 2

        msg = self.sock.read(sz)

        # Process ThingsCloud topics
        self._process_message(topic, msg)

        if op & 6 == 2:
            pkt = bytearray(b"\x40\x02\0\0")
            struct.pack_into("!H", pkt, 2, pid)
            self.sock.write(pkt)
        elif op & 6 == 4:
            assert 0

        return op

    def _process_message(self, topic, msg):
        """
        Process incoming MQTT message and dispatch to appropriate callback

        Args:
            topic: Topic bytes
            msg: Message bytes
        """
        topic_str = topic.decode('utf-8') if isinstance(topic, bytes) else topic

        try:
            msg_dict = json.loads(msg)
        except:
            msg_dict = None

        # Attributes push
        if topic_str == self.SUBSCRIBE_PREFIX["ATTRIBUTES_PUSH"]:
            if self._on_attributes_push and msg_dict:
                self._on_attributes_push(msg_dict)

        # Attributes response
        elif topic_str == self.SUBSCRIBE_PREFIX["ATTRIBUTES_RESPONSE"]:
            if self._on_attributes_response and msg_dict:
                self._on_attributes_response(msg_dict)

        # Attributes get response
        elif topic_str.startswith(self.SUBSCRIBE_PREFIX["ATTRIBUTES_GET_RESPONSE"]):
            request_id = topic_str[len(self.SUBSCRIBE_PREFIX["ATTRIBUTES_GET_RESPONSE"]):]
            if self._on_attributes_get_response and msg_dict:
                try:
                    request_id = int(request_id)
                except:
                    pass
                self._on_attributes_get_response(msg_dict, request_id)

        # Command send
        elif topic_str.startswith(self.SUBSCRIBE_PREFIX["COMMAND_SEND"]):
            if self._on_command_send and msg_dict:
                self._on_command_send(msg_dict)

        # Raw callback for other topics
        elif hasattr(self, '_raw_callback') and self._raw_callback:
            self._raw_callback(topic, msg)

    def check_msg(self):
        """
        Check for pending message from server (non-blocking).

        Returns:
            Message type or None if no message available
        """
        self.sock.setblocking(False)
        try:
            return self.wait_msg()
        except OSError as e:
            if e.args[0] == 11:  # EAGAIN - no data available
                return None
            raise

    # ========== ThingsCloud High-Level API ==========

    def report_attributes(self, attributes):
        """
        Report device attributes to ThingsCloud

        Args:
            attributes: Dictionary of attribute key-value pairs
                       Example: {"temperature": 25.5, "humidity": 60}

        Example:
            client.report_attributes({"temperature": 25.5, "humidity": 60})
        """
        self.publish("attributes", attributes)

    def get_attributes(self, keys=None, request_id=1):
        """
        Request current attribute values from cloud

        Args:
            keys: List of attribute keys to get, or None/[] for all attributes
            request_id: Request identifier (default: 1)

        Example:
            # Get all attributes
            client.get_attributes()

            # Get specific attributes
            client.get_attributes(["temperature", "humidity"])
        """
        if keys and len(keys) > 0:
            data = {"keys": keys}
        else:
            data = {}
        self.publish("attributes/get/{}".format(request_id), data)

    def report_event(self, method, params=None, event_id=1):
        """
        Report an event to ThingsCloud

        Args:
            method: Event name/method
            params: Event parameters dictionary (default: {})
            event_id: Event identifier (default: 1)

        Example:
            client.report_event("alert", {"level": "warning", "message": "High temperature"})
        """
        data = {
            "method": method,
            "params": params or {}
        }
        self.publish("event/report/{}".format(event_id), data)

    def reply_command(self, method, params=None, reply_id=1):
        """
        Reply to a command from ThingsCloud

        Args:
            method: Command method name (should match received command)
            params: Reply parameters dictionary (default: {})
            reply_id: Reply ID (should match command id)

        Example:
            # After receiving command with id=123
            client.reply_command("setSwitch", {"status": "success"}, reply_id=123)
        """
        data = {
            "method": method,
            "params": params or {}
        }
        self.publish("command/reply/{}".format(reply_id), data)

    def is_connected(self):
        """Check if client is connected to broker"""
        return self.connected


# Legacy MQTTClient class for backward compatibility
class MQTTClient(ThingsCloudMQTTClient):
    """
    Legacy MQTTClient class for backward compatibility.
    Use ThingsCloudMQTTClient for new projects.
    """
    pass


def create_client(project_key, server, port=1883, access_token=None, **kwargs):
    """
    Factory function to create ThingsCloud MQTT client

    Args:
        project_key: Project key
        server: MQTT server hostname
        port: MQTT server port (default: 1883)
        access_token: Device access token (optional for dynamic cert mode)
        **kwargs: Additional arguments passed to ThingsCloudMQTTClient

    Returns:
        ThingsCloudMQTTClient instance
    """
    return ThingsCloudMQTTClient(
        project_key=project_key,
        server=server,
        port=port,
        access_token=access_token,
        **kwargs
    )
