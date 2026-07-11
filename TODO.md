# TODO：ArduPilot 固定翼仿真通信

## 第一阶段目标

完成以下安全、只读的 MAVLink 通信链路：

```text
WSL2 ArduPlane SITL
        |
        v
MAVProxy UDP 转发
        |
        v
Windows Python 客户端
        |
        +-- HEARTBEAT
        +-- ATTITUDE
        `-- SERVO_OUTPUT_RAW
```

第一阶段只验证连接和遥测接收，不发送姿态控制或舵机控制命令。

## P0：搭建 ArduPlane SITL

- [ ] 在 WSL2 中获取 ArduPilot 源码
- [ ] 安装 ArduPilot 开发依赖
- [ ] 启动固定翼仿真：

  ```bash
  sim_vehicle.py -v ArduPlane --console --map
  ```

- [ ] 确认 ArduPlane SITL 正常启动
- [ ] 确认 MAVProxy 能接收到飞控心跳
- [ ] 将 MAVLink 数据转发到 Windows 可访问的 UDP `14550` 端口
- [ ] 记录最终使用的 WSL2 IP、UDP 地址和启动命令

## P1：完善连接配置

- [ ] 在 `ConnectionConfig` 中增加心跳等待超时
- [ ] 增加普通消息接收超时
- [ ] 确认默认连接地址为 `udp:127.0.0.1:14550`
- [ ] 让 `configs/default.yaml` 与代码默认值保持一致
- [ ] 明确串口连接和 UDP 连接分别需要哪些参数

涉及文件：

- `src/srtp_mav_control/config.py`
- `configs/default.yaml`

## P2：完善 MavlinkClient

- [ ] 为 `wait_heartbeat()` 增加超时
- [ ] 心跳超时时抛出清晰异常
- [ ] 增加按消息类型接收消息的方法
- [ ] 正确处理消息接收超时
- [ ] 增加连接关闭方法
- [ ] 支持程序被 `Ctrl+C` 中断后正常退出
- [ ] 增加必要的连接和异常日志

涉及文件：

- `src/srtp_mav_control/mavlink_client.py`

## P3：实现只读遥测接收

- [ ] 接收 `HEARTBEAT`
- [ ] 读取飞行模式
- [ ] 读取解锁状态
- [ ] 接收 `ATTITUDE`
- [ ] 读取 roll、pitch、yaw
- [ ] 明确姿态角原始单位为弧度
- [ ] 接收 `SERVO_OUTPUT_RAW`
- [ ] 显示各舵机通道 PWM 输出
- [ ] 验证消息长时间接收时不会永久阻塞

## P4：增加联调示例

- [ ] 保留 `examples/connect_heartbeat.py` 作为最小连接检查
- [ ] 新增遥测监听示例
- [ ] 在终端持续显示飞行模式和姿态角
- [ ] 显示舵机输出通道
- [ ] 支持指定 UDP 地址和波特率
- [ ] 支持 `Ctrl+C` 正常结束

建议新增：

```text
examples/monitor_telemetry.py
```

## P5：补充自动化测试

- [ ] 使用模拟 MAVLink master 测试客户端，不依赖真实 SITL
- [ ] 测试成功接收心跳
- [ ] 测试心跳超时
- [ ] 测试指定类型消息接收
- [ ] 测试消息接收超时
- [ ] 测试关闭连接
- [ ] 保证现有配置测试继续通过
- [ ] 运行全部测试：

  ```powershell
  python -m pytest
  ```

## P6：补充使用文档

- [ ] 在 `README.md` 中记录 WSL2 环境要求
- [ ] 记录 ArduPlane SITL 启动命令
- [ ] 记录 MAVProxy UDP 转发命令
- [ ] 记录 Windows 端安装和运行命令
- [ ] 记录常见连接失败原因
- [ ] 说明第一阶段不会发送控制命令

## 第一阶段验收标准

- [ ] 未启动 SITL 时，客户端能在指定时间内超时退出
- [ ] 启动 SITL 后，客户端能识别飞控 system ID 和 component ID
- [ ] 能连续接收 `HEARTBEAT`
- [ ] 能连续接收 `ATTITUDE`
- [ ] 能接收 `SERVO_OUTPUT_RAW`
- [ ] 按下 `Ctrl+C` 后程序能够正常退出
- [ ] 单元测试全部通过
- [ ] 全程没有向飞控发送姿态或舵机控制命令

## 后续阶段：舵机控制

第一阶段全部验收后再开始：

- [ ] 确定使用 `MAV_CMD_DO_SET_SERVO` 或 `RC_CHANNELS_OVERRIDE`
- [ ] 实现 `COMMAND_ACK` 等待和校验
- [ ] 增加飞行模式检查
- [ ] 增加解锁状态检查
- [ ] 实现单通道 PWM 控制
- [ ] 实现释放舵机覆写
- [ ] 增加命令超时自动释放
- [ ] 先在 SITL 中验证
- [ ] 无桨条件下进行实机测试

## 后续阶段：姿态控制

舵机控制稳定后再开始：

- [ ] 明确固定翼允许的外部控制模式
- [ ] 明确 MAVLink 坐标系和角度方向
- [ ] 实现欧拉角到四元数转换
- [ ] 实现目标姿态消息
- [ ] 增加姿态角限制
- [ ] 增加命令发送频率限制
- [ ] 增加失联保护和紧急停止
- [ ] 在 SITL 中完成闭环验证
