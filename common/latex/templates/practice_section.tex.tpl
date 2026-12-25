% ============================================================================
% 本章综合实践末节统一模板（以第一册第 5.6 节为基准）
% 路径约定：bookX-.../chapters/chapterXX/sectionYY/section.tex
% ============================================================================
\section{本章综合实践：【实践主题】}
\label{sec:XX-YY}

本节落实目录规定的本章实践目标：\textbf{【用一句话概括本章动手验收目标，并说明无真机时的离线替代方案。】}

\subsection{实验准备与环境核验}

\begin{BookPanel}{终端\quad 构建并加载配套功能包}{Bash}
\begin{lstlisting}[style=bookCommand]
cd ~/book1-ros2-dev/examples/ros2_ws
colcon build --symlink-install --packages-select joule0_example
source install/local_setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID=31
\end{lstlisting}
\end{BookPanel}

\subsection{分阶段实验步骤}

\begin{enumerate}
  \item \textbf{阶段 A：【基础连通与静态检查】}。执行下方命令确认节点与接口就绪：
  \begin{BookPanel}{终端 A\quad 启动实验节点}{Bash}
  \begin{lstlisting}[style=bookCommand]
ros2 launch joule0_example demo.launch.py
  \end{lstlisting}
  \end{BookPanel}
  \item \textbf{阶段 B：【功能验证与故障注入】}。【描述关键操作步骤、预期日志现象与定量观测方法。】
\end{enumerate}

\subsection{实验室安全检查清单}

% 如涉及真机动作或网络隔离红线，可配一个精炼的 safetybox
\begin{safetybox}[第 X 章实验安全红线]
\begin{enumerate}
  \item \textbf{物理急停优先：}连接 Joule~0 真机前必须确认硬件急停按钮触手可及、工作半径内无人员与杂物。
  \item \textbf{域与命名空间隔离：}多人共用实验室网络时，必须先配置小组专属 \code{ROS_DOMAIN_ID} 再启动控制节点。
\end{enumerate}
\end{safetybox}

\begin{safetychecktable}{第 X 章综合实践安全检查清单}{tab:XX-YY-safety-checklist}
  1 & 物理急停与净空 & Joule~0 硬件急停按钮处于触手可及位置，回转工作半径内无人员与杂物。 & \chkbox \\
  2 & 域与通信隔离 & 已设置小组专属 \code{ROS_DOMAIN_ID}，\code{ros2 node list} 中无其他小组节点。 & \chkbox \\
  3 & 接口与限幅核验 & 关键话题名、单位与速度/角度上限已按附录 C 核验清单逐项确认。 & \chkbox \\
\end{safetychecktable}

\subsection{实验结果定量评价表}

为对接本套系教材附录 E 的工程评价口径，各小组须在实验报告中实测并填写表~\ref{tab:XX-YY-eval-rubric} 所列定量指标，并附带终端日志或截图作为可复现证据。

\begin{evalrubrictable}{第 X 章实践结果定量评价指标体系}{tab:XX-YY-eval-rubric}
  功能完整与通过率 & 对照各阶段验收命令检查输出 & 100\% 阶段通过，0 报错 & \recordline \\
  关键时延 / 误差指标 & 使用 CLI 工具或日志时间戳实测 & 满足本章设计阈值 & \recordline \\
  安全事件与排障耗时 & 统计异常触发次数与注入故障定位耗时 & 安全事件数为 0；5~min 内定位 & \recordline \\
\end{evalrubrictable}
