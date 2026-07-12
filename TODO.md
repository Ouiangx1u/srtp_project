# TODO：ArduPilot Plane SITL 与 pymavlink 联调

## 当前已完成

- [x] 在 WSL2 中搭建 ArduPilot Plane SITL。
- [x] 将 SITL 的 MAVLink 数据通过 UDP 转发到 Windows 侧。
- [x] 使用 Mission Planner 读取 SITL 信息，验证仿真端和 UDP 转发链路可用。

## 当前事实

仓库内 Python 代码目前主要是 AI 生成的初始骨架，尚未完成真实联调。接下来的重点不是直接做控制，而是先让 Windows Python 客户端稳定、只读地接入现有 SITL/UDP 链路。

第一阶段目标链路：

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

第一阶段只验证连接和遥测接收，不发送姿态控制、舵机控制、解锁或模式切换命令。

## P0：记录已跑通的 SITL/UDP 环境

- [ ] 记录 ArduPilot 源码所在 WSL2 路径。
- [ ] 记录 ArduPlane SITL 启动命令。
- [ ] 记录 MAVProxy/UDP 转发命令。
- [ ] 记录 Windows 侧可访问的 UDP 地址和端口。
- [ ] 记录 Mission Planner 使用的连接方式。
- [ ] 记录一次成功连接时的关键现象，例如 system ID、component ID、飞行模式、心跳状态。

建议记录到：

```text
docs/step-01-sitl-udp-setup.md
```

## P1：校准 Python 连接配置

- [ ] 确认 Python 客户端实际应连接的 UDP 地址，例如 `udp:127.0.0.1:14550` 或其他 WSL2 转发地址。
- [ ] 确认 `ConnectionConfig.device` 默认值与实际联调地址一致。
- [ ] 确认 `configs/default.yaml` 与代码默认值一致。
- [ ] 在 `ConnectionConfig` 中增加心跳等待超时。
- [ ] 在 `ConnectionConfig` 中增加普通消息接收超时。
- [ ] 明确 UDP 连接和串口连接分别需要哪些参数。

涉及文件：

```text
src/srtp_mav_control/config.py
configs/default.yaml
```

## P2：完善 MavlinkClient

- [ ] 为首次 `wait_heartbeat()` 增加超时。
- [ ] 心跳超时时抛出清晰异常，避免程序永久卡住。
- [ ] 增加按消息类型接收消息的方法，例如接收 `HEARTBEAT`、`ATTITUDE`、`SERVO_OUTPUT_RAW`。
- [ ] 正确处理消息接收超时。
- [ ] 增加连接关闭方法。
- [ ] 支持 `Ctrl+C` 中断后正常退出。
- [ ] 增加必要的连接日志和异常信息。

涉及文件：

```text
src/srtp_mav_control/mavlink_client.py
```

## P3：实现只读遥测接收

- [ ] 接收并显示 `HEARTBEAT`。
- [ ] 读取飞行模式。
- [ ] 读取解锁状态。
- [ ] 接收并显示 `ATTITUDE`。
- [ ] 读取 roll、pitch、yaw。
- [ ] 明确姿态角原始单位为弧度，并在显示时决定是否转换为角度。
- [ ] 接收并显示 `SERVO_OUTPUT_RAW`。
- [ ] 显示各舵机通道 PWM 输出。
- [ ] 验证长时间接收消息时不会永久阻塞。
- [ ] 确认整个过程不发送任何控制命令。

## P4：增加联调示例

- [ ] 保留 `examples/connect_heartbeat.py` 作为最小连接检查。
- [ ] 新增遥测监听示例。
- [ ] 在终端持续显示飞行模式、解锁状态和姿态角。
- [ ] 显示舵机输出通道。
- [ ] 支持指定 UDP 地址和波特率。
- [ ] 支持 `Ctrl+C` 正常结束。

建议新增：

```text
examples/monitor_telemetry.py
```

## P5：补充自动化测试

- [ ] 使用模拟 MAVLink master 测试客户端，不依赖真实 SITL。
- [ ] 测试成功接收心跳。
- [ ] 测试心跳超时。
- [ ] 测试指定类型消息接收。
- [ ] 测试消息接收超时。
- [ ] 测试关闭连接。
- [ ] 测试舵机 PWM 范围校验。
- [ ] 保证现有配置测试继续通过。
- [ ] 运行全部测试：

  ```powershell
  python -m pytest
  ```

## P6：补充使用文档

- [ ] 在 `README.md` 中说明当前真实进度。
- [ ] 记录 WSL2 环境要求。
- [ ] 记录 ArduPlane SITL 启动命令。
- [ ] 记录 UDP 转发命令。
- [ ] 记录 Mission Planner 验证方式。
- [ ] 记录 Windows Python 客户端安装和运行命令。
- [ ] 记录常见连接失败原因。
- [ ] 明确说明第一阶段不会发送控制命令。

## 第一阶段验收标准

- [ ] 未启动 SITL 或 UDP 转发异常时，Python 客户端能在指定时间内超时退出。
- [ ] 启动 SITL 和 UDP 转发后，Python 客户端能识别飞控 system ID 和 component ID。
- [ ] 能连续接收 `HEARTBEAT`。
- [ ] 能连续接收 `ATTITUDE`。
- [ ] 能接收 `SERVO_OUTPUT_RAW`。
- [ ] 按下 `Ctrl+C` 后程序能够正常退出。
- [ ] 单元测试全部通过。
- [ ] 全程没有向飞控发送姿态、舵机、解锁或模式切换命令。

## 后续阶段：舵机控制

第一阶段全部验收后再开始：

- [ ] 确定使用 `MAV_CMD_DO_SET_SERVO` 还是 `RC_CHANNELS_OVERRIDE`。
- [ ] 实现 `COMMAND_ACK` 等待和校验。
- [ ] 增加飞行模式检查。
- [ ] 增加解锁状态检查。
- [ ] 实现单通道 PWM 控制。
- [ ] 实现释放舵机覆写。
- [ ] 增加命令超时自动释放。
- [ ] 增加紧急停止或恢复安全输出的策略。
- [ ] 先在 SITL 中验证。
- [ ] 无桨条件下再考虑实机测试。

## 后续阶段：姿态控制

舵机控制稳定后再开始：

- [ ] 明确固定翼允许的外部控制模式。
- [ ] 明确 MAVLink 坐标系和角度方向。
- [ ] 实现欧拉角到四元数转换。
- [ ] 实现目标姿态消息。
- [ ] 增加姿态角限制。
- [ ] 增加命令发送频率限制。
- [ ] 增加失联保护和紧急停止。
- [ ] 在 SITL 中完成闭环验证。
