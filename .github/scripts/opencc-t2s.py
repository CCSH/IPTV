#!/usr/bin/env python3
"""繁转简（t2s），替代 apt 版 opencc CLI。

系统 opencc 需要 apt-get update + install，约占 16s；
项目已用 pip 版 opencc-python-reimplemented，复用可省掉整个 apt 步骤。
用法: opencc-t2s.py <文件> [文件...]
"""

import sys

import opencc


def main(paths: list) -> int:
    converter = opencc.OpenCC("t2s")
    for path in paths:
        try:
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
        except OSError as exc:
            print(f"⚠️ 读取失败 {path}: {exc}")
            continue

        converted = converter.convert(content)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(converted)

        changed = "已转换" if converted != content else "无变化"
        print(f"🔤 {path}: {changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
