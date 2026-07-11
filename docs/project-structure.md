# 项目结构说明

```text
.
|-- configs/                  # 运行参数模板
|-- docs/                     # 设计文档、实验记录、接口说明
|-- examples/                 # 可直接运行的示例脚本
|-- scripts/                  # 开发、仿真、部署辅助脚本
|-- src/srtp_mav_control/     # 项目源码包，避免与第三方 pymavlink 重名
|   |-- controllers/          # 姿态控制、舵机通道覆写等控制逻辑
|   |-- config.py             # 配置对象
|   |-- mavlink_client.py     # MAVLink 连接封装
|   `-- cli.py                # 命令行入口
`-- tests/                    # 单元测试与集成测试
```

后续建议把真实飞控消息封装在 `controllers/` 中，把实验脚本保留在 `examples/`，避免示例逻辑直接堆到源码包里。
