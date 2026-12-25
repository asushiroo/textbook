# 新章 / 新节快速起步样板（`common/latex/templates/`）

本目录提供与三册共享模板（`common/latex/book-style.tex` + `common/latex/codebox.tex`）完全对齐的可编译骨架文件：

| 样板文件 | 复制目标路径（示例：第一册第 4 章） | 说明 |
|---|---|---|
| `chapter.tex.tpl` | `book1-ros2-dev/chapters/chapter04/chapter.tex` | 章首三件套（`scenariobox` + 4 条双栏 `introduction` + `chaptermaptable`）+ `\AutoLoadSections{04}` |
| `section.tex.tpl` | `book1-ros2-dev/chapters/chapter04/section01/section.tex` | 正文小节模板（`definition`、`boundarybox`、`BookPanel` 命令/输出/源码、`note`） |
| `practice_section.tex.tpl` | `book1-ros2-dev/chapters/chapter04/section06/section.tex` | 章末综合实践节（环境核验、分阶段步骤、`safetybox`、`safetychecktable`、`evalrubrictable`） |
| `outro.tex.tpl` | `book1-ros2-dev/chapters/chapter04/outro.tex` | 章末收束（`\chapterfaq` + `chapterproblems` + `answerhints`，自动紧跟末节加载） |

## 30 秒上手

1. 按上表复制对应 `.tpl` 文件并去掉 `.tpl` 后缀（注意修改 `chapter.tex` 末尾的 `\AutoLoadSections{XX}` 两位章号）。
2. 所有代码块统一用 `BookPanel`（命令 `style=bookCommand`、输出 `style=bookOutput`、源码 `style=bookSource`），无需在章节或 `main.tex` 中额外 `\input{codebox}`。
3. 编写完成后在仓库根目录运行三级联编验收：

```bash
python3 scripts/build.py book1 ch04 sec01 --cascade
```

完整环境速查与排版细则见 [context/template_style_guide.md](../../../context/template_style_guide.md)。
