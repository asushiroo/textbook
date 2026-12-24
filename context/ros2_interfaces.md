# Joule 0 ROS 2 接口契约（对齐总纲附录 C）

> 说明：本文件维护 Joule 0 真实设备与配套教学功能包的 ROS 2 接口清单。以下带 `[草稿假设]` 的条目提取自第 5、6 章教学配套包（`joule0_description`、`joule0_bringup`），待实机接口手册核验后逐项转为 `[已核验]` 或修正。

## 1. 坐标系与关节命名约定

| 名称 | 语义 | 类型 | 单位 | 状态 |
|---|---|---|---|---|
| `sandpit_frame` | 矿山沙盘全局参考坐标系 | TF Frame | `m` / `rad` | `[草稿假设]` |
| `base_footprint` | 底盘地面投影坐标系（REP-105） | TF Frame | `m` / `rad` | `[草稿假设]` |
| `base_link` | 挖掘机履带底盘主体坐标系 | TF Frame | `m` / `rad` | `[草稿假设]` |
| `turret_link` / `turret_joint` | 回转平台连杆 / 旋转关节（绕 $+Z$） | Link / Joint | `rad`, `rad/s` | `[草稿假设]` |
| `boom_link` / `boom_joint` | 动臂连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[草稿假设]` |
| `arm_link` / `arm_joint` | 斗杆连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[草稿假设]` |
| `bucket_link` / `bucket_joint` | 铲斗连杆 / 旋转关节（绕 $+Y$） | Link / Joint | `rad`, `rad/s` | `[草稿假设]` |
| `bucket_tip` | 铲斗齿尖末端参考系 | TF Frame | `m` | `[草稿假设]` |
| `camera_link` / `camera_color_optical_frame` | 机载相机机身系 / 光学系（REP-103） | TF Frame | `m` | `[草稿假设]` |

## 2. 话题（Topics）清单

| 话题名 | 消息类型 | 方向 / 说明 | 频率 / QoS | 状态 |
|---|---|---|---|---|
| `/joule0/raw_joint_states` | `sensor_msgs/msg/JointState` | 真机原始关节状态（经适配节点转为标准弧度与方向） | `[待确认]` | `[草稿假设]` |
| `/joint_states` | `sensor_msgs/msg/JointState` | 标准关节状态（供 `robot_state_publisher` 订阅） | `>= 20 Hz` | `[草稿假设]` |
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
