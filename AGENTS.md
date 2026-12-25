# AGENTS.md — 具身智能三册系列教材编写规范

本文件是中国矿业大学《ROS 2、自主作业与物理 AI 系列教材（基于 Joule 0 桌面挖掘机，三册套系）》的 Agent 总控执行规范。所有参与编写、审阅、插图与工程维护的 Agent 在执行任何任务前**必须**完整遵循本规范。

---

## 1. 项目定位与三册职责边界

总纲基准为根目录 [Joule0_ROS2_教材目录_V4.md](Joule0_ROS2_教材目录_V4.md)（只读基准，未经用户明确指示不得擅改章节大纲）。

| 书册别名 | 目录名 | 教材名称 | 对应课程 |
|---|---|---|---|
| `book1` | `book1-ros2-dev/` | 《ROS 2 机器人应用开发：基于 Joule 0 的项目制实践》 | `M2408519` ROS 应用开发（项目制） |
| `book2` | `book2-autonomous-ops/` | 《智能机器人与无人系统：基于规则的 Joule 0 自主作业》 | `M2404303` 智能机器人与无人系统（产教融合） |
| `book3` | `book3-rl-physical-ai/` | 《强化学习与物理 AI：Joule 0 具身智能策略与科研实践》 | `E2408501` 强化学习 |

**跨册防重复红线（写前必核）**：
- **MuJoCo 仿真**：第一册**只用不建**（调用现成镜像做接口验证）；第二册做 MJCF 数字孪生与 SIL/HIL；第三册做 Gymnasium/MJX 并行采样与 Sim-to-Real。
- **安全机制**：第一册只讲 ROS 2 通信/节点级保护（Lifecycle、QoS、仲裁、急停锁存）；第二册讲控制层软硬限位、看门狗与人机接管；第三册讲 AI 策略护栏（Safety Filter / CBF）。
- **先修减法**：默认读者已修 C++、Python、操作系统、计算机网络、机器学习、深度学习与控制理论，禁止大篇幅重复基础语法或经典 PID 推导。

---

## 2. 仓库解耦结构与弹性编译约定

仓库采用**“目录即结构、新增即生效、产物全隔离”**的解耦设计，支持多人按节/按章并行编写，无需修改外层 `main.tex`：

```text
text_book_cumt/
├── AGENTS.md                       # 本规范
├── Joule0_ROS2_教材目录_V4.md       # 三册总纲
├── common/latex/                   # 三册共享模板：elegantbook.cls, book-style.tex, codebox.tex, review-wrapper.tex, templates/
├── scripts/build.py                # 三级弹性编译脚本（节 / 章 / 册）
├── context/                        # 三册共享私有知识库（单一事实来源 SSOT）
├── ref/                            # 参考资料（PDF/源码不入 Git，仅追踪 ref/README.md）
├── .local/                         # 本机私有状态（含 pull_log.md，已 .gitignore）
└── book{1,2,3}-*/
    ├── main.tex                    # 自动探测 chapter01..chapter12（禁止硬编码单章列表）
    ├── build/                      # 所有编译产物与中间文件隔离输出于此（已 .gitignore）
    ├── figures/                    # 封面等整册公共图
    ├── examples/                   # 本册配套代码工程（如 ros2_ws）
    └── chapters/
        └── chapterXX/              # 两位补零：chapter01 .. chapter12
            ├── chapter.tex         # 章标题、导入、学习目标，末尾调用 \AutoLoadSections{XX}
            ├── images/             # 本章图片，命名规范：chXX_sYY_<brief>.{png,jpg,pdf}
            ├── sectionYY/          # 两位补零：section01 .. section15
            │   └── section.tex     # 纯正文片段（禁止包含 \documentclass 或 \begin{document}）
            └── outro.tex           # 可选：章末 FAQ、习题与参考思路（自动紧跟末节加载）
```

**强制路径与命名规则**：
1. **目录与文件名禁用中文与空格**（避免跨平台 NFD 编码与 XeLaTeX 路径异常）；章节号一律两位补零（`chapter01`、`section01`）。
2. **源码目录零污染**：严禁在 `chapters/` 或 `sectionYY/` 中残留 `.aux`、`.log`、`.xdv`、`.pdf` 等编译中间文件；所有构建必须通过 `scripts/build.py` 输出至 `<book>/build/`。
3. **跨级一致的图片路径**：正文引用图片统一使用相对于**书册根目录**的路径，如 `\includegraphics[width=0.85\linewidth]{chapters/chapter05/images/ch05_s02_tf_tree.png}`，确保在单节、单章、整册三种编译粒度下均正确解析。
4. **防冲突 `\label` 命名**：统一前缀 `ch:XX`、`sec:XX-YY`、`fig:XX-YY-name`、`tab:XX-YY-name`、`lst:XX-YY-name`、`eq:XX-YY-name`。

---

## 3. 标准作业流程（SOP 0 → 6）

任何教材编写或修订任务，严格按以下顺序执行，不得跳步：

### Step 0：每日 Git Pull 检查与本地日志维护
1. 检查当前目录是否为已配置远端（`origin`）的 Git 仓库；若尚未初始化或未配置远端，跳过拉取并在本轮回复中简短提示一次即可。
2. 读取本机私有日志 `.local/pull_log.md`（该文件**严禁提交到 Git**），检查最新一条 `SUCCESS` 记录的日期是否为**今天（`YYYY-MM-DD`）**。
3. 若今天已成功 pull：直接进入 Step 1。
4. 若今天尚未 pull：
   - 先执行 `git status -s` 检查工作区是否有未提交修改；
   - **禁止擅自执行 `git pull`**，必须主动提醒用户：“今日（`YYYY-MM-DD`）尚未从 GitHub 拉取最新更新，是否现在执行 `git pull --ff-only`（或 `git pull --rebase`）？”（若工作区有未提交修改一并告知）；
   - 获得用户明确同意后再执行 pull；若出现冲突立刻中止并列出冲突文件与用户共同处理；
   - pull 完成后向 `.local/pull_log.md` 追加一行记录：`| YYYY-MM-DD | HH:MM | <branch> | <old_sha> -> <new_sha> | SUCCESS/CONFLICT |`。

### Step 1：读取总纲与私有知识库（SSOT）
动笔前**必须**先读取：
- [Joule0_ROS2_教材目录_V4.md](Joule0_ROS2_教材目录_V4.md) 中对应章节的大纲、学时、实践目标与附录 E 体例；
- `context/` 目录下的相关文件（`hardware_specs.md`、`software_env.md`、`ros2_interfaces.md`、`glossary.md`、`assets_index.md`、`decisions_log.md`）。

一切涉及 Joule 0 硬件、系统版本、ROS 2 发行版、话题/坐标系命名与安全限位的表述，以 `context/` 中已核验记录为唯一真相。

### Step 2：查阅参考资料（`ref/`）
1. 先查看 [ref/README.md](ref/README.md)，按当前书册与主题定位可参考的书籍、讲义与随书源码。
2. **版权与原创红线**：仅借鉴知识组织脉络、教学递进顺序、常见排障思路与工程验证方式；**严禁照搬原书段落、逐字翻译外文书或直接复用受版权保护的插图/代码**，所有案例与代码必须重构落地到 Joule 0 与矿山场景。
3. **扫描版 PDF 查阅方式**：`ref/01 ROS 2机器人开发：从入门到实践/ROS2机器人开发：从入门到实践 (桑欣) .pdf` 为纯扫描图像 PDF（无文本层），禁止对其执行 `pdftotext`；查阅时使用 `pdftoppm -png -r 120 -f <起> -l <止>` 渲染目标页到临时目录后通过识图阅读。

### Step 3：私有信息与缺失图片预检（批处理 Human-in-the-Loop）
在落笔前（或草拟结构时）做一次集中排查，**采用批处理方式一次向用户询问，避免写两段打断一次**：

#### 3.1 私有信息缺失处理与 `context/` 沉淀
- 凡涉及 `context/` 未记载的 Joule 0 私有事实（如实际 Ubuntu/ROS 2 版本、主控算力、关节限位、真实话题名、传感器型号、实测尺寸等），**严禁凭空猜测编造**。
- 将本节全部未知项打包向用户提问：
  - **用户给出明确答复后**：立刻按分类结构化写入对应 `context/*.md`，并注明确认日期（`YYYY-MM-DD`），同步从 `context/open_questions.md` 移除已解决项；
  - **用户表示暂不确定、先按假设推进**：在正文用 `\begin{boundarybox}` 醒目标注“具体参数请以设备实机接口手册与现场探测结果为准”（**严禁**在教材正文中出现 `教材目录 V4`、`附录 C`、`附录 E`、`仓库 context/` 等内部开发资料名称），同时将该项记入 `context/open_questions.md`。
- 即使在日常对话中用户顺带提及私有信息、专有名词约定或编写决策，Agent 也须主动沉淀回 `context/` 对应文件。

#### 3.2 图片缺失分层判定与强制中断
- **Agent 可直接自制（无需中断）**：系统架构图、ROS 2 计算图、TF 树、状态机/行为树、几何坐标系示意图、算法流程图与仿真曲线 → 使用 TikZ 或 Python 矢量图（PDF/PNG）直接生成。
- **必须中断向用户索要（严禁编造、网图拼凑或静默省略）**：Joule 0 真机实物照、硬件接口/急停开关/传感器实拍图、真机 RViz2 / MuJoCo 实测截图、沙盘作业实拍图、私有软件界面截图。
- **中断索图卡片格式**：一次性列出本节全部缺图清单，每项写明：
  1. 建议文件名与存放路径（如 `book1-ros2-dev/chapters/chapter01/images/ch01_s03_joule0_overview.jpg`）
  2. 拍摄/截图具体要求（视角、需看清的关键部件、画质要求）
  3. 正文对应位置与作用
- **等待用户回复后按 3 条分支收敛**：
  1. **用户提供/上传图片**：按规范命名归档至对应 `images/`，登记进 `context/assets_index.md`，正文用 `\includegraphics` 插入并在编译后核查版面。
  2. **用户回复“暂缺，后续补拍”**：插入 `\missingfigure{目标路径}{拍摄要求}{图题}` 占位框（不阻塞编译），并在 `context/assets_index.md` 的待补清单中登记。
  3. **用户回复“不加这张图”**：改写对应上下文，**彻底消除**“如图 X-X 所示”等悬空引用，确保逻辑连贯完整。

### Step 4：编写正文、统一模板与语言风格打磨
1. **统一体例与共享模板（强制对齐，防止分工格式漂移）**：
   - 每章结构对齐总纲附录 E，所有版式与环境定义严格遵循 [context/template_style_guide.md](context/template_style_guide.md)，新章/新节从 `common/latex/templates/` 样板起步：
   - **代码框统一使用 `BookPanel`**（`common/latex/codebox.tex`）：命令用 `style=bookCommand`、输出用 `style=bookOutput`、源码用 `style=bookSource`（非 Python 语言显式指定 `language=YAML/Xacro/C++`），禁止新写裸 `lstlisting` 或自定义配色；
   - **其余模板统一以第一册第 5 章为基准**：章首统一 `scenariobox` + 双栏 4 条 `introduction`（**所有章节均不加**毕业要求/课程思政/跨册职责三行映射表）；实践末节采用“实验准备与环境核验 → 分阶段实验步骤 → 实验室安全检查清单（`safetychecktable`）”三小节（**不加**一刀切的统一“实验结果定量评价表”）；排查矩阵使用 `troubleshoottable`；章末 `outro.tex` 统一使用 `\chapterfaq` + `chapterproblems`（标题为“第X章习题”，不刻意冠以或强加“AI+X”）+ `answerhints`；正式定义/命题统一双花括号 `\begin{definition}{标题}{XX-YY-id}`；图题与表题末尾一律不加句号；**教材正文严禁提及内部开发资料（如 `教材目录 V4`、`附录 C/E`、`context/` 仓库等）**。
2. **自然人类表达（参考桑欣写作技法 + 高校教材校准）**：
   完整范例与对照库见 [context/writing_style_guide.md](context/writing_style_guide.md)，原书范本见 `ref/01 ROS 2机器人开发：从入门到实践/ROS2机器人开发：从入门到实践 (桑欣) .pdf`（典型参考页：第 3 章 PDF p.76–81 概念类比与代码逐块拆解；第 5 章 p.165–166 小节收束与自然过渡；第 6 章 p.173–175 章节场景导入）。核心要求：
   - **对话式陪伴感**：适度使用“我们”“你”“先别急”“接下来我们一起……”建立工程师带教感，同时保持本科正规出版教材的严谨专业，不使用网红昵称或轻浮网络梗。
   - **先直观类比，后正式定义**：先用矿山/工程机械直观问题或生活类比建立心智模型，再引出严格定义、数学公式或 API。
   - **动手先行，逐行解读输出**：优先用最短命令或最小示例让读者看到真实结果，紧接着在代码块下方逐项解释输出含义，再自然过渡到编程封装。
   - **控认知负荷 + 分块拆代码**：任何代码清单之后必须配连贯的人话拆解（导入 → 初始化 → 核心逻辑 → 入口）；遇到后文才细讲的参数/概念，先给一句话直觉说明并安抚读者“第 X 章会深入展开”。
   - **自然因果过渡 + 真实避坑提醒**：小节和段落间靠问题推进自然衔接，并在容易出错的操作细节处顺手点破原因。
   - **严禁 AI 机械腔**：
     - 避免高频套话与公文排比（如“旨在”“赋能”“闭环落地”“严密同步”“综上所述”“值得注意的是”“不难发现”“综上所述不难看出”）；
     - 正文以连贯自然段为主，**禁止**把教材写成满屏无序列表（`itemize` 仅用于真正并列的条目或对照清单）；
     - 克制使用彩色提示框（`scenariobox`/`boundarybox`/`safetybox`/`ideologybox`），每节仅在确有必要时使用，避免版面碎裂。

### Step 5：三级弹性编译验证（节 → 章 → 册）
完成任何小节编写或修改后，**必须**使用 `scripts/build.py` 完成三级编译验证，确保所有审阅稿均可独立出图、合书无冲突：

```bash
# 一次完成：当前小节 -> 所属章 -> 整册 三级联编验证
python3 scripts/build.py book1 ch05 sec02 --cascade

# 单独编译某一粒度
python3 scripts/build.py book1 ch05 sec02   # 输出 book1-ros2-dev/build/ch05-s02.pdf
python3 scripts/build.py book1 ch05         # 输出 book1-ros2-dev/build/ch05.pdf
python3 scripts/build.py book1              # 输出 book1-ros2-dev/build/main.pdf
```

**验收标准**：
- 小节、单章、整册三次编译均以退出码 `0` 通过；
- 无 `Missing character` 字体缺失告警；
- 整册编译无意外的 `Undefined reference` 与严重 `Overfull \hbox`（≥15pt）。

### Step 6：工程规范 Git Commit
每完成一个逻辑完整的写作或维护单元，**必须**按以下规范执行提交：
1. **提交前门禁**：
   - 确认 Step 5 三级编译全部通过；
   - 使用 `git status` 与 `git diff --stat` 检查变更，**只暂存本次任务相关文件**（禁止无脑 `git add .` 混入无关改动，严禁提交 `build/`、`.local/` 或 `ref/` 中的大文件）；
   - **只执行 `git commit`，默认不自动 `git push`**（仅在用户明确要求推送时才 push）。
2. **Commit 信息规范（标准 Conventional Commits）**：
   格式：`<type>(<scope>): <简明中文摘要>`（首行 ≤ 50 字，必要时加空行写正文说明修改要点与编译验证结果）
   - `feat`：新增小节/章节正文、配套代码或新功能脚本
   - `fix`：修正技术错误、公式/代码勘误、错别字或引用修复
   - `docs`：更新 `context/` 私有知识库、`README.md`、`AGENTS.md` 或写作文档
   - `style`：调整 LaTeX 排版样式、纯语言风格润色（不改技术含义）
   - `refactor`：重构目录、拆分/调整章节结构（不增删核心语义）
   - `build`：修改编译脚本、`main.tex`、`.latexmkrc` 或依赖配置
   - `chore`：仓库杂项维护（`.gitignore`、工具脚本等）
   - **常用 `<scope>`**：`book1/ch05-s02`、`book1/ch05`、`book2/ch01`、`book3/ch02`、`context`、`latex`、`build`、`repo`

   **示例**：
   - `feat(book1/ch02-s03): 编写局域网拓扑与 DDS 发现机制小节`
   - `fix(book1/ch05-s01): 修正 R_y 旋转矩阵符号说明并补充手算核验`
   - `docs(context): 补充 Joule 0 真机系统版本与关节话题契约`
   - `style(book1/ch05-s02): 参照桑欣风格润色 tf2 小节叙述并去机械腔`

---

## 4. `context/` 私有知识库维护速查

| 文件 | 维护内容 | 必须更新时机 |
|---|---|---|
| `context/hardware_specs.md` | 机械尺寸、连杆、关节限位、执行器、传感器、急停机制 | 用户提供硬件参数或实测数据时 |
| `context/software_env.md` | Ubuntu / ROS 2 版本、Python/C++、DDS、网络、MuJoCo 版本 | 确认真机或仿真环境版本时 |
| `context/ros2_interfaces.md` | 节点、Topic/Service/Action/Param、单位、坐标系、频率 | 确认附录 C 接口清单或变更接口时 |
| `context/glossary.md` | 专有名词、中英文对照、大小写与空格规范 | 新出现专有名词或用户敲定译法时 |
| `context/assets_index.md` | 私有图片路径、内容描述、引用位置、待补图清单 | 用户上传图片、决定暂缺或不加图时 |
| `context/decisions_log.md` | 写作体例调整、跳过项、重要共识（附日期） | 用户做出任何架构或写作拍板时 |
| `context/open_questions.md` | 尚未解决的待确认问题（标注影响章节） | 发现未知私有项时登记，解决后关闭 |
| `context/writing_style_guide.md` | 桑欣写作技法细则与 AI 腔改写范例 | 提炼出新的风格正反样例时 |
| `context/template_style_guide.md` | 统一代码框（`BookPanel`）与第五章基准模板规范 | 新增或调整共享 LaTeX 环境与样板时 |
