# 编写决策与架构共识记录（Decisions Log）

> 按时间倒序记录经用户拍板的架构、协作、风格与内容决策，确保不同时间段的 Agent 与协作者口径一致。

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
