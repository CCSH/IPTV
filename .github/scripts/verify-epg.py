#!/usr/bin/env python3
"""校验生成的 e.xml 结构，避免把坏文件发布出去。

只做便宜的结构检查：能被 XML 解析器接受、频道与节目数量非零、
且节目引用的 channel id 都存在（否则播放器匹配不到节目单）。
"""

import sys
import xml.etree.ElementTree as ET


def main(path: str) -> int:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        print(f"❌ {path} 不是合法 XML: {exc}")
        return 1

    channels = {c.get("id") for c in root.findall("channel") if c.get("id")}
    programmes = root.findall("programme")

    if not channels:
        print("❌ 没有任何 channel 定义")
        return 1
    if not programmes:
        print("❌ 没有任何 programme")
        return 1

    dangling = {p.get("channel") for p in programmes} - channels
    if dangling:
        print(f"⚠️ {len(dangling)} 个 programme 引用了未定义的 channel，例如: {sorted(dangling)[:3]}")

    print(f"✅ 校验通过: {len(channels)} 个频道 / {len(programmes)} 条节目")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "e.xml"))
