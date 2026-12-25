# 编写决策与架构共识记录（Decisions Log）

> 按时间倒序记录经用户拍板的架构、协作、风格与内容决策，确保不同时间段的 Agent 与协作者口径一致。

## 2026-12-25 — 第 5 章章末与习题精简

1. **去掉“拓展”标题**：第 5 章章末题目标题由默认的“第五章习题与 AI+X 拓展”改为“第五章习题”。本次仅覆盖第 5 章，未改 `chapterproblems` 的全局默认。
2. **习题数量**：章末习题由 23 题精简为 15 题，按 5.1—5.5 每节保留 3 题；参考答案提示同步保留 15 条。
3. **非例题的 example 框**：删除 5.4 的“关节名称不一致”“观察一根关节的联动”和 5.5 的“滑块能带动模型，真机接入后不动”三个 example 框；5.1 的“转台与动臂的旋转合成”作为计算例题保留。

## 2026-12-25 — 第 5 章剩余内容合入与命名口径统一

1. **软件环境基准**：按用户确认，第一册第 5.1—5.3 节以 `Ubuntu 26.04 LTS + ROS 2 Lyrical Luth` 编写；同步更新 `context/software_env.md`，旧草稿中的 Ubuntu 24.04 + Jazzy 表述作废。机载计算单元为香橙派（Orange Pi），具体型号与算力参数仍需补测。
2. **第 5 章 TF/URDF 命名**：全局参考系为 `world`，底盘根为 `base_link`；link 名为 `turret_link`、`boom_link`、`arm_link`、`bucket_link`，末端固定工具参考系为 `ee_site`；URDF joint 名与 `JointState.name` 一致，采用不带后缀的 `turret`、`boom`、`arm`、`bucket`。早期草稿中的 `sandpit_frame`、`base_footprint`、`*_joint`、`bucket_tip` 在第 5 章停用。
3. **3.2 节教学状态节点**：`joule0_monitor` 的监测节点默认以 5 Hz 发布 `/joint_states`，其 `JointState.name` 顺序为 `turret`、`boom`、`arm`、`bucket`；5.4 节的 `robot_state_publisher` 直接使用同名关节。
4. **第 5 章内容合入**：将 5.1—5.3 节从协作分支合入 `chapter05`，与 5.4、5.5 合并为完整章节；章首统一为场景导入加四条学习目标，代码块统一为 `BookPanel`，定义使用双花括号，表格改为相对列宽，5.1—5.5 的 FAQ、章末习题和答案提示统一收束到 `chapter05/outro.tex`。

## 2026-12-25 — 代码框与全套模板样式统一（提案 v1.0 + 第五章基准）

1. **代码框统一样式接入**：采纳《ROS 2 系列教材 · 代码框样式提案 v1.0》，将 `common/latex/codebox.tex`（`BookPanel` + `bookCommand` / `bookOutput` / `bookSource`）纳入仓库并在 `common/latex/book-style.tex` 末尾统一加载；取消旧版英文 `Listing` 标题栏与分散配色。
2. **非代码框模板以第一册第 5 章为统一基准**：将章首导引（`scenariobox` + 4 条双栏 `introduction`，**明确拍板所有章节一律不加**“毕业要求支撑 / 课程思政融入 / 跨册职责边界”三行映射表）、正文字框（`boundarybox`/`safetybox`/`ideologybox`/`definition` 双花括号）、标准表环境（`troubleshoottable`/`safetychecktable`/`evalrubrictable`）及章末 `outro.tex` 三段式（`\chapterfaq` + `chapterproblems` + `answerhints`）全部固化进 `common/latex/book-style.tex`，并新增可直接复制的样板文件 `common/latex/templates/*.tpl` 与规范文档 `context/template_style_guide.md`。
3. **全局排版加固**：在 `book-style.tex` 引入 `[section]{placeins}` 与 `[H]` 固定清单表以防止表格跨标题漂移；修复 `example`/`solution`/`note`/`remark` 中文冒号与间距；优化 `\code{...}` 在窄列中的折行规则；全书图题、表题末尾统一不加句号。

## 2026-12-24 — 仓库重构与 `AGENTS.md` 规范定稿

1. **独立新仓库路径**：整理建立同级目录 `text_book_cumt/` 作为三册系列教材的正式 GitHub 协作工程。
2. **目录解耦与命名规范**：
   - 三册顶层目录采用纯 ASCII 短名：`book1-ros2-dev/`、`book2-autonomous-ops/`、`book3-rl-physical-ai/`，禁用中文与空格；
   - 章节目录严格两位补零：`chapters/chapterXX/chapter.tex` + `sectionYY/section.tex` + 可选 `outro.tex`；
   - 公共 ElegantBook 模板抽离至 `common/latex/`，编译产物统一隔离到 `<book>/build/`；
   - 第一册存量第 5、6 章已拆分迁移至 `chapter05/` 与 `chapter06/`（每章 6 节 + `outro.tex`）。
3. **弹性编译机制**：
   - `main.tex` 与 `chapter.tex` 采用 `etoolbox` 驱动的 `\AutoLoadChapters` / `\AutoLoadSections`，协作者按规范放入目录即可零修改编译；
   - 提供 `scripts/build.py` 支持单节、单章、整册及 `--cascade` 三级联编验证。
4. **`ref/` 与大文件 Git 策略**：
   - `ref/` 中所有 PDF/源码不入 Git（通过 `.gitignore` 忽略，仅追踪 `ref/README.md`）；
   - 在根目录 `README.md` 与 `ref/README.md` 明确列出必须放置到 `ref/` 的每个文件与确切路径。
5. **Git Pull 日志策略**：
   - 每日 pull 日志保存在本机私有路径 `.local/pull_log.md`（不入 Git），防止多人互相覆盖与误判。
6. **Commit 规范选型**：
   - 采用**方案 A：标准 Conventional Commits**（`feat` / `fix` / `docs` / `style` / `refactor` / `build` / `chore` + 精确 `scope`）。
7. **语言风格校准**：
   - 吸收桑欣《ROS 2 机器人开发：从入门到实践》的 5 大通俗教学技法，同时校准为高校本科正规出版教材尺度（去自媒体昵称/网络梗，严禁 AI 机械腔）。
