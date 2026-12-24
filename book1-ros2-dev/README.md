# 第一册：《ROS 2 机器人应用开发：基于 Joule 0 的项目制实践》

对应中国矿业大学人工智能专业培养方案课程 `M2408519`《ROS 应用开发（项目制）》（第 5 学期，2 学分 / 32 课内学时 + 16 课外项目迭代）。

## 目录结构

```text
book1-ros2-dev/
├── main.tex                    # 弹性整册入口（自动探测 chapter01..chapter12）
├── .latexmkrc                  # latexmk 配置（自动使用 XeLaTeX 并输出至 build/）
├── figures/                    # 封面图（cover.tex / cover.pdf）
├── chapters/
│   ├── chapter05/              # 第 5 章：机器人建模、坐标变换与可视化（已拆分为 6 节 + outro）
│   └── chapter06/              # 第 6 章：系统编排、调试诊断与通信安全（已拆分为 6 节 + outro）
└── examples/ros2_ws/src/
    ├── joule0_description/     # 第 5 章配套 ROS 2 功能包
    └── joule0_bringup/         # 第 6 章配套 ROS 2 编排与安全功能包
```

## 编译审阅稿

请在仓库根目录使用统一脚本 `scripts/build.py`（所有产物输出至 `book1-ros2-dev/build/`）：

```bash
python3 scripts/build.py book1 ch05 sec01           # 单节审阅稿（5.1 节）
python3 scripts/build.py book1 ch05                 # 单章审阅稿（第 5 章）
python3 scripts/build.py book1                      # 整册书稿
python3 scripts/build.py book1 ch05 sec01 --cascade # 三级联编验证
```

## 配套 ROS 2 功能包测试（第 5、6 章）

```bash
source /opt/ros/jazzy/setup.bash
cd examples/ros2_ws
colcon build --packages-select joule0_description joule0_bringup --symlink-install
source install/local_setup.bash

# 第 6 章离线单元测试
python3 -m unittest discover -s src/joule0_bringup/test -v
```

> 注：配套功能包与真机环境基准需按仓库根目录 `context/software_env.md` 与 `context/ros2_interfaces.md` 最终核验记录同步。
