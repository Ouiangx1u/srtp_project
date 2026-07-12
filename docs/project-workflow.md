# 当前项目工作流

本文档记录当前 SRTP MAVLink 项目的固定工作流。后续每次继续开发、联调或整理文档时，都按这里的规则执行。

## 总原则

- 先完成只读通信链路，再实现任何控制命令。
- 所有真实 MAVLink 控制命令都必须等第一阶段验收完成后再设计。
- 每次任务结束后，都要同步更新文档。
- 每个 Step 都要有独立记录文档，文件名必须能直接看出步骤号。
- 真实 SITL 只用于联调验收，自动化测试应尽量不依赖真实 SITL。

## 文档更新规则

每次执行完任务后，必须更新：

```text
docs/next-steps.md
```

如果任务属于某个 Step，还必须同步生成或更新该 Step 对应文档：

```text
docs/step-<两位步骤号>-<简短英文说明>.md
```

当前 Step 文档映射：

| Step | 文档 | 状态 |
| --- | --- | --- |
| Step 1 | `docs/step-01-sitl-udp-setup.md` | 已完成 |
| Step 2 | `docs/step-02-python-udp-connection.md` | 已完成 |
| Step 3 | `docs/step-03-connection-timeout.md` | 已完成 |
| Step 4 | `docs/step-04-message-receive.md` | 已完成 |
| Step 5 | `docs/step-05-telemetry-monitor.md` | 待执行 |
| Step 6 | `docs/step-06-tests.md` | 待执行 |
| Step 7 | `docs/step-07-phase-one-acceptance.md` | 待执行 |

## 每次任务的标准流程

1. 先读当前相关文档：

   ```text
   docs/next-steps.md
   docs/step-XX-*.md
   ```

2. 检查当前代码和配置状态。
3. 如果涉及 SITL 联调，先确认 WSL 中没有遗留的 SITL/MAVProxy 进程。
4. 按最小范围修改代码、配置或文档。
5. 运行自动化测试：

   ```powershell
   python -m pytest
   ```

6. 如果涉及真实链路，启动 SITL 并做联调验证。
7. 停止本次启动的 SITL/MAVProxy。
8. 更新 `docs/next-steps.md`。
9. 更新当前 Step 文档。
10. 在最终回复中说明：

    - 做了什么
    - 验证结果
    - 更新了哪些文档
    - 是否有遗留问题

## SITL 联调流程

启动 WSL：

```powershell
wsl
```

启动 Plane SITL：

```bash
plane_sitl
```

等 MAVProxy 进入 `MANUAL>` 后，检查输出：

```text
output
```

如果没有 Python 本地输出，添加：

```text
output add 127.0.0.1:14550
```

Python 默认连接地址：

```text
udp:127.0.0.1:14550
```

最小连接验证：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli
```

期望输出：

```text
Connected to system 1, component 0
```

联调结束后，用 `Ctrl+C` 停止本次启动的 SITL/MAVProxy。

## 当前已完成能力

当前 Python 客户端已经具备：

- 默认连接地址：`udp:127.0.0.1:14550`
- heartbeat 等待超时：`heartbeat_timeout_s=10.0`
- 普通消息接收超时：`message_timeout_s=1.0`
- 连接失败时清晰报错
- 按类型接收 MAVLink 消息
- 接收超时时返回 `None`
- 未连接时抛出 `MavlinkConnectionError`

已经通过 SITL 实测接收：

```text
HEARTBEAT
ATTITUDE
SERVO_OUTPUT_RAW
```

## 当前下一步

进入 Step 5：

```text
docs/step-05-telemetry-monitor.md
examples/monitor_telemetry.py
```

Step 5 的目标是新增一个只读遥测监听示例，持续显示：

- 飞行模式
- 解锁状态
- roll / pitch / yaw
- 舵机 PWM 输出

Step 5 仍然必须保持只读，不发送任何姿态、舵机、解锁或模式切换命令。
