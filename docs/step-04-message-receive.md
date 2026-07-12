# Step 4：按消息类型接收

本文档记录 `MavlinkClient` 按 MAVLink 消息类型接收消息的实现和验证结果。

## 目标

为后续遥测监听示例打基础：

- 可以按类型接收 `HEARTBEAT`。
- 可以按类型接收 `ATTITUDE`。
- 可以按类型接收 `SERVO_OUTPUT_RAW`。
- 收不到指定消息时不会永久阻塞。
- 保持只读，不发送任何 MAVLink 控制命令。

## 修改文件

```text
src/srtp_mav_control/mavlink_client.py
tests/test_mavlink_client.py
```

## 新增接口

```python
receive_message(message_type: str, timeout_s: float | None = None)
```

行为：

1. 如果连接尚未建立，抛出 `MavlinkConnectionError`。
2. 如果没有显式传入 `timeout_s`，使用 `ConnectionConfig.message_timeout_s`。
3. 调用 `recv_match(type=message_type, blocking=True, timeout=timeout)`。
4. 收到消息时返回消息对象。
5. 超时时返回 `None`。

## 自动化测试

新增测试覆盖：

- 默认使用 `message_timeout_s`。
- 显式 `timeout_s` 会覆盖默认值。
- 接收超时时返回 `None`。
- 未连接时抛出清晰错误。

测试结果：

```text
8 passed
```

## SITL 实测

启动 SITL：

```bash
plane_sitl
```

在 MAVProxy 控制台追加 Python 输出：

```text
output add 127.0.0.1:14550
```

使用 `receive_message()` 实测接收：

```text
HEARTBEAT
ATTITUDE
SERVO_OUTPUT_RAW
```

实测结果：

```text
HEARTBEAT {'type': 1, 'autopilot': 3, 'base_mode': 81, 'custom_mode': 0, 'system_status': 3}
ATTITUDE roll=0.0010449746623635292 pitch=0.0007902301149442792 yaw=-0.12294922024011612
SERVO_OUTPUT_RAW servo1-8=1500, 1500, 1000, 1500, 0, 0, 0, 0
```

## Step 4 完成情况

| 检查项 | 状态 | 结果 |
| --- | --- | --- |
| 增加 `receive_message()` | 已完成 | 支持按类型接收单条消息 |
| 默认消息超时 | 已完成 | 使用 `ConnectionConfig.message_timeout_s` |
| 显式消息超时 | 已完成 | `timeout_s` 可覆盖默认值 |
| 接收超时 | 已完成 | 返回 `None` |
| 未连接保护 | 已完成 | 抛出 `MavlinkConnectionError` |
| 自动化测试 | 已完成 | `8 passed` |
| SITL 接收 `HEARTBEAT` | 已完成 | 已收到 |
| SITL 接收 `ATTITUDE` | 已完成 | 已收到 |
| SITL 接收 `SERVO_OUTPUT_RAW` | 已完成 | 已收到 |
| 只读约束 | 已完成 | 仅调用 `recv_match`，不发送控制命令 |

## 下一步

进入 Step 5：增加遥测监听示例。

建议新增：

```text
examples/monitor_telemetry.py
```
