#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Extract a single recipe markdown file from a vendored HowToCook snapshot.

This skill vendors markdown recipes under assets/howtocook-snapshot/dishes.

Usage:
  python scripts/extract_recipe.py --root assets/howtocook-snapshot/dishes --path aquatic/红烧鱼.md

Outputs JSON:
  {name, path, markdown, sections{ingredients, steps, tips}, ingredients[], steps[]}
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List

from _write_utf8 import write_utf8


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def find_section(md: str, titles: List[str]) -> str:
    # Match '## title' until next '##'
    for t in titles:
        m = re.search(rf"^##\s*{re.escape(t)}\s*$\n(.*?)(?=^##\s|\Z)", md, flags=re.M | re.S)
        if m:
            return m.group(1).strip()
    return ""


def bullets(block: str) -> List[str]:
    out = []
    for line in block.splitlines():
        s = line.strip()
        if s.startswith("- ") or s.startswith("* "):
            out.append(re.sub(r"^[-*]\s*", "", s))
    return out


def numbered_steps(md: str) -> List[str]:
    out: List[str] = []
    # Patterns seen in HowToCook: '*' bullets under steps, or '1.' / '1、'
    for line in md.splitlines():
        s = line.strip()
        if re.match(r"^\d+[\.|、]\s*", s):
            out.append(re.sub(r"^\d+[\.|、]\s*", "", s))
        elif s.startswith("* "):
            out.append(re.sub(r"^\*\s*", "", s))
    return out


def main() -> int:
    # Note: On Windows, redirected stdout may become UTF-16.
    # We always write UTF-8 bytes at the end via write_utf8().

    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Root folder, e.g. assets/howtocook-snapshot/dishes")
    ap.add_argument("--path", required=True, help="Recipe relative path, e.g. aquatic/红烧鱼.md")
    args = ap.parse_args()

    full = os.path.join(args.root, args.path)
    if not os.path.exists(full):
        print(f"Not found: {full}", file=sys.stderr)
        return 2

    md = read_text(full)

    ingredients_block = find_section(md, ["必备原料和工具", "原料", "材料"])  # best effort
    steps_block = find_section(md, ["操作", "步骤", "做法"])  # best effort
    tips_block = find_section(md, ["附加内容", "小贴士", "Tips", "提示"])  # best effort

    ingredients = bullets(ingredients_block)
    steps = numbered_steps(steps_block) or numbered_steps(md)

    # title: first h1
    title = ""
    m = re.search(r"^#\s+(.+?)\s*$", md, flags=re.M)
    if m:
        title = m.group(1).strip()

    out = {
        "name": title.replace("的做法", "").strip() if title else os.path.splitext(os.path.basename(args.path))[0],
        "path": args.path,
        "markdown": md,
        "sections": {
            "ingredients": ingredients_block,
            "steps": steps_block,
            "tips": tips_block,
        },
        "ingredients": ingredients,
        "steps": steps,
    }

    write_utf8(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
