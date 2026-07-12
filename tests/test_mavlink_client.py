import pytest

from srtp_mav_control.config import ConnectionConfig
from srtp_mav_control.mavlink_client import MavlinkClient, MavlinkConnectionError


class FakeMaster:
    def __init__(self, heartbeat):
        self.heartbeat = heartbeat
        self.wait_heartbeat_timeout = None
        self.messages = []
        self.recv_match_calls = []

    def wait_heartbeat(self, timeout=None):
        self.wait_heartbeat_timeout = timeout
        return self.heartbeat

    def recv_match(self, type=None, blocking=False, timeout=None):
        self.recv_match_calls.append(
            {"type": type, "blocking": blocking, "timeout": timeout}
        )
        if self.messages:
            return self.messages.pop(0)
        return None


def test_connect_waits_for_heartbeat_with_timeout(monkeypatch):
    fake_master = FakeMaster(heartbeat=object())
    calls = {}

    def fake_mavlink_connection(device, baud, source_system):
        calls["device"] = device
        calls["baud"] = baud
        calls["source_system"] = source_system
        return fake_master

    monkeypatch.setattr(
        "srtp_mav_control.mavlink_client.mavutil.mavlink_connection",
        fake_mavlink_connection,
    )

    config = ConnectionConfig(
        device="udp:127.0.0.1:14550",
        baud=57600,
        source_system=254,
        heartbeat_timeout_s=2.5,
    )
    master = MavlinkClient(config).connect()

    assert master is fake_master
    assert calls == {
        "device": "udp:127.0.0.1:14550",
        "baud": 57600,
        "source_system": 254,
    }
    assert fake_master.wait_heartbeat_timeout == 2.5


def test_connect_raises_clear_error_on_heartbeat_timeout(monkeypatch):
    fake_master = FakeMaster(heartbeat=None)

    def fake_mavlink_connection(device, baud, source_system):
        return fake_master

    monkeypatch.setattr(
        "srtp_mav_control.mavlink_client.mavutil.mavlink_connection",
        fake_mavlink_connection,
    )

    config = ConnectionConfig(device="udp:127.0.0.1:14550", heartbeat_timeout_s=0.1)

    with pytest.raises(MavlinkConnectionError, match="Timed out waiting"):
        MavlinkClient(config).connect()

    assert fake_master.wait_heartbeat_timeout == 0.1


def test_receive_message_uses_default_message_timeout():
    expected_message = object()
    fake_master = FakeMaster(heartbeat=object())
    fake_master.messages.append(expected_message)

    client = MavlinkClient(ConnectionConfig(message_timeout_s=1.25))
    client.master = fake_master

    message = client.receive_message("ATTITUDE")

    assert message is expected_message
    assert fake_master.recv_match_calls == [
        {"type": "ATTITUDE", "blocking": True, "timeout": 1.25}
    ]


def test_receive_message_uses_explicit_timeout():
    expected_message = object()
    fake_master = FakeMaster(heartbeat=object())
    fake_master.messages.append(expected_message)

    client = MavlinkClient(ConnectionConfig(message_timeout_s=1.25))
    client.master = fake_master

    message = client.receive_message("SERVO_OUTPUT_RAW", timeout_s=3.5)

    assert message is expected_message
    assert fake_master.recv_match_calls == [
        {"type": "SERVO_OUTPUT_RAW", "blocking": True, "timeout": 3.5}
    ]


def test_receive_message_returns_none_on_timeout():
    fake_master = FakeMaster(heartbeat=object())
    client = MavlinkClient(ConnectionConfig(message_timeout_s=0.5))
    client.master = fake_master

    assert client.receive_message("HEARTBEAT") is None
    assert fake_master.recv_match_calls == [
        {"type": "HEARTBEAT", "blocking": True, "timeout": 0.5}
    ]


def test_receive_message_requires_open_connection():
    client = MavlinkClient(ConnectionConfig())

    with pytest.raises(MavlinkConnectionError, match="connection is not open"):
        client.receive_message("HEARTBEAT")
