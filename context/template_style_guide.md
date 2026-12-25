# 统一 LaTeX 排版模板与协作样式规范（v1.0）

> 为确保三册套系教材多人分工编写时格式完全一致，全库共享模板遵循**“代码框用 `codebox.tex` 提案 v1.0，其余所有章首/表框/实践节/章末模板以第一册第 5 章为统一基准”**的双基准原则。所有共享定义已收口至 `common/latex/book-style.tex` 与 `common/latex/codebox.tex`，可直接复制的样板见 `common/latex/templates/`。

---

## 一、代码框统一样式（`common/latex/codebox.tex` · 提案 v1.0）

所有命令行、终端输出与程序源码统一使用 `BookPanel` 环境（已在 `book-style.tex` 末尾加载，**章节与主文件无需重复加载**）。左侧写简短用途，右侧写语言、消息类型或文件名；颜色由共享模板统一继承，作者**不得**逐段自定义边框或底色。

| 内容类型 | `lstlisting` 样式 | 标题栏示例（左 / 右） | 行号规则 |
|---|---|---|---|
| 可执行命令 | `style=bookCommand` | `终端 B\quad 订阅一次` / `Bash` | 无行号，不抄提示符 `$` |
| 输出摘录 | `style=bookOutput` | `运行结果\quad 关节名称与位置` / `JointState` | 无行号，保留原缩进 |
| 程序源码 | `style=bookSource` | `Python\quad 按关节名读取动臂角度` / `watch41.py` | 每段从 1 开始 |

**使用要点**：
1. 标题栏中的下划线须转义为 `\_`（如 `watch\_41.py`、`tf2\_echo`）；正文代码原样输入，不加转义。
2. 非 Python 源码只需覆盖语言参数，例如 `[style=bookSource,language=YAML]`、`[style=bookSource,language=Xacro]`、`[style=bookSource,language=C++]`。
3. 同一文件拆分多段讲解并需延续行号时，添加 `firstnumber=21`。
4. **每段代码框下方必须紧跟人话解读**（命令输出逐项点出关键字段，源码按逻辑块拆解）。

```latex
\begin{BookPanel}{Python\quad 按关节名读取动臂角度}{watch41.py}
\begin{lstlisting}[style=bookSource]
angle = positions[names.index('boom_joint')]
\end{lstlisting}
\end{BookPanel}
```

---

## 二、非代码框统一模板（以第一册第 5 章为基准）

### 1. 章首三件套（`chapters/chapterXX/chapter.tex`）
每章首页严格保持“**场景导入 → 双栏学习目标 → 三行映射表**”三件套，控制篇幅使章首页一页收束、不跨页挤爆：
1. `\chapter{<章标题>}` + `\label{ch:XX}`
2. `\begin{scenariobox}[矿山与工程场景导入：<副主题>]`
3. `\begin{introduction}[本章学习目标（<N> 课内学时）]`（推荐 4 条，左右双栏均衡）
4. `\begin{chaptermaptable}{tab:XX-00-objectives-map}`（统一三行：`毕业要求支撑` / `课程思政融入` / `跨册职责边界`）
5. 末尾调用 `\AutoLoadSections{XX}`

> **注意**：`boundarybox`（附录 C 接口边界提示）应放到正文中首次出现假设参数的对应小节，**不要塞在章首页**。

### 2. 盒式与数学环境使用约定
| 环境名 | 用途 | 标准写法示例 |
|---|---|---|
| `scenariobox` | 章首矿山/工程场景导入 | `\begin{scenariobox}[矿山与工程场景导入：为什么……？]` |
| `introduction` | 章首双栏学习目标（4 条） | `\begin{introduction}[本章学习目标（4 课内学时）]` |
| `boundarybox` | 附录 C 私有参数与真机核验边界 | `\begin{boundarybox}[附录 C 接口边界说明：...]` |
| `safetybox` | 安全红线与硬性操作禁令 | `\begin{safetybox}[红线警示：...]` |
| `ideologybox` | 课程思政与工程素养专栏（每章 1 处） | `\begin{ideologybox}[课程思政与工程素养：...]` |
| `definition` / `proposition` | 正式定义 / 命题（**统一双花括号**） | `\begin{definition}{标题}{XX-YY-name}` |
| `example` / `solution` | 手算或工程例题与解答 | `\begin{example}[标题]` + `\begin{solution}` |
| `note` / `remark` | 简短工程笔记与注意事项 | `\begin{note}` / `\begin{remark}`（模板已自动补中文冒号间距） |

### 3. 标准化表格环境（禁止手写各异的绝对列宽 `cm`）
- **章首映射表**：`\begin{chaptermaptable}{tab:XX-00-objectives-map} ... \end{chaptermaptable}`
- **故障排查矩阵**：`\begin{troubleshoottable}{表题}{tab:XX-YY-troubleshoot} ... \end{troubleshoottable}`
- **安全检查清单**（固定在当前小节标题下方，不漂移）：`\begin{safetychecktable}{表题}{tab:XX-YY-safety-checklist} ... \end{safetychecktable}`（四列：`序号 & 检查项 & 现场核验标准 & \chkbox`）
- **结果定量评价表**（固定在当前小节标题下方，不漂移）：`\begin{evalrubrictable}{表题}{tab:XX-YY-eval-rubric} ... \end{evalrubrictable}`（四列：`评价指标 & 测量方法 & 验收合格阈值 & \recordline`）
- **通用自定义表格**：列宽一律用相对宽度 `L{0.20\linewidth}` / `C{0.12\linewidth}` / `Y`（基于 `tabularx`），禁止混用固定厘米数导致窄列文字撞车。

### 4. 综合实践末节与章末 `outro.tex` 统一结构
- **综合实践末节**（如 `section06/section.tex`）：固定四小节——① 实验准备与环境核验 → ② 分阶段实验步骤 → ③ 实验室安全检查清单（`safetychecktable`）→ ④ 实验结果定量评价表（`evalrubrictable`）。
- **章末收束（`outro.tex`）**：固定三段式——① `\chapterfaq`（常见问题排障，编号问答式，**不再把排障表塞在末节里**）→ ② `\begin{chapterproblems} ... \end{chapterproblems}`（自动生成“第X章习题与 AI+X 拓展”）→ ③ `\begin{answerhints} ... \end{answerhints}`（参考思路与答案提示）。

---

## 三、排版细节铁律（避免常见视觉缺陷）

1. **图题与表题末尾一律不加句号**（对齐第五章与国标规范）。
2. **`\code{...}` 内部按原字符书写**：`\code` 基于 `\nolinkurl`，**严禁**把 `\$`、`\{`、`\_` 或数学命令 `\cdot` 写进 `\code{...}`（例如 Xacro 表达式直接写 `\code{${length/2}}`，物理单位直接写数学模式 `$\mathrm{N\cdot m}$`）；若需在 `\textbf{...}` 内写出带反斜杠的 LaTeX 命令名，请改用 `\texttt{\textbackslash input\{...\}}`。
3. **防冲突 `\label` 命名**：`ch:XX`、`sec:XX-YY`、`fig:XX-YY-name`、`tab:XX-YY-name`、`eq:XX-YY-name`、`def:XX-YY-name`、`pro:XX-YY-name`。
4. **TikZ 图形防遮挡**：所有图例放在图形外侧独立空白行；斜线标注用 `fill=white, inner sep=1.5pt` 或分侧放置；节点内长英文路径加宽 `text width` 并在编译后抽检 PDF 页面确认零重叠。

---

## 四、新章 / 新节快速起步样板

位于 `common/latex/templates/`，开新章新节时直接复制使用：
- `common/latex/templates/chapter.tex.tpl`
- `common/latex/templates/section.tex.tpl`
- `common/latex/templates/practice_section.tex.tpl`
- `common/latex/templates/outro.tex.tpl`
