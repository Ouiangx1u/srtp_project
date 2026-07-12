# Step 2：Python UDP 连接确认

本文档记录 Windows Python 客户端应该连接的 MAVLink UDP 地址，以及本次 Step 2 的实测结果。

## 结论

Python 客户端使用：

```text
udp:127.0.0.1:14550
```

这个地址已经与当前代码默认值和 `configs/default.yaml` 保持一致。

## 前置条件

启动 WSL2 中的 Plane SITL：

```bash
plane_sitl
```

或使用实际展开命令：

```bash
cd "$HOME/ardupilot/ArduPlane" && sim_vehicle.py --map --console --no-rebuild -I31
```

启动后，MAVProxy 原始输出通常只有：

```text
0: 10.196.0.1:14860
```

此时 Windows Python 客户端不能稳定收到 heartbeat。需要在 MAVProxy 控制台中追加本地输出：

```text
output add 127.0.0.1:14550
```

追加后，MAVProxy 输出列表应为：

```text
0: 10.196.0.1:14860
1: 127.0.0.1:14550
```

## 配置一致性检查

代码默认值：

```python
ConnectionConfig.device == "udp:127.0.0.1:14550"
```

配置文件默认值：

```yaml
connection:
  device: udp:127.0.0.1:14550
```

检查结果：一致。

## 实测命令

显式指定地址：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli --device udp:127.0.0.1:14550
```

实测输出：

```text
Connected to system 1, component 0
```

使用默认地址：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli
```

实测输出：

```text
Connected to system 1, component 0
```

## 负向测试

停止 SITL/MAVProxy 后运行：

```powershell
$env:PYTHONPATH = "src"
python -m srtp_mav_control.cli
```

当前结果：

```text
TIMEOUT after 6s: current code still waits indefinitely without SITL/UDP data
```

这说明当前代码在没有 SITL 或 UDP 数据时仍会卡在 `wait_heartbeat()`。该问题不在 Step 2 修改，已作为 Step 3 的首要任务：给连接和消息接收增加超时。

## Step 2 完成情况

| 检查项 | 状态 | 结果 |
| --- | --- | --- |
| 启动 WSL2 Plane SITL | 已完成 | SITL 通过 `-I31` 启动成功 |
| 确认 MAVProxy 原始输出 | 已完成 | `10.196.0.1:14860` |
| 添加 Python 本地 UDP 输出 | 已完成 | `output add 127.0.0.1:14550` |
| 显式地址连接 | 已完成 | `Connected to system 1, component 0` |
| 默认地址连接 | 已完成 | `Connected to system 1, component 0` |
| 配置默认值一致性 | 已完成 | 代码和 YAML 均为 `udp:127.0.0.1:14550` |
| 无 SITL/UDP 时退出行为 | 已完成 | 已在 Step 3 增加 heartbeat timeout |

## 下一步

进入 Step 3：给 Python 连接增加超时。

优先修改：

```text
src/srtp_mav_control/config.py
src/srtp_mav_control/mavlink_client.py
configs/default.yaml
```
