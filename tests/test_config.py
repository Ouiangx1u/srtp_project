from srtp_mav_control.config import ConnectionConfig, ControlConfig


def test_default_connection_config() -> None:
    config = ConnectionConfig()

    assert config.device == "udp:127.0.0.1:14550"
    assert config.baud == 115200


def test_default_control_config() -> None:
    config = ControlConfig()

    assert config.servo_min_pwm < config.servo_max_pwm
