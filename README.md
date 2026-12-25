# ROS 2、自主作业与物理 AI 系列教材（中国矿业大学 · 具身智能方向）

本仓库为中国矿业大学人工智能专业具身智能方向三册套系教材（基于 **Joule 0 桌面级内嵌 ROS 2 挖掘机**与 **MuJoCo 物理仿真平台**，目录修订版 V4.0）的协同编写、审阅与构建工程。

完整教学大纲见 [Joule0_ROS2_教材目录_V4.md](Joule0_ROS2_教材目录_V4.md)，AI 辅助编写与团队工程规范见 [AGENTS.md](AGENTS.md)。

---

## 一、三册目录结构

```text
text_book_cumt/
├── AGENTS.md                       # Agent 与协作者统一编写规范
├── README.md                       # 项目总览与参考资料配置指南（本文件）
├── Joule0_ROS2_教材目录_V4.md       # 三册 24 章总纲（V4.0）
├── common/latex/                   # 三册共享 ElegantBook 4.7 模板、代码框（codebox.tex）与新章样板（templates/）
├── scripts/build.py                # 节 / 章 / 册三级弹性编译工具
├── context/                        # 三册共享私有知识库（硬件参数、术语、写作风格、统一模板规范）
├── ref/                            # 本地参考书目录（大文件不入 Git，需按下方清单自行放入）
├── book1-ros2-dev/                 # 第一册：《ROS 2 机器人应用开发：基于 Joule 0 的项目制实践》
├── book2-autonomous-ops/           # 第二册：《智能机器人与无人系统：基于规则的 Joule 0 自主作业》
└── book3-rl-physical-ai/           # 第三册：《强化学习与物理 AI：Joule 0 具身智能策略与科研实践》
```

每册内部采用**解耦与弹性编译结构**：

```text
book1-ros2-dev/
├── main.tex                        # 自动探测 chapter01..chapter12，新增章节无需改此文件
├── build/                          # 所有 PDF 与中间产物统一输出到此（已 .gitignore）
├── figures/                        # 封面等整册公共图
├── examples/                       # 配套代码示例工程
└── chapters/
    └── chapter05/                  # 两位补零（chapter01 .. chapter12）
        ├── chapter.tex             # 章头导引，末尾调用 \AutoLoadSections{05}
        ├── images/                 # 本章图片（命名：ch05_s02_xxx.png）
        ├── section01/section.tex   # 纯正文片段（section01 .. section15）
        ├── section02/section.tex
        └── outro.tex               # 可选：章末 FAQ、习题与参考思路
```

---

## 二、参考资料配置指南（必须放入 `ref/` 的文件）

为避免大体积扫描 PDF 撑爆 GitHub 仓库（单文件限制 100 MB），`ref/` 下除 `ref/README.md` 外的所有文件均已在 `.gitignore` 中忽略。**克隆本仓库后，请从团队共享网盘 / 购买渠道获取以下参考资料，并按如下确切路径放入 `ref/` 目录**：

### 1. 第一册（`book1-ros2-dev`）必备参考资料

| 序号 | 必须放入的路径（相对于 `ref/`） | 类型与参考说明 | 建议体积 |
|---|---|---|---|
| 1 | `01 ROS 2机器人开发：从入门到实践/ROS2机器人开发：从入门到实践 (桑欣) .pdf` | **核心语言风格范本**（桑欣，ISBN 9787111758068，机械工业出版社）。纯扫描版 PDF（406 页），用于对照通俗对话式写作风格、类比导入与命令行实操验证。 | ~80 MB |
| 2 | `01 ROS 2机器人开发：从入门到实践/ros2bookcode-master/` | 桑欣教材随书源码（`chapt1`～`chapt10`），对照 Python/C++ 功能包组织与教学小案例。 | ~25 MB |
| 3 | `02-刘相权等-ROS2入门与实践-第3章样章.pdf` | 刘相权、张万杰《机器人操作系统（ROS2）入门与实践》（ISBN 9787111758433）第 3 章样章（50 页），用于对照中文规范术语与图示排版。 | ~35 MB |
| 4 | `04-A-Concise-Introduction-to-Robot-Programming-with-ROS-2-第2版.pdf` | Francisco Martín Rico 第 2 版全书 PDF（256 页，ISBN 9781003516798），用于对照 ROS 2 Jazzy 最新架构规范、执行器与状态机教学设计。 | ~5.6 MB |
| 5 | `04-Rico-配套讲义/BR2_Chapter_1.pdf` ～ `BR2_Chapter_6.pdf` | Rico 教材官方 6 份配套课程讲义 PDF。 | ~30 MB |
| 6 | `book_ros2-jazzy-devel/` | Rico 教材 `jazzy-devel` 分支官方随书代码仓库（`br2_basics`、`br2_tf2_detector`、`br2_fsm_bumpgo_*`、`br2_navigation` 等）。 | ~0.7 MB |
| 7 | `ROS-2-from-Scratch-main/` | Edouard Renard《ROS 2 from Scratch》（ISBN 9781835881408）Packt 随书源码（`ch4`～`ch13`），重点参考 Action 分步教学与机械臂 URDF/Xacro/仿真衔接。 | ~0.9 MB |

> 完整目录、购买链接与各章改稿对照说明详见 [ref/README.md](ref/README.md)。

### 2. 第二册（`book2-autonomous-ops`）与第三册（`book3-rl-physical-ai`）扩展参考资料

随着第二、三册启动编写，建议在 `ref/` 下按以下约定继续补充（并在 `ref/README.md` 同步登记）：
- `ref/book2/`：机器人学（运动学/动力学）、BehaviorTree.CPP / `py_trees`、Nav2、MoveIt 2、MuJoCo MJCF 建模与工程机械自主挖掘相关参考书及论文。
- `ref/book3/`：强化学习经典教材（如 Sutton & Barto）、PPO/SAC/Offline RL/Residual RL、MuJoCo MJX、LeRobot、ACT / Diffusion Policy / Flow Matching、OpenVLA / $\pi_0$ 与 Sim-to-Real 代表论文及官方代码。
- `ref/joule0/`（如有）：Joule 0 厂商原始接口手册、硬件说明书与 CAD/URDF 原始资料（提炼后的权威结论需同步录入 `context/`）。

---

## 三、环境准备与三级弹性编译

### 1. 安装 TeX 编译环境
确保本机已安装支持 `xelatex`、`ctex`、Fandol/系统 CJK 字体及 `tcolorbox`、`tikz`、`listings`、`etoolbox` 的 TeX Live / MacTeX / TinyTeX。

- 如果 `xelatex` 不在默认 `PATH` 中，可通过环境变量指定：`export XELATEX=/path/to/xelatex`。

### 2. 一键弹性编译命令

在仓库根目录执行 `scripts/build.py`，所有中间文件和 PDF 统一输出到 `<book>/build/`：

```bash
# 查看当前自动扫描到的所有书册、章、节
python3 scripts/build.py --list

# 1) 编译单个小节审阅稿 -> book1-ros2-dev/build/ch05-s02.pdf
python3 scripts/build.py book1 ch05 sec02

# 2) 编译单章审阅稿 -> book1-ros2-dev/build/ch05.pdf
python3 scripts/build.py book1 ch05

# 3) 编译整册书稿 -> book1-ros2-dev/build/main.pdf
python3 scripts/build.py book1

# 4) 三级联编验证（小节 -> 所属章 -> 整册，提交前推荐）
python3 scripts/build.py book1 ch05 sec02 --cascade

# 清理编译产物
python3 scripts/build.py book1 --clean
```

多人协作添加新章/新节时，只需按 `chapters/chapterXX/chapter.tex` 与 `sectionYY/section.tex` 放好文件，**无需修改 `main.tex` 或其他人的文件**即可直接编译出整书。

---

## 四、统一模板与多人写作起步（防止分工格式漂移）

为保证三册教材不同协作者产出的版式完全一致，全库采用**双基准统一模板**（详规见 [context/template_style_guide.md](context/template_style_guide.md)）：
- **代码框样式**：统一使用 `common/latex/codebox.tex` 提供的 `BookPanel`（已在 `book-style.tex` 末尾自动加载，章节无需重复引入），命令用 `style=bookCommand`、输出用 `style=bookOutput`、源码用 `style=bookSource`（非 Python 语言加 `language=YAML/Xacro/C++`）。
- **其余模板（以第一册第 5 章为基准）**：章首统一 `scenariobox` + 4 条双栏 `introduction`（所有章节不加毕业要求/课程思政/跨册映射表）；实践末节统一 `safetychecktable`（不加一刀切的定量合格标准表）；排查矩阵用 `troubleshoottable`；章末 `outro.tex` 统一 `\chapterfaq` + `chapterproblems`（标题为“第X章习题”）+ `answerhints`；教材正文严禁提及内部开发文档（如“教材目录 V4”“附录 C/E”等）。
- **新章 / 新节快速起步**：直接复制 `common/latex/templates/` 下的 `chapter.tex.tpl`、`section.tex.tpl`、`practice_section.tex.tpl`、`outro.tex.tpl` 到目标章节目录并去掉 `.tpl` 后缀即可编译。

## 五、多人 Git 协作规范

1. **每日先拉取**：每日开始编写前从远端拉取最新更新；使用 Agent 编写时，Agent 会在本机 `.local/pull_log.md`（不入 Git）维护拉取日志并在当日未拉取时提醒确认。
2. **推荐按章开分支**：多人并行时建议从 `main` 切出特性分支（如 `feat/book1-ch03`），三级编译通过后通过 Pull Request 合并。
3. **Commit 信息规范**：严格遵循标准 Conventional Commits（`<type>(<scope>): <中文摘要>`），详见 [AGENTS.md](AGENTS.md#step-6工程规范-git-commit)。
4. **私有信息统一入 `context/`**：凡确认了 Joule 0 真实硬件参数、系统版本、接口契约或新收到的实拍图，须同步登记在 `context/` 对应文件中。
