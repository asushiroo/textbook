# 参考资料清单与摆放说明（`ref/`）

> **Git 策略说明**：为控制 GitHub 仓库体积（避免单文件超 50/100 MB 警告或拒绝推送），本目录除本 `README.md` 外的所有 PDF、压缩包与参考源码均已配置在根目录 `.gitignore` 中。新成员克隆仓库后，请按本清单将参考资料放入本地 `ref/` 对应路径。

---

## 一、第一册（ROS 2 机器人应用开发）参考资料清单

请将以下 7 项资料按**完全一致的路径名**放置于 `ref/` 下：

| 教材 / 资料 | 本地应放置路径（相对于 `ref/`） | 在线入口 / 获取参考 | 本套教材参考重点 |
|---|---|---|---|
| 桑欣《ROS 2 机器人开发：从入门到实践》<br>ISBN 9787111758068 | `01 ROS 2机器人开发：从入门到实践/ROS2机器人开发：从入门到实践 (桑欣) .pdf`<br>`01 ROS 2机器人开发：从入门到实践/ros2bookcode-master/` | [出版社目录](https://ebooks.cmpbook.com/detail?id=26820) · [电子书](https://www.dedao.cn/ebook/detail?id=lxaVvndNG6D4kgLJ2OKxqVMmE1zXPwV2kapwAdjyQeYR75vbaBnr9ol8pZERLg1m) · [配套源码](https://fishros.org.cn/forum/topic/2659/%E9%85%8D%E5%A5%97%E8%B5%84%E6%96%99%E4%B8%8E%E6%BA%90%E7%A0%81) | **核心写作风格参考**（对话感、生活类比、命令行先行+逐行解读、分块拆代码）；第 1–6 章入门实操节奏 |
| 刘相权、张万杰《机器人操作系统（ROS2）入门与实践》<br>ISBN 9787111758433 | `02-刘相权等-ROS2入门与实践-第3章样章.pdf` | [出版社图书页](https://www.cmpedu.com/books/book/5608279.htm) | 中文高校教材规范术语、建包与编程基础讲解对照（原书为 Humble + C++） |
| Edouard Renard《ROS 2 from Scratch》<br>ISBN 9781835881408 | `ROS-2-from-Scratch-main/` | [Packt 图书页](https://www.packtpub.com/en-NL/product/ros-2-from-scratch-9781835881415) | 第 7 章 Action 分步教学法；第 10–13 章机械臂 URDF/Xacro、TF 与仿真衔接 |
| Francisco Martín Rico《A Concise Introduction to Robot Programming with ROS 2》第 2 版<br>ISBN 9781003516798 | `04-A-Concise-Introduction-to-Robot-Programming-with-ROS-2-第2版.pdf`<br>`04-Rico-配套讲义/BR2_Chapter_1.pdf`～`BR2_Chapter_6.pdf`<br>`book_ros2-jazzy-devel/` | [Routledge 图书页](https://www.routledge.com/A-Concise-Introduction-to-Robot-Programming-with-ROS-2/Rico/p/book/9781003516798) · [官方 Jazzy 源码](https://github.com/fmrico/book_ros2/tree/jazzy-devel) | ROS 2 Jazzy 最新规范、执行器、TF2、状态机/行为树架构与工程化测试思路 |

### 查阅注意事项
1. **桑欣 PDF 为纯扫描图像版（406 页，无文本层）**：Agent 或脚本不可对其运行 `pdftotext`；需借助 `pdftoppm -png -r 120 -f <起页> -l <止页>` 导出页面图片后阅读。
2. **版权红线**：参考资料仅用于对照知识脉络、教学递进、排障细节与语言风格，**严禁直接摘抄原文、逐字翻译或盗用插图**。

### 第一册典型章节参考对照
- **第 1～3 章（环境、建包、节点）**：对照桑欣第 1～2 章与刘相权第 3 章，在关键终端命令后配短输出并逐项指出核对要点，帮初学者确认每一步已经做对。
- **第 4 章（话题/服务/动作/参数）**：对照桑欣第 3 章话题类比与 Renard 第 7 章 Action 分步拆解（先走通“接收目标 → 反馈 → 到位”，再用对照表总结取消、超时与断链）。
- **第 5～6 章（建模/TF/编排/安全）**：对照桑欣第 5～6 章与 Renard 第 10–13 章的 URDF/TF 衔接，以及 Rico 第 3 章状态机退出条件表达。

---

## 二、第二册与第三册参考资料目录约定（待补充）

后续启动第二、三册编写时，建议将参考书、官方讲义与论文分别放入：
- `ref/book2/`：工程机械运动学与控制、Nav2、MoveIt 2、`py_trees` / BehaviorTree、MuJoCo MJCF 数字孪生资料；
- `ref/book3/`：Sutton & Barto《Reinforcement Learning》、PPO/SAC/Offline RL/Residual RL、MuJoCo MJX、LeRobot、ACT / Diffusion Policy / Flow Matching、OpenVLA / $\pi_0$ 论文与源码；
- `ref/joule0/`：Joule 0 真机接口手册、硬件规格书与厂商资料（提炼后的关键参数需同步写入 `context/`）。

新增资料后，请同步更新本表，确保所有协作者本地 `ref/` 结构一致。
