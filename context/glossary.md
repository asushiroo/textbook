# 专有名词与术语统一表（Glossary）

> 三册教材必须保持专有名词大小写、空格、中英文对照完全一致。发现新术语或用户指定新写法时，立即补充到本表。

## 1. 品牌、平台与项目专有名词

| 标准写法 | 禁用写法 / 常见误写 | 说明 | 状态 |
|---|---|---|---|
| `Joule 0`（LaTeX 中推荐 `Joule~0` 防断行） | `joule0`（正文非代码处）、`Joule0`、`JOULE-0` | 代码标识符/包名仍用小写 `joule0`（如 `joule0_description`） | `[已核验]` |
| `ROS 2`（LaTeX 中可用 `ROS~2`） | `ROS2`（正文非代码/书名引用处）、`ros2`（正文概念处） | 命令行与路径中用小写 `ros2`（置于 `\code{}` 内） | `[已核验]` |
| `MuJoCo` | `Mujoco`、`mujoco`（正文概念处） | 物理仿真平台专名 | `[已核验]` |
| `RViz2` | `rviz2`（正文专名处）、`RVIZ2` | 命令中用 `\code{rviz2}` | `[已核验]` |
| `URDF` / `Xacro` | `urdf` / `xacro`（正文概念处） | 命令行与标签名置于 `\code{}` 内 | `[已核验]` |
| `Physical AI` / `物理 AI` | `物理AI`（中英文缺空格） | 中英文之间保留半角空格（排版规范） | `[已核验]` |
| `Sim-to-Real` | `Sim2Real`（正文中优先用 `Sim-to-Real`） | 首次出现可附“虚实迁移” | `[已核验]` |

## 2. 挖掘机机械与矿山领域术语

| 中文标准术语 | 英文对照 | 代码常用词根 | 备注 |
|---|---|---|---|
| 履带底盘 | Tracked Base / Undercarriage | `base` | 第 5 章简化模型以 `base_link` 为 URDF 根，不另设 `base_footprint` |
| 回转平台 | Turret / Swing Platform | `turret` | 绕 $+Z$ 轴回转 |
| 动臂（大臂） | Boom | `boom` | 首次出现可括注“（俗称大臂）”，后文统一称“动臂” |
| 斗杆（小臂） | Arm / Stick | `arm` | 首次出现可括注“（俗称小臂）”，后文统一称“斗杆” |
| 铲斗 | Bucket | `bucket` | 末端齿尖称“铲斗齿尖”；第 5 章 URDF 的末端固定工具参考系名为 `ee_site` |
| 矿山沙盘 | Mining Sandpit | `sandpit` | 实验室桌面级作业验证场景 |
| 减人增安 | Reducing Personnel & Enhancing Safety | — | 矿山无人化课程思政与行业背景关键词 |

## 3. ROS 2 与强化学习高频术语

| 英文术语 | 中文统一译法 | 备注 |
|---|---|---|
| Node | 节点 | — |
| Topic | 话题 | 发布者（Publisher）、订阅者（Subscriber） |
| Service | 服务 | 服务端（Server）、客户端（Client） |
| Action | 动作 | 目标（Goal）、反馈（Feedback）、结果（Result） |
| Parameter | 参数 | — |
| Executor | 执行器 | 单线程/多线程执行器 |
| Callback Group | 回调组 | 互斥回调组 / 可重入回调组 |
| Lifecycle Node | 生命周期节点 | — |
| QoS (Quality of Service) | 服务质量策略 | 保留英文缩写 `QoS` |
| DDS (Data Distribution Service) | 数据分发服务 | ROS 2 底层发布/订阅通信中间件标准 |
| RMW (ROS Middleware Interface) | ROS 中间件接口 | 通过 `RMW_IMPLEMENTATION` 选择具体 DDS 实现 |
| `ROS_DOMAIN_ID` | ROS 2 域号 | DDS 创建参与者时读取，用于端口段和发现范围隔离 |
| SPDP (Simple Participant Discovery Protocol) | 简单参与者发现协议 | 负责发现网络中的 DDS 参与者 |
| SEDP (Simple Endpoint Discovery Protocol) | 简单端点发现协议 | 负责交换话题、类型与 QoS 等端点信息 |
| Fast DDS / CycloneDDS | 两种常见 DDS 实现 | 对应 RMW 分别为 `rmw_fastrtps_cpp`、`rmw_cyclonedds_cpp` |
| Computational Graph | 计算图 | 节点及其通过话题、服务、动作建立的运行时通信关系；冠词用“一张” |
| Bridge Node | 桥接节点 | 连接设备原生通信协议与 ROS 2 计算图的节点，可能改写名称、类型、单位或通信域 |
| Endpoint | 端点 | 节点上的具体发布者、订阅者、服务端或动作端实例 |
| Interface Contract | 接口契约 | 在设备接口清单上补充用途、方向、单位、安全条件与版本后的约定；清单本身不构成控制授权 |
| Behavior Tree (BT) | 行为树 | — |
| Residual RL | 残差强化学习 | 第二册规则基线叠加学习残差 |
| Safety Filter | 安全护栏 | 第三册策略级安全过滤 |
