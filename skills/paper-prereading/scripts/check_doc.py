#!/usr/bin/env python3
"""检查读前学习文档的 Markdown 结构：表格列数、图片链接、$$ 配对。

用法: python3 check_doc.py <读前文档.md>
图片链接按文档所在目录解析。全部通过时退出码为 0。
"""
import os
import re
import sys


def main(path):
    base = os.path.dirname(os.path.abspath(path))
    text = open(path, encoding="utf-8").read()
    lines = text.split("\n")
    problems = []

    # 表格：同一个表格内每行的竖线数应一致（公式里的裸 | 会撑坏表格）
    in_code, block = False, []

    def flush(block):
        counts = {l.strip().count("|") for _, l in block}
        if len(counts) > 1:
            rows = ", ".join(f"第{i}行({l.strip().count('|')})" for i, l in block)
            problems.append(f"表格列数不一致: {rows}")

    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("|"):
            block.append((i, line))
        else:
            if block:
                flush(block)
            block = []
    if block:
        flush(block)

    # 图片链接
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    for img in images:
        if not img.startswith("http") and not os.path.exists(os.path.join(base, img)):
            problems.append(f"图片不存在: {img}")

    # $$ 配对（代码块外）
    no_code = re.sub(r"```[\s\S]*?```", "", text)
    if no_code.count("$$") % 2:
        problems.append("$$ 数量为奇数，有展示公式没有闭合")

    print(f"{len(lines)} 行, {len(images)} 张图片")
    for p in problems:
        print("问题:", p)
    print("通过" if not problems else f"共 {len(problems)} 个问题")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
