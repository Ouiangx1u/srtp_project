# Step 3：连接超时实现记录

本文档记录 Python MAVLink 客户端连接超时的实现和验证结果。

## 目标

解决旧行为：

- 没有启动 SITL/MAVProxy 时，`python -m srtp_mav_control.cli` 会永久等待 heartbeat。
- 用户无法从终端快速判断是地址错误、UDP 输出缺失，还是 SITL 没启动。

Step 3 的目标是：

- 在连接配置中增加 heartbeat 等待超时。
- 在连接配置中增加普通消息接收超时，为 Step 4 做准备。
- `MavlinkClient.connect()` 使用 heartbeat 超时。
- heartbeat 超时时抛出清晰异常。
- CLI 输出清晰错误并退出，不再打印冗长 traceback。

## 修改文件

```text
src/srtp_mav_control/config.py
src/srtp_mav_control/mavlink_client.py
src/srtp_mav_control/cli.py
configs/default.yaml
tests/test_config.py
tests/test_mavlink_client.py
```

## 新增配置

代码默认值：

```python
heartbeat_timeout_s: float = 10.0
message_timeout_s: float = 1.0
```

配置文件默认值：

```yaml
connection:
  heartbeat_timeout_s: 10.0
  message_timeout_s: 1.0
```

说明：

- `heartbeat_timeout_s` 用于首次连接等待 heartbeat。
- `message_timeout_s` 预留给 Step 4 的按类型消息接收。

## 连接行为

`MavlinkClient.connect()` 当前逻辑：

1. 使用 `mavutil.mavlink_connection()` 创建连接。
2. 调用 `wait_heartbeat(timeout=config.heartbeat_timeout_s)`。
3. 如果返回 `None`，抛出 `MavlinkConnectionError`。
4. 如果收到 heartbeat，返回 `master`。

超时错误示例：

```text
Timed out waiting for MAVLink heartbeat from udp:127.0.0.1:14550 after 10.0 seconds
```

CLI 输出示例：

```text
Connection failed: Timed out waiting for MAVLink heartbeat from udp:127.0.0.1:14550 after 10.0 seconds
```

## 实测结果

### 无 SITL/MAVProxy

运行：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli
```

结果：

```text
Connection failed: Timed out waiting for MAVLink heartbeat from udp:127.0.0.1:14550 after 10.0 seconds
```

实测耗时约 `10.3` 秒，不再永久卡住。

### SITL 正常运行

启动 SITL：

```bash
plane_sitl
```

在 MAVProxy 中追加 Python 输出：

```text
output add 127.0.0.1:14550
```

运行：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli
```

结果：

```text
Connected to system 1, component 0
```

## 自动化测试

新增测试覆盖：

- 成功连接时，`wait_heartbeat()` 使用配置中的 timeout。
- heartbeat 超时时，抛出 `MavlinkConnectionError`。
- 配置默认值包含 `heartbeat_timeout_s` 和 `message_timeout_s`。

测试结果：

```text
4 passed
```

## Step 3 完成情况

| 检查项 | 状态 | 结果 |
| --- | --- | --- |
| 增加 heartbeat 等待超时配置 | 已完成 | `heartbeat_timeout_s=10.0` |
| 增加普通消息接收超时配置 | 已完成 | `message_timeout_s=1.0` |
| 更新 YAML 默认值 | 已完成 | `configs/default.yaml` 已同步 |
| `wait_heartbeat()` 使用超时 | 已完成 | `timeout=self.config.heartbeat_timeout_s` |
| heartbeat 超时抛出清晰异常 | 已完成 | `MavlinkConnectionError` |
| CLI 不再永久卡住 | 已完成 | 无 SITL 时约 10 秒退出 |
| SITL 正常时仍可连接 | 已完成 | `Connected to system 1, component 0` |
| 自动化测试 | 已完成 | `4 passed` |

## 下一步

进入 Step 4：实现按消息类型接收。

重点是为 `MavlinkClient` 增加类似接口：

```python
receive_message(message_type: str, timeout_s: float | None = None)
```

并使用 `message_timeout_s` 作为默认超时。
