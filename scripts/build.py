#!/usr/bin/env python3
"""
Elastic 3-Level LaTeX Build Tool for CUMT Embodied AI Textbook Series.

Supports isolated builds at three granularities (all artifacts go into <book>/build/):
  1. Single section : python3 scripts/build.py book1 ch05 sec02
  2. Single chapter : python3 scripts/build.py book1 ch05
  3. Full book      : python3 scripts/build.py book1
  4. 3-level cascade: python3 scripts/build.py book1 ch05 sec02 --cascade
  5. Discover tree  : python3 scripts/build.py --list
  6. Clean build dir: python3 scripts/build.py book1 --clean
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent

BOOKS = {
    "book1": ("book1-ros2-dev", "第一册：ROS 2 机器人应用开发"),
    "book1-ros2-dev": ("book1-ros2-dev", "第一册：ROS 2 机器人应用开发"),
    "book2": ("book2-autonomous-ops", "第二册：智能机器人与无人系统"),
    "book2-autonomous-ops": ("book2-autonomous-ops", "第二册：智能机器人与无人系统"),
    "book3": ("book3-rl-physical-ai", "第三册：强化学习与物理 AI"),
    "book3-rl-physical-ai": ("book3-rl-physical-ai", "第三册：强化学习与物理 AI"),
}

CANONICAL_BOOKS = [
    ("book1", "book1-ros2-dev", "第一册：ROS 2 机器人应用开发"),
    ("book2", "book2-autonomous-ops", "第二册：智能机器人与无人系统"),
    ("book3", "book3-rl-physical-ai", "第三册：强化学习与物理 AI"),
]


def find_xelatex() -> str:
    """Locate xelatex binary across PATH, MacTeX, and TinyTeX installations."""
    env_bin = os.environ.get("XELATEX")
    if env_bin and Path(env_bin).is_file():
        return env_bin

    found = shutil.which("xelatex")
    if found:
        return found

    candidates = [
        Path("/Library/TeX/texbin/xelatex"),
        Path.home() / "Library/TinyTeX/bin/universal-darwin/xelatex",
        Path.home() / ".TinyTeX/bin/x86_64-linux/xelatex",
        Path.home() / ".TinyTeX/bin/aarch64-linux/xelatex",
        Path("/private/tmp/tinytex-book1/TinyTeX/bin/universal-darwin/xelatex"),
    ]
    for path in candidates:
        if path.is_file():
            return str(path)

    raise FileNotFoundError(
        "未找到 xelatex。请安装 TeX Live / MacTeX / TinyTeX，或通过环境变量 XELATEX=/path/to/xelatex 指定。"
    )


def parse_two_digit(raw: str, kind: str) -> str:
    """Normalize '5', '05', 'ch05', 'chapter05', 'sec02', 'section02' -> '05' / '02'."""
    match = re.fullmatch(r"(?:chapter|ch|section|sec|s)?0*(\d{1,2})", raw.strip().lower())
    if not match:
        raise ValueError(f"无法解析 {kind} 编号: {raw!r}（示例: 05、ch05、chapter05 或 02、sec02）")
    num = int(match.group(1))
    if not (1 <= num <= 99):
        raise ValueError(f"{kind} 编号超出范围 (1..99): {num}")
    return f"{num:02d}"


def resolve_book(raw: str) -> tuple[Path, str]:
    key = raw.strip().lower().rstrip("/")
    if key not in BOOKS:
        valid = ", ".join(b[0] for b in CANONICAL_BOOKS)
        raise ValueError(f"未知书册: {raw!r}。可选: {valid} 或对应目录名。")
    folder, label = BOOKS[key]
    book_dir = REPO_ROOT / folder
    if not book_dir.is_dir():
        raise FileNotFoundError(f"书册目录不存在: {book_dir}")
    return book_dir, label


def list_tree() -> None:
    for alias, folder, label in CANONICAL_BOOKS:
        book_dir = REPO_ROOT / folder
        print(f"[{alias}] {folder} ({label})")
        chapters_dir = book_dir / "chapters"
        if not chapters_dir.is_dir():
            print("  (无 chapters/ 目录)")
            continue
        chapters = sorted(
            p for p in chapters_dir.iterdir() if p.is_dir() and re.fullmatch(r"chapter\d{2}", p.name)
        )
        if not chapters:
            print("  (暂无章节)")
            continue
        for ch_dir in chapters:
            has_ch = (ch_dir / "chapter.tex").is_file()
            secs = sorted(
                s.name
                for s in ch_dir.iterdir()
                if s.is_dir() and re.fullmatch(r"section\d{2}", s.name) and (s / "section.tex").is_file()
            )
            has_outro = (ch_dir / "outro.tex").is_file()
            status = "OK" if has_ch else "MISSING chapter.tex"
            extra = " + outro.tex" if has_outro else ""
            sec_str = ", ".join(secs) if secs else "(无小节)"
            print(f"  - {ch_dir.name} [{status}]: {sec_str}{extra}")


def get_pdf_pages(pdf_path: Path) -> Optional[int]:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo or not pdf_path.is_file():
        return None
    proc = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        return None
    match = re.search(r"^Pages:\s*(\d+)", proc.stdout, re.MULTILINE)
    return int(match.group(1)) if match else None


def inspect_log(log_path: Path) -> dict[str, list[str]]:
    findings: dict[str, list[str]] = {
        "undefined_refs": [],
        "undefined_cites": [],
        "missing_chars": [],
        "overfull_severe": [],
    }
    if not log_path.is_file():
        return findings

    text = log_path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if "Reference `" in line and "undefined" in line:
            findings["undefined_refs"].append(line.strip())
        elif "Citation `" in line and "undefined" in line:
            findings["undefined_cites"].append(line.strip())
        elif line.startswith("Missing character:"):
            findings["missing_chars"].append(line.strip())
        elif line.startswith("Overfull \\hbox"):
            m = re.search(r"\((\d+(?:\.\d+)?)pt too wide\)", line)
            if m and float(m.group(1)) >= 15.0:
                findings["overfull_severe"].append(line.strip())
    return findings


def run_xelatex(
    xelatex: str,
    book_dir: Path,
    jobname: str,
    tex_input: str,
    passes: int = 2,
    strict_refs: bool = False,
) -> Path:
    build_dir = book_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    tex_bin = str(Path(xelatex).resolve().parent)
    prev_path = env.get("PATH", "")
    if tex_bin not in prev_path.split(os.pathsep):
        env["PATH"] = f"{tex_bin}{os.pathsep}{prev_path}" if prev_path else tex_bin
    common_tex = str((REPO_ROOT / "common" / "latex").resolve())
    prev_texinputs = env.get("TEXINPUTS", "")
    env["TEXINPUTS"] = f"{common_tex}//:{prev_texinputs}" if prev_texinputs else f"{common_tex}//:"

    cmd = [
        xelatex,
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={build_dir}",
        f"-jobname={jobname}",
        tex_input,
    ]

    for i in range(1, passes + 1):
        proc = subprocess.run(cmd, cwd=book_dir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            log_file = build_dir / f"{jobname}.log"
            print(f"[FAIL] {book_dir.name}/{jobname} (pass {i}/{passes}) 编译失败！", file=sys.stderr)
            tail = "\n".join(proc.stdout.splitlines()[-35:])
            print(tail, file=sys.stderr)
            if proc.stderr.strip():
                print("--- stderr ---", file=sys.stderr)
                print("\n".join(proc.stderr.splitlines()[-20:]), file=sys.stderr)
            print(f"完整日志: {log_file}", file=sys.stderr)
            sys.exit(proc.returncode)

    pdf_path = build_dir / f"{jobname}.pdf"
    log_path = build_dir / f"{jobname}.log"
    pages = get_pdf_pages(pdf_path)
    page_info = f" ({pages} 页)" if pages is not None else ""
    rel_pdf = pdf_path.relative_to(REPO_ROOT)
    print(f"[OK] {rel_pdf}{page_info}")

    findings = inspect_log(log_path)
    if findings["missing_chars"]:
        print(f"  [WARN] Missing characters: {len(findings['missing_chars'])} 条（请检查字体支持）")
    if findings["undefined_refs"]:
        label = "ERROR" if strict_refs else "INFO"
        hint = "" if strict_refs else "（单节/单章审阅模式中跨章引用未解析属正常现象）"
        print(f"  [{label}] Undefined references: {len(findings['undefined_refs'])} 条{hint}")
        for item in findings["undefined_refs"][:5]:
            print(f"    - {item}")
        if strict_refs:
            sys.exit(2)
    if findings["overfull_severe"]:
        print(f"  [WARN] Overfull hbox (>=15pt): {len(findings['overfull_severe'])} 处")

    return pdf_path


FLOAT_ENV_PATTERN = re.compile(
    r"\\begin\{(table\*?|figure\*?|troubleshoottable|safetychecktable|longtable)\}"
)


def count_preceding_floats(chapter_dir: Path, sec: str) -> tuple[int, int]:
    """统计同一章中位于当前节之前的表格与图数量，供单节审阅稿延续编号。"""
    tables = 0
    figures = 0
    target = int(sec)
    for sec_dir in sorted(chapter_dir.glob("section[0-9][0-9]")):
        if not sec_dir.is_dir() or int(sec_dir.name[-2:]) >= target:
            continue
        sec_file = sec_dir / "section.tex"
        if not sec_file.is_file():
            continue
        text = sec_file.read_text(encoding="utf-8", errors="replace")
        # 去掉注释和代码块，避免把代码示例里的 LaTeX 写法误计入图表编号
        text = re.sub(r"(?m)(?<!\\)%.*$", "", text)
        text = re.sub(r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}", "", text, flags=re.S)
        for env in FLOAT_ENV_PATTERN.findall(text):
            if env.startswith("figure"):
                figures += 1
            else:
                tables += 1
    return tables, figures


def build_section(xelatex: str, book_dir: Path, label: str, ch: str, sec: str, passes: int) -> Path:
    ch_dir = book_dir / "chapters" / f"chapter{ch}"
    sec_file = ch_dir / f"section{sec}" / "section.tex"
    if not sec_file.is_file():
        raise FileNotFoundError(f"找不到小节文件: {sec_file}")
    table_count, figure_count = count_preceding_floats(ch_dir, sec)
    tex_expr = (
        f"\\def\\ReviewMode{{section}}"
        f"\\def\\ReviewBookLabel{{{label}}}"
        f"\\def\\ReviewChapter{{{ch}}}"
        f"\\def\\ReviewSection{{{sec}}}"
        f"\\def\\ReviewTableOffset{{{table_count}}}"
        f"\\def\\ReviewFigureOffset{{{figure_count}}}"
        f"\\input{{../common/latex/review-wrapper.tex}}"
    )
    return run_xelatex(xelatex, book_dir, f"ch{ch}-s{sec}", tex_expr, passes=passes, strict_refs=False)


def build_chapter(xelatex: str, book_dir: Path, label: str, ch: str, passes: int) -> Path:
    ch_file = book_dir / "chapters" / f"chapter{ch}" / "chapter.tex"
    if not ch_file.is_file():
        raise FileNotFoundError(f"找不到章入口文件: {ch_file}")
    tex_expr = (
        f"\\def\\ReviewMode{{chapter}}"
        f"\\def\\ReviewBookLabel{{{label}}}"
        f"\\def\\ReviewChapter{{{ch}}}"
        f"\\input{{../common/latex/review-wrapper.tex}}"
    )
    return run_xelatex(xelatex, book_dir, f"ch{ch}", tex_expr, passes=passes, strict_refs=False)


def build_book(xelatex: str, book_dir: Path, passes: int, strict_refs: bool = False) -> Path:
    main_file = book_dir / "main.tex"
    if not main_file.is_file():
        raise FileNotFoundError(f"找不到整册入口文件: {main_file}")
    return run_xelatex(xelatex, book_dir, "main", "main.tex", passes=passes, strict_refs=strict_refs)


def main() -> None:
    parser = argparse.ArgumentParser(description="三册教材弹性编译工具（支持小节 / 单章 / 整册隔离编译）")
    parser.add_argument("book", nargs="?", help="书册标识：book1 / book2 / book3（或完整目录名）")
    parser.add_argument("chapter", nargs="?", help="可选：章号（如 ch05、chapter05、5）")
    parser.add_argument("section", nargs="?", help="可选：节号（如 sec02、section02、2）")
    parser.add_argument("--list", action="store_true", help="列出当前各册自动扫描到的章与节")
    parser.add_argument("--clean", action="store_true", help="清理指定书册（或全部书册）的 build/ 目录")
    parser.add_argument(
        "--cascade",
        action="store_true",
        help="执行三级联编验证：指定小节时依次编译 小节 -> 所属章 -> 整册；指定章时依次编译 章 -> 整册",
    )
    parser.add_argument("--passes", type=int, default=2, help="XeLaTeX 编译遍数（默认 2）")
    parser.add_argument("--strict-refs", action="store_true", help="整册编译时若存在未定义引用则返回非零状态码")
    args = parser.parse_args()

    if args.list:
        list_tree()
        return

    if args.clean:
        targets = [resolve_book(args.book)[0]] if args.book else [REPO_ROOT / b[1] for b in CANONICAL_BOOKS]
        for book_dir in targets:
            bdir = book_dir / "build"
            if bdir.exists():
                shutil.rmtree(bdir)
                print(f"[CLEAN] 已清理 {bdir.relative_to(REPO_ROOT)}")
        return

    if not args.book:
        parser.print_help()
        sys.exit(1)

    book_dir, label = resolve_book(args.book)
    xelatex = find_xelatex()

    if args.chapter and args.section:
        ch = parse_two_digit(args.chapter, "chapter")
        sec = parse_two_digit(args.section, "section")
        build_section(xelatex, book_dir, label, ch, sec, args.passes)
        if args.cascade:
            build_chapter(xelatex, book_dir, label, ch, args.passes)
            build_book(xelatex, book_dir, args.passes, strict_refs=args.strict_refs)
    elif args.chapter:
        ch = parse_two_digit(args.chapter, "chapter")
        build_chapter(xelatex, book_dir, label, ch, args.passes)
        if args.cascade:
            build_book(xelatex, book_dir, args.passes, strict_refs=args.strict_refs)
    else:
        build_book(xelatex, book_dir, args.passes, strict_refs=args.strict_refs)


if __name__ == "__main__":
    main()
