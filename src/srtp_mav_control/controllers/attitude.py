"""Helpers for attitude-related MAVLink control commands."""

from __future__ import annotations


class AttitudeController:
    """Placeholder for attitude control logic built on a MAVLink master."""

    def __init__(self, master) -> None:
        self.master = master

    def set_target_attitude(self, roll: float, pitch: float, yaw: float) -> None:
        """Send a target-attitude command.

        TODO: Fill in the concrete MAVLink message after the flight stack and
        coordinate conventions are confirmed.
        """
        raise NotImplementedError("attitude control command is not implemented yet")
