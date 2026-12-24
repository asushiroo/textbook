# 第三册：《强化学习与物理 AI：Joule 0 具身智能策略与科研实践》

对应中国矿业大学人工智能专业培养方案课程 `E2408501`《强化学习》（第 6 学期，2 学分 / 32 课内学时 + 24 课外物理 AI 与毕设拓展）。

## 新增章节方法（弹性编译）

按如下规范新增目录与文件后，无需修改 `main.tex`，根目录 `scripts/build.py` 会自动扫描编译：

```text
chapters/chapter01/
├── chapter.tex             # 章头、场景导入、学习目标，末尾写 \AutoLoadSections{01}
├── images/                 # 本章插图（命名：ch01_s01_xxx.png）
├── section01/section.tex   # 纯正文片段
├── section02/section.tex
└── outro.tex               # 可选：章末 FAQ 与习题
```

## 编译命令

```bash
python3 scripts/build.py book3 ch01 sec01 --cascade
python3 scripts/build.py book3
```
