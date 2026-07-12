# 下一步执行流程

当前状态：

- WSL2 中已经搭建 ArduPilot Plane SITL。
- SITL 已经通过 UDP 转发到 Windows 侧。
- Mission Planner 已经可以读取 SITL 信息。
- Python 仓库目前主要是 AI 生成的初始骨架，尚未完成真实联调。

因此下一步不是做舵机控制或姿态控制，而是先让 Windows Python 客户端稳定、只读地接入已经跑通的 SITL/UDP 链路。

## 总目标

完成第一阶段只读链路：

```text
WSL2 ArduPlane SITL
        |
        v
UDP 转发
        |
        v
Windows Python 客户端
        |
        +-- HEARTBEAT
        +-- ATTITUDE
        `-- SERVO_OUTPUT_RAW
```

第一阶段全程不发送控制命令。

## 固定工作流

当前项目的固定执行规则记录在：

```text
docs/project-workflow.md
```

每次任务结束后，都要更新本文件；如果任务属于某个 Step，还要同步生成或更新对应的 `docs/step-XX-*.md`。

## Step 文档命名规则

每个步骤的独立记录文档统一使用：

```text
docs/step-<两位步骤号>-<简短英文说明>.md
```

已生成或计划生成的文档：

| Step | 文档 |
| --- | --- |
| Step 1 | `docs/step-01-sitl-udp-setup.md` |
| Step 2 | `docs/step-02-python-udp-connection.md` |
| Step 3 | `docs/step-03-connection-timeout.md` |
| Step 4 | `docs/step-04-message-receive.md` |
| Step 5 | `docs/step-05-telemetry-monitor.md` |
| Step 6 | `docs/step-06-tests.md` |
| Step 7 | `docs/step-07-phase-one-acceptance.md` |

## Step 1：记录当前已跑通的环境

状态：已完成。

目的：把已经成功的 SITL/UDP/Mission Planner 链路固定下来，避免后续调 Python 时不知道基准环境是什么。

需要记录：

- [x] ArduPilot 源码在 WSL2 中的路径。
- [x] 启动 ArduPlane SITL 的完整命令。
- [x] UDP 转发命令。
- [x] Windows 侧实际接收 MAVLink 的 IP 和端口。
- [x] Mission Planner 的连接方式。
- [x] Python 侧复核到的飞行模式、姿态、心跳状态和舵机输出。
- [x] Mission Planner GUI 在重启 SITL 后再次连接成功的复验记录。

建议新建：

```text
docs/step-01-sitl-udp-setup.md
```

完成标准：

- [x] 关闭所有程序后，按文档命令重新启动，Mission Planner 仍然可以连接 SITL。

当前结论：

- Step 1 的文档基准已经可用于后续 Python 联调。
- 2026-07-12 已完成重启复验：Mission Planner 窗口标题识别到 ArduPlane，且生成了新的 `.tlog` 日志。
- 下一步进入 Step 2：确认 Python 应该连接的 UDP 地址，并把连接方式固化进代码/配置。

## Step 2：确认 Python 应该连接哪个 UDP 地址

状态：已完成。

目的：确定 Python 客户端的 `--device` 参数。

操作过程：

1. [x] 启动 WSL2 中的 ArduPlane SITL。
2. [x] 启动 UDP 转发。
3. [x] 确认 Mission Planner 能正常读取 SITL 信息。
4. [x] 根据你的 UDP 转发方式，确认 Windows Python 应该连接的地址。
5. [x] 优先尝试：

   ```powershell
   python -m srtp_mav_control.cli --device udp:127.0.0.1:14550
   ```

6. [x] 如果失败，再尝试实际转发到 Windows 的 IP/端口。

实测结论：

- Python 客户端应使用 `udp:127.0.0.1:14550`。
- 每次启动 `plane_sitl` 后，需要在 MAVProxy 控制台确认存在输出 `127.0.0.1:14550`；如果没有，运行 `output add 127.0.0.1:14550`。
- 显式 `--device udp:127.0.0.1:14550` 和默认 CLI 均已连接成功，输出 `Connected to system 1, component 0`。
- 代码默认值和 `configs/default.yaml` 已确认一致。
- 无 SITL/UDP 数据时的永久等待问题已在 Step 3 修复。

记录文档：

```text
docs/step-02-python-udp-connection.md
```

完成标准：

- [x] Python 能打印类似 `Connected to system ..., component ...` 的信息。
- [x] 如果没启动 SITL 或 UDP 转发，Python 不应该永久卡住；已在 Step 3 中修复。

## Step 3：给 Python 连接增加超时

状态：已完成。

目的：避免 `wait_heartbeat()` 在没有 SITL 或 UDP 数据时永久阻塞。

需要修改：

```text
src/srtp_mav_control/config.py
src/srtp_mav_control/mavlink_client.py
configs/default.yaml
```

实现过程：

1. [x] 在 `ConnectionConfig` 中增加 `heartbeat_timeout_s`。
2. [x] 在 `ConnectionConfig` 中增加 `message_timeout_s`。
3. [x] 在 `configs/default.yaml` 中增加相同配置。
4. [x] 修改 `MavlinkClient.connect()`，调用 `wait_heartbeat(timeout=...)`。
5. [x] 如果超时，抛出清晰异常，例如说明没有收到 MAVLink heartbeat。
6. [x] 增加测试，覆盖心跳超时逻辑。

实测结论：

- 无 SITL/MAVProxy 时，CLI 会在约 10 秒后退出，并输出清晰错误。
- SITL 正常运行且 MAVProxy 已添加 `127.0.0.1:14550` 输出时，默认 CLI 仍能连接成功。
- 自动化测试结果为 `4 passed`。

记录文档：

```text
docs/step-03-connection-timeout.md
```

完成标准：

- [x] SITL 正常时可以连接成功。
- [x] SITL 未启动时，Python 会在指定秒数内失败退出，而不是一直卡住。

## Step 4：实现按消息类型接收

状态：已完成。

目的：为遥测监听打基础。

需要修改：

```text
src/srtp_mav_control/mavlink_client.py
```

建议增加方法：

```python
receive_message(message_type: str, timeout_s: float | None = None)
```

实现过程：

1. [x] 确保连接已经建立。
2. [x] 调用 `recv_match(type=message_type, blocking=True, timeout=timeout_s)`。
3. [x] 如果超时，返回 `None`。
4. [x] 先保持只读，不发送任何 MAVLink 命令。
5. [x] 增加测试覆盖成功接收和超时。

实测结论：

- 自动化测试结果为 `8 passed`。
- SITL 正常运行且 MAVProxy 已添加 `127.0.0.1:14550` 输出时，已通过 `receive_message()` 接收 `HEARTBEAT`、`ATTITUDE`、`SERVO_OUTPUT_RAW`。
- 未连接时会抛出 `MavlinkConnectionError`，接收超时时返回 `None`。

完成标准：

- [x] 能按类型接收 `HEARTBEAT`。
- [x] 能按类型接收 `ATTITUDE`。
- [x] 能按类型接收 `SERVO_OUTPUT_RAW`。
- [x] 接收不到消息时不会永久阻塞。

记录文档：

```text
docs/step-04-message-receive.md
```

## Step 5：增加遥测监听示例

目的：把 Python 从“只连一次心跳”推进到“持续读取遥测”。

建议新增：

```text
examples/monitor_telemetry.py
```

功能要求：

- 支持 `--device`。
- 支持 `--baud`。
- 持续读取 `HEARTBEAT`、`ATTITUDE`、`SERVO_OUTPUT_RAW`。
- 显示飞行模式。
- 显示解锁状态。
- 显示 roll、pitch、yaw。
- 显示舵机 PWM 输出。
- 支持 `Ctrl+C` 正常退出。
- 全程不发送任何控制命令。

完成标准：

- SITL 和 UDP 转发启动后，终端可以持续看到遥测信息。
- 按 `Ctrl+C` 后程序正常结束。

记录文档：

```text
docs/step-05-telemetry-monitor.md
```

## Step 6：补测试

目的：让后续修改不会破坏已验证行为。

优先测试：

- 默认连接配置。
- 心跳成功。
- 心跳超时。
- 指定类型消息接收成功。
- 指定类型消息接收超时。
- 关闭连接。
- 舵机 PWM 范围校验。

运行：

```powershell
python -m pytest
```

完成标准：

- 所有测试通过。
- 测试不依赖真实 SITL，真实 SITL 只用于联调验收。

记录文档：

```text
docs/step-06-tests.md
```

## Step 7：第一阶段验收

按下面顺序验收：

1. 不启动 SITL，运行 Python 客户端，确认能超时退出。
2. 启动 SITL 和 UDP 转发。
3. 用 Mission Planner 确认链路正常。
4. 运行 Python 最小心跳连接示例。
5. 运行 Python 遥测监听示例。
6. 确认能连续接收 `HEARTBEAT`。
7. 确认能连续接收 `ATTITUDE`。
8. 确认能接收 `SERVO_OUTPUT_RAW`。
9. 按 `Ctrl+C`，确认程序正常退出。
10. 运行 `python -m pytest`。
11. 确认整个过程中没有发送姿态、舵机、解锁或模式切换命令。

记录文档：

```text
docs/step-07-phase-one-acceptance.md
```

## 完成第一阶段后再做什么

第一阶段完成后，才进入控制命令设计：

- 舵机控制：先决定 `MAV_CMD_DO_SET_SERVO` 还是 `RC_CHANNELS_OVERRIDE`。
- 姿态控制：先明确固定翼外部控制模式、MAVLink 坐标系、角度方向和安全限制。

在这之前，不建议实现任何真实控制命令。
