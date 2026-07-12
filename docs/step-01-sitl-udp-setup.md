# SITL 与 UDP 转发环境记录

本文档用于记录当前已经跑通的 ArduPilot Plane SITL、UDP 转发和 Mission Planner 验证环境。后续调试 Python 客户端时，以这里记录的命令和地址为基准。

本记录参考了 WSL2 中的本机使用说明：

```text
/home/ubuntu/ardupilot/README-plane-sitl-local.md
```

## 当前已确认

- 已在 WSL2 中搭建 ArduPilot Plane SITL。
- 已将 SITL 的 MAVLink 数据通过 UDP 转发到 Windows 侧。
- Mission Planner 已可以读取 SITL 信息。

## Step 1 完成情况

状态：已完成。

| 检查项 | 状态 | 记录 |
| --- | --- | --- |
| ArduPilot 源码路径 | 已完成 | `/home/ubuntu/ardupilot` |
| Plane SITL 启动命令 | 已完成 | `plane_sitl`，实际展开见下文 |
| UDP/MAVProxy 转发命令 | 已完成 | 原始 `--out 10.196.0.1:14860`，Python 需追加 `output add 127.0.0.1:14550` |
| Windows 侧 Python 接收地址 | 已完成 | `udp:127.0.0.1:14550` |
| Mission Planner 连接方式 | 已记录 | `auto/udp` |
| Python 心跳连接 | 已验证 | `Connected to system 1, component 0` |
| Python 遥测接收 | 已验证 | 已收到 `ATTITUDE` 和 `SERVO_OUTPUT_RAW` |
| Mission Planner 重启后 GUI 复验 | 已完成 | 2026-07-12 复验成功，Mission Planner 窗口标题显示 ArduPlane，并生成新的 `.tlog` |

Step 1 已完成，可以作为后续 Python 联调基准。

## 环境信息

| 项目 | 内容 |
| --- | --- |
| Windows 版本 | Windows 10 Home China，WindowsVersion 2009，OsBuildNumber 26200 |
| WSL2 发行版 | Ubuntu，WSL version 2 |
| ArduPilot 源码路径 | `/home/ubuntu/ardupilot` |
| ArduPilot 机型 | Plane |
| SITL 实例号 | `-I31` |
| SITL TCP 端口 | `6070` |
| Windows 接收 UDP 地址 | `127.0.0.1` |
| Windows 接收 UDP 端口 | `14550` |
| Mission Planner 连接方式 | `auto/udp` |

## ArduPlane SITL 启动

进入 WSL：

```powershell
wsl
```

进入 ArduPilot 源码目录：

```bash
cd ~/ardupilot
```

本机已经在 `~/.bashrc` 中配置了快捷命令。日常启动 Plane SITL：

```bash
plane_sitl
```

该命令实际展开为：

```bash
cd "$HOME/ardupilot/ArduPlane" && sim_vehicle.py --map --console --no-rebuild -I31
```

如果需要擦除/重置参数，使用：

```bash
plane_sitl_wipe
```

该命令实际展开为：

```bash
cd "$HOME/ardupilot/ArduPlane" && sim_vehicle.py --map --console --no-rebuild -I31 -w
```

如果新开的 WSL 终端不认识 `plane_sitl`，先重新加载 shell 配置：

```bash
source ~/.bashrc
```

## 为什么使用 `-I31`

不要直接使用默认实例启动命令：

```bash
sim_vehicle.py --map --console
```

当前本机 Windows 保留了 TCP `5729-5828` 端口范围，而 ArduPilot SITL 默认实例会使用这些范围内的端口：

| SITL 实例 | TCP 端口 |
| --- | --- |
| `-I0` | `5760` |
| `-I1` | `5770` |
| `-I2` | `5780` |

默认端口可能导致：

```text
bind failed on port 5760 - Address already in use
```

使用 `-I31` 后，SITL TCP 端口移动到 `6070`，已经在本机测试可用。

## Shell 配置

`~/.bashrc` 中与本项目相关的配置如下：

```bash
export PATH="$HOME/ardupilot/Tools/autotest:$PATH"
export SITL_RITW_TERMINAL=bash
alias plane_sitl='cd "$HOME/ardupilot/ArduPlane" && sim_vehicle.py --map --console --no-rebuild -I31'
alias plane_sitl_wipe='cd "$HOME/ardupilot/ArduPlane" && sim_vehicle.py --map --console --no-rebuild -I31 -w'
```

`SITL_RITW_TERMINAL=bash` 用于避免通过 `xterm` 启动 ArduPlane 进程，因为该方式在当前 WSL 环境中不稳定。

## 重新编译

`plane_sitl` 使用了 `--no-rebuild`，适合日常快速启动。如果 ArduPilot 源码发生变化，需要先重新编译：

```bash
cd ~/ardupilot
./waf configure --board sitl
./waf plane
```

编译完成后再启动：

```bash
plane_sitl
```

也可以手动运行 `sim_vehicle.py` 时去掉 `--no-rebuild`。

## UDP 转发

当前已知 Windows 侧通过以下地址接收 MAVLink：

```text
127.0.0.1:14550
```

Mission Planner 当前连接方式记录为：

```text
auto/udp
```

本次检查到 `plane_sitl` 启动 MAVProxy 时的原始命令包含：

```bash
mavproxy.py --retries 5 --out 10.196.0.1:14860 --master tcp:127.0.0.1:6070 --sitl 127.0.0.1:5811 --map --console
```

MAVProxy 原始输出列表：

```text
0: 10.196.0.1:14860
```

此时直接运行 Python 连接测试，以下地址均未稳定收到 heartbeat：

```text
udp:127.0.0.1:14550
udpin:0.0.0.0:14860
udp:0.0.0.0:14860
```

因此需要在 MAVProxy 控制台中显式增加一个给 Windows Python 客户端使用的本地输出：

```text
output add 127.0.0.1:14550
```

增加后，MAVProxy 输出列表为：

```text
0: 10.196.0.1:14860
1: 127.0.0.1:14550
```

此时 Python 已验证可以通过以下地址收到 heartbeat：

```text
udp:127.0.0.1:14550
udpin:127.0.0.1:14550
udpin:0.0.0.0:14550
```

当前项目默认使用：

```text
udp:127.0.0.1:14550
```

关键端口记录：

- SITL TCP 端口：`6070`
- Windows 接收 IP：`127.0.0.1`
- Windows 接收端口：`14550`
- Python 客户端计划连接地址：`udp:127.0.0.1:14550`
- MAVProxy 原始输出：`10.196.0.1:14860`
- MAVProxy 增加 Python 输出后：`127.0.0.1:14550`

如果 Python 和 Mission Planner 不能同时监听同一个 UDP 输出端口，可以在 MAVProxy 控制台中给 Python 增加另一个单独输出，例如：

```text
output add 127.0.0.1:14551
```

然后 Python 连接：

```powershell
python -m srtp_mav_control.cli --device udp:127.0.0.1:14551
```

如果只验证 Python，不同时连接 Mission Planner，优先使用当前已验证端口：

```powershell
python -m srtp_mav_control.cli --device udp:127.0.0.1:14550
```

## Mission Planner 验证

Mission Planner 连接方式：

```text
auto/udp
```

连接成功后观察到的信息：

说明：下表包含 Mission Planner GUI 复验、MAVProxy 控制台和 Python 侧实测值，用于校准后续 Python 联调。

| 项目 | 观察值 |
| --- | --- |
| system ID | `1` |
| component ID | Python heartbeat 检查为 `0`；MAVProxy 控制台显示 vehicle `1:1` |
| 飞行模式 | `MANUAL` |
| 心跳状态 | Python 已收到 heartbeat |
| 解锁状态 | 未解锁，`armed=False` |
| 姿态数据显示 | Python 已收到 `ATTITUDE`，示例 roll/pitch/yaw 为 `0.0013339141150936484`、`0.001100001740269363`、`-0.11058921366930008` |
| 舵机/输出数据显示 | Python 已收到 `SERVO_OUTPUT_RAW`，示例通道 1-8 为 `1500, 1500, 1000, 1500, 0, 0, 0, 0` |
| Mission Planner GUI 状态 | 2026-07-12 重启复验时，窗口标题显示 `Mission Planner 1.3.83 build 1.3.9454.39344 ArduPlane V4.8.0-dev (e0fa4a47) on` |
| Mission Planner 日志 | 2026-07-12 重启复验时生成 `C:\Users\14896\Documents\Mission Planner\logs\2026-07-12 22-17-52.tlog` |

## Python 客户端验证计划

在 Windows 侧安装依赖：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

尝试连接：

```powershell
python -m srtp_mav_control.cli --device udp:127.0.0.1:14550
```

如果还没有给 MAVProxy 增加 Python 输出，先在 MAVProxy 控制台运行：

```text
output add 127.0.0.1:14550
```

期望输出：

```text
Connected to system <system_id>, component <component_id>
```

本次检查的实际输出：

```text
Connected to system 1, component 0
```

注意：当前 Python 代码尚未设置 heartbeat 超时。如果地址不对、SITL 未启动或没有 UDP 数据，程序可能会一直等待。后续需要先给 `wait_heartbeat()` 增加超时。

## 常见问题记录

| 问题 | 可能原因 | 处理方式 |
| --- | --- | --- |
| Mission Planner 能连接，Python 不能连接 | UDP 端口被单个客户端占用或转发地址不一致 | 检查 MAVProxy 是否转发到 Python 使用的端口 |
| `udp:127.0.0.1:14550` 超时 | MAVProxy 尚未添加 `127.0.0.1:14550` 输出 | 在 MAVProxy 控制台运行 `output add 127.0.0.1:14550` |
| Python 一直卡住 | 当前代码尚未设置 heartbeat 超时 | 后续需要给 `wait_heartbeat()` 增加超时 |
| 收不到 `ATTITUDE` | MAVLink 流未请求或转发不完整 | 检查 SITL/MAVProxy 数据流设置 |
| WSL2 IP 变化 | WSL2 重启后 IP 可能改变 | 重新查询 WSL2 IP 并更新转发命令 |
| SITL 报 `bind failed on port 5760` | 使用了默认 `-I0`，端口落入 Windows 保留范围 | 使用 `plane_sitl`，也就是 `-I31` |
| `plane_sitl` 命令不存在 | 新 shell 未加载 `.bashrc` 或配置缺失 | 运行 `source ~/.bashrc` 后重试 |

## 下一步

- 每次启动 `plane_sitl` 后，确认 MAVProxy 输出列表中包含 `127.0.0.1:14550`。
- 用 `udp:127.0.0.1:14550` 继续验证 Python 最小心跳连接。
- 如果要同时运行 Mission Planner 和 Python，给 Python 增加单独 UDP 输出端口。
- 验证成功后，再实现 Python 客户端超时和只读遥测监听。
