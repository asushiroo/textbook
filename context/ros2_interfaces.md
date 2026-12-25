# Joule 0 ROS 2 接口契约（对齐总纲附录 C）

> 说明：本文件维护 Joule 0 真实设备与配套教学功能包的 ROS 2 接口清单。`[第5章约定]` 表示 2026-12-25 经用户确认、与第 5.1–5.3 节及 `joule0_description` 一致的命名口径；`[草稿假设]` 的条目来自早期第 5、6 章教学配套包，待实机接口手册核验后逐项转为 `[已核验]` 或修正。

## 1. 坐标系与关节命名约定

| 名称 | 语义 | 类型 | 单位 | 状态 |
|---|---|---|---|---|
| `world` | 全局/实验台参考坐标系；本章 TF 树的固定根（5.2 节发布 `world`$\to$`base_link`） | TF Frame | `m` / `rad` | `[第5章约定]` |
| `base_link` | 挖掘机履带底盘主体坐标系；5.3 节 URDF 的根 link | TF Frame | `m` / `rad` | `[第5章约定]` |
| `turret_link` / `turret` | 回转平台连杆 / 旋转关节（绕 $+Z$） | Link / Joint | `rad`, `rad/s` | `[第5章约定]` |
| `boom_link` / `boom` | 动臂连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[第5章约定]` |
| `arm_link` / `arm` | 斗杆连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[第5章约定]` |
| `bucket_link` / `bucket` | 铲斗连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[第5章约定]` |
| `ee_site` | 铲斗末端工具参考系；经 fixed 关节挂在 `bucket_link` 下 | TF Frame | `m` | `[第5章约定]` |
| `camera_link` / `camera_color_optical_frame` | 机载相机机身系 / 光学系（REP-103） | TF Frame | `m` | `[草稿假设]` |

> 关节状态消息中的关节名与 URDF 的 joint 名均为 `turret`、`boom`、`arm`、`bucket`（不带 `_joint` 后缀）；link 名为对应的 `*_link`，末端固定工具点为 `ee_site`。第 5 章采用 `base_link` 作为 URDF 根，不另设 `base_footprint`；本表停用旧草稿的 `sandpit_frame`、`*_joint`、`bucket_tip` 命名。

## 2. 话题（Topics）清单

| 话题名 | 消息类型 | 方向 / 说明 | 频率 / QoS | 状态 |
|---|---|---|---|---|
| `/joule0/raw_joint_states` | `sensor_msgs/msg/JointState` | 真机原始关节状态（经适配节点转为标准弧度与方向） | `[待确认]` | `[草稿假设]` |
| `/joint_states` | `sensor_msgs/msg/JointState` | 标准关节状态（供 `robot_state_publisher` 订阅）；3.2 节教学监测节点默认 5 Hz | 教学模拟 5 Hz；真机频率 `[待确认]` | `[第5章约定]` |
| `cmd/auto` / `cmd/teleop` / `cmd/override` | `sensor_msgs/msg/JointState` | 第 6 章仲裁器三路优先级速度输入 | `[草稿假设]` | `[草稿假设]` |
| `cmd/safe_joint_vel` | `sensor_msgs/msg/JointState` | 经安全门限幅与急停保护后的执行输出（重映射至真机） | `20 Hz` | `[草稿假设]` |
| `safety/heartbeat` | `[待确认]` | 操作台存活心跳信号 | `10 Hz` | `[草稿假设]` |
| `safety/estop` | `std_msgs/msg/Bool` | 软件急停信号（`RELIABLE + TRANSIENT_LOCAL`） | 事件触发 | `[草稿假设]` |
| 真机原生底盘/工作臂控制话题 | `[待确认]` | **必须从厂商手册或实机 `ros2 topic list -t` 获取** | `[待确认]` | `[待确认]` |

## 3. 服务（Services）、动作（Actions）与参数（Parameters）

| 类别 | 名称 | 接口类型 | 功能说明 | 状态 |
|---|---|---|---|---|
| Service | `safety/reset_estop` | `std_srvs/srv/Trigger` | 急停锁存后三条件显式复位 | `[草稿假设]` |
| Service / Action | 真机原生复位、模式切换、标定接口 | `[待确认]` | 待查实机 `ros2 service list -t` 与 `ros2 action list -t` | `[待确认]` |
