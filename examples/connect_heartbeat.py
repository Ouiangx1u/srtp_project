"""Example: connect to a MAVLink endpoint and wait for heartbeat."""

from srtp_mav_control.config import ConnectionConfig
from srtp_mav_control.mavlink_client import MavlinkClient


if __name__ == "__main__":
    client = MavlinkClient(ConnectionConfig())
    master = client.connect()
    print(f"Heartbeat from system {master.target_system}, component {master.target_component}")
