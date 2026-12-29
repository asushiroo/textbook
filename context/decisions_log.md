# 编写决策与架构共识记录（Decisions Log）

> 按时间倒序记录经用户拍板的架构、协作、风格与内容决策，确保不同时间段的 Agent 与协作者口径一致。

## 2026-12-29 — 恢复第一册教学环境基准

第一册统一使用 Ubuntu 24.04 LTS、ROS 2 Jazzy Jalisco 和 Python 3.12。此项取代 2026-12-25 的第一册版本约定。已有实测数据及截图按其实际来源登记。

## 2026-12-27 — 第一册第 2.5 节的节末练习

按节设置“思考与练习”，直接接在本节正文后，便于学生读完一节就能自测。此次在第 2.5 节落实，保留四个编号小节，节末练习不另占小节编号。章末综合习题仍由各章单独组织。

## 2026-12-25 — 第一册 2.4 节迁移与章末习题起收

1. **只读探测口径**：2.4 节全节限定在只读范围（不发布话题、不调用服务与动作、不修改参数），以 `safetybox` 显式列出“只读，不试探控制接口”四条红线；首次低速单关节操作仍留到 2.5 节。
2. **图表处理**：图 2-4-1“设备计算图探测与接口契约编制流程”与图 2-4-2“含桥接节点的 ROS 2 计算图示意”按统一配色改用 TikZ 矢量重绘，不引入 Word 内嵌位图；图中 `/device/...` 等节点名与话题名，以及 20 Hz、Depth=10、四关节顺序等数值，在 `boundarybox` 中统一声明为教学示例。
3. **常见问题与习题分工**：2.4.6 常见问题由原稿三列改写为标准四列 `troubleshoottable`（补齐“首选诊断命令”列）并留在本节，与 2.3 节和第 6 章做法一致；2.4.7 的 5 道习题与“大模型辅助差异报告”拓展移入新建 `chapter02/outro.tex`（`chapterproblems` + `answerhints` + `note`），后续小节补齐时再按三段式并入 `\chapterfaq`。
4. **文字校正**：原稿“构成一棵动态变化的计算图”改为“一张”；“设备→上位机”方向表述在 LaTeX 中以数学箭头排版。
## 2026-12-25 — 删除第 5 章 K5901 坐标方案不确定备注

按审阅意见，删除 5.1 节中说明 `k5901_v1` / `k5901_v2` 两套 body 坐标方案、两套方案偏角及当前数字孪生工程默认配置的 `remark` 块。该口径尚未在真机或小车上核实，暂不写入教材正文，待核实后再补。

同时清理第 5 章内其余相关提法：删除 5.3 节笔记中的“平台文档中的 v1/v2”示例和 CAD 备注中的 profile 表述，删除 FAQ 第 4 条中的方案切换句，并把 5.1 习题中原“切换到 v1 坐标”的题替换为旋转矩阵条件题（习题仍为 15 题）；补齐 5.3 节未闭合的 note 环境。

## 2026-12-25（下午） — 教材内容去开发化、移除一刀切定量评价表与习题去“AI+X”标签

1. **严禁将内部开发资料写入教材正文**：`Joule0_ROS2_教材目录_V4.md`、`修订版 V4.0`、`附录 C`、`附录 E`、`仓库 context/` 等均属内部编写与开发参考资料，绝不可出现在面向读者的教材正文、前言或提示框中；涉及设备核验处统一改用读者视角的“Joule 0 实机接口手册”“实验室现场探测清单”，并将 `boundarybox` 默认标题调整为“真机接口与运行边界说明”。
2. **移除统一的“实验结果定量评价表”（`evalrubrictable`）**：不同主机、网络与硬件批次的性能与时延标准不同，教材不应给出“一概而论”的统一数值验收表；从 `common/latex/book-style.tex` 与 `practice_section.tex.tpl` 中移除 `evalrubrictable`，综合实践末节精简为“实验准备与环境核验 → 分阶段实验步骤 → 实验室安全检查清单”三小节。
3. **章末习题不刻意强加“AI+X”标签**：将 `chapterproblems` 默认标题由“第X章习题与 AI+X 拓展”改为简洁的“第X章习题”，习题分类与题面围绕本章工程主题自然命题，不再生硬贴“AI+X”标签。

## 2026-12-25 — 第一册 2.3 节迁移与网络参数口径

1. **版本基准**：第一册 2.3 节按 Ubuntu 26.04 LTS + ROS 2 Lyrical Luth 编写；默认 RMW/DDS、真实 IP、网卡名和实验室域号分配仍保留为待真机/实验室负责人核验项。
2. **教学示例边界**：`192.168.10.23`、域号 10/11/20/50+n/70–101、8080 网关和约 `2.5 s` 扫描耗时均作为课程示例或平台历史记录呈现，不写成所有设备的出厂默认值。
3. **安全口径**：明确 `ROS_DOMAIN_ID` 与发现范围只用于隔离误连，不提供身份认证或访问控制；真实安全边界由 DDS Security、网络 ACL、平台绑定以及独立急停/控制权链路共同承担。

## 2026-12-25 — 第 5 章习题精简与案例框清理

1. **章末标题**：合入 main 后采用全局模板默认的“第X章习题”，不再保留第 5 章的局部标题覆盖。
2. **习题数量**：章末习题由 23 题精简为 15 题（5.1—5.5 每节 3 题），参考答案提示同步保留 15 条。
3. **非例题的 example 框**：删除 5.4 的“关节名称不一致”“观察一根关节的联动”和 5.5 的“滑块能带动模型，真机接入后不动”三个 example 框；5.1 的“转台与动臂的旋转合成”作为计算例题保留。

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
