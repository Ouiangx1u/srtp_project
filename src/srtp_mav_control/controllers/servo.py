"""Helpers for overriding servo output channels through MAVLink."""

from __future__ import annotations

from srtp_mav_control.config import ControlConfig


class ServoController:
    """Validate and send servo override commands."""

    def __init__(self, master, config: ControlConfig | None = None) -> None:
        self.master = master
        self.config = config or ControlConfig()

    def override_channel(self, channel: int, pwm: int) -> None:
        """Override one servo channel with a PWM value."""
        if channel < 1:
            raise ValueError("channel must be greater than or equal to 1")
        if not self.config.servo_min_pwm <= pwm <= self.config.servo_max_pwm:
            raise ValueError(
                f"pwm must be between {self.config.servo_min_pwm} and "
                f"{self.config.servo_max_pwm}"
            )

        # TODO: Build RC_CHANNELS_OVERRIDE or DO_SET_SERVO according to test needs.
        raise NotImplementedError("servo override command is not implemented yet")
