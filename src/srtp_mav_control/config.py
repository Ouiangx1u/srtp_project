"""Runtime configuration models for MAVLink control scripts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConnectionConfig:
    """Connection settings for a MAVLink endpoint."""

    device: str = "udp:127.0.0.1:14550"
    baud: int = 115200
    # 255 identifies this external control client and avoids vehicle ID 1.
    source_system: int = 255
    heartbeat_timeout_s: float = 10.0
    message_timeout_s: float = 1.0


@dataclass(frozen=True)
class ControlConfig:
    """Common control limits used by demo controllers."""

    servo_min_pwm: int = 1000
    servo_max_pwm: int = 2000
    command_timeout_s: float = 3.0
