"""Thin wrapper around pymavlink connection setup.

Keep direct pymavlink usage behind this module so experiments and controllers
can share one connection lifecycle.
"""

from pymavlink import mavutil

from .config import ConnectionConfig


class MavlinkConnectionError(RuntimeError):
    """Raised when the MAVLink endpoint cannot be reached."""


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
        heartbeat = self.master.wait_heartbeat(timeout=self.config.heartbeat_timeout_s)
        if heartbeat is None:
            raise MavlinkConnectionError(
                "Timed out waiting for MAVLink heartbeat from "
                f"{self.config.device} after {self.config.heartbeat_timeout_s} seconds"
            )
        return self.master

    def receive_message(self, message_type: str, timeout_s: float | None = None):
        """Receive one MAVLink message by type, returning None on timeout."""
        if self.master is None:
            raise MavlinkConnectionError("MAVLink connection is not open")

        timeout = self.config.message_timeout_s if timeout_s is None else timeout_s
        return self.master.recv_match(
            type=message_type,
            blocking=True,
            timeout=timeout,
        )
