% ============================================================================
% 普通正文小节统一模板（纯正文片段，严禁包含 \documentclass 或 \begin{document}）
% 路径约定：bookX-.../chapters/chapterXX/sectionYY/section.tex
% ============================================================================
\section{【小节标题】}
\label{sec:XX-YY}

【开篇用 1 段带教式自然叙述承接上一节，先从 Joule~0 的直觉问题或工程类比切入，再展开原理与实践。】

\subsection{【核心原理与接口约定】}

【正文以连贯自然段为主，避免满屏项目符号。需要给出正式定义或命题时，统一采用双花括号写法：】

\begin{definition}{【定义标题】}{XX-YY-defname}
【在此填写严格定义与核心公式。】
\end{definition}

% 仅当本节涉及待真机核验的 Joule 0 具体参数时使用（不要放在章首页；严禁在教材正文提及内部开发文档或目录编号）
\begin{boundarybox}[真机接口与运行边界说明：【核验主题】]
【说明本节采用的教学基准环境与接口假设，并提醒读者接入 Joule~0 真机前须对照设备实机接口手册与现场探测结果核验具体参数。】
\end{boundarybox}

\subsection{【动手先行：CLI 体验与源码实现】}

【先用一条最短命令看到真实现象，再紧跟精简输出并逐项解读。所有代码框统一使用 BookPanel：】

\begin{BookPanel}{终端 A\quad 【命令用途短标题】}{Bash}
\begin{lstlisting}[style=bookCommand]
ros2 topic echo /joint_states --once
\end{lstlisting}
\end{BookPanel}

\begin{BookPanel}{运行结果\quad 【输出要点短标题】}{JointState}
\begin{lstlisting}[style=bookOutput]
name:
- turret_joint
- boom_joint
position:
- 0.0
- -0.523599
\end{lstlisting}
\end{BookPanel}

【在输出框下方立刻用人话解释关键字段含义，并自然过渡到 Python/C++/YAML/Xacro 源码：】

\begin{BookPanel}{Python\quad 【源码功能短标题】}{example\_node.py}
\begin{lstlisting}[style=bookSource]
import rclpy
from rclpy.node import Node

class ExampleNode(Node):
    def __init__(self) -> None:
        super().__init__('example_node')
        self.get_logger().info('Example node ready.')
\end{lstlisting}
\end{BookPanel}

【紧跟源码分块拆解（导入 -> 初始化 -> 核心回调 -> 入口），对后文才细讲的参数做一句前向安抚，并在末尾自然引出下一节。】

\begin{note}
【简短工程笔记或避坑提醒，例如 YAML 冒号后必须留空格、重新开终端别忘 \code{source}。】
\end{note}
