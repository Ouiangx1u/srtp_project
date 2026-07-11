"""Thin wrapper around pymavlink connection setup.

Keep direct pymavlink usage behind this module so experiments and controllers
can share one connection lifecycle.
"""

from pymavlink import mavutil

from .config import ConnectionConfig


class MavlinkClient:
    """Manage a MAVLink connection and basic heartbeat synchronization."""

    def __init__(self, config: ConnectionConfig) -> None:
        self.config = config
        self.master = None

    def connect(self):
        """Open the MAVLink connection and wait for the first heartbeat."""
        self.master = mavutil.mavlink_connection(
            self.config.device,
            baud=self.config.baud,
            source_system=self.config.source_system,
        )
        self.master.wait_heartbeat()
        return self.master
