# `context/` — 私有信息与编写规范知识库（SSOT）

本目录是三册教材关于 **Joule 0 真机私有事实、软件环境、ROS 2 接口契约、专有名词、用户实拍图与风格指南** 的**单一事实来源（Single Source of Truth）**。

## 维护铁律（所有 Agent 必遵）

1. **写前必读**：编写或修订任意小节前，先检索本目录相关文件，禁止凭经验或联网幻觉脑补未公开设备信息。
2. **明确区分状态**：每条关键参数必须标注状态标签：
   - `[已核验]`：用户已明确提供或已对照真机/官方手册实测确认（附确认日期 `YYYY-MM-DD`）。
   - `[草稿假设]`：暂未拿到实机手册时的过渡性占位假设；正文中须用 `\begin{boundarybox}` 提示，并同步登记在 `open_questions.md`。
   - `[待确认]`：尚无定论，涉及该项编写前须先向用户提问。
3. **答后即沉淀**：用户在对话中补充的任何一条私有信息（系统版本、话题名、尺寸、图片说明、术语习惯等），Agent 必须**当场结构化写回对应文件**并记录日期。

## 文件索引

| 文件 | 职责 |
|---|---|
| [hardware_specs.md](hardware_specs.md) | Joule 0 硬件本体、连杆尺寸、关节限位、执行器、传感器与硬件安全保护 |
| [software_env.md](software_env.md) | 真机与开发机操作系统、ROS 2 发行版、网络拓扑、DDS、MuJoCo/MJX/LeRobot 版本 |
| [ros2_interfaces.md](ros2_interfaces.md) | 附录 C 对齐：节点、Topic、Service、Action、Parameter、坐标系与控制频率 |
| [glossary.md](glossary.md) | 专有名词、中英文术语、大小写与空格写法统一表 |
| [assets_index.md](assets_index.md) | 用户提供的私有/实拍图片台账与待补图跟踪清单 |
| [decisions_log.md](decisions_log.md) | 架构、体例、协作与内容拍板记录（按时间倒序） |
| [open_questions.md](open_questions.md) | 待向用户或硬件团队核验的问题清单 |
| [writing_style_guide.md](writing_style_guide.md) | 桑欣写作风格提炼细则与「AI 机械腔 vs 润色后」范例对照库 |
