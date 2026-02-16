#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Search HowToCook recipes index.

Usage examples:
  python scripts/search_recipes.py --index references/recipes_index.json --query "番茄" --limit 10
  python scripts/search_recipes.py --index references/recipes_index.json --ingredient "鸡蛋" --limit 20
  python scripts/search_recipes.py --index references/recipes_index.json --name "红烧鱼"
"""

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List

from _write_utf8 import write_utf8


def norm(s: str) -> str:
    s = s or ""
    s = s.strip().lower()
    # remove most whitespace
    s = re.sub(r"\s+", "", s)
    return s


def load_index(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def score_item(item: Dict[str, Any], q: str, ing: str) -> int:
    score = 0
    name = norm(item.get("name", ""))
    category = norm(item.get("category", ""))
    ings = [norm(x) for x in item.get("ingredients", [])]

    if q:
        if q in name:
            score += 100
        if q in category:
            score += 20
        # partial ingredient match
        for x in ings:
            if q and q in x:
                score += 10

    if ing:
        for x in ings:
            if ing in x:
                score += 50
                break

    return score


def main() -> int:
    # Note: On Windows, redirected stdout may become UTF-16.
    # We always write UTF-8 bytes at the end via write_utf8().

    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True, help="Path to recipes_index.json")
    ap.add_argument("--query", default="", help="Free text query (name/category/ingredient)")
    ap.add_argument("--ingredient", default="", help="Ingredient keyword")
    ap.add_argument("--name", default="", help="Exact/contains recipe name")
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    index_path = args.index
    if not os.path.exists(index_path):
        print(f"Index not found: {index_path}", file=sys.stderr)
        return 2

    items = load_index(index_path)

    nameq = norm(args.name)
    q = norm(args.query)
    ing = norm(args.ingredient)

    results = []
    for it in items:
        if nameq and nameq not in norm(it.get("name", "")):
            continue
        sc = score_item(it, q, ing)
        if (q or ing or nameq) and sc <= 0:
            continue
        results.append((sc, it))

    results.sort(key=lambda x: (-x[0], x[1].get("name", "")))
    out = []
    for sc, it in results[: max(1, args.limit)]:
        out.append(
            {
                "score": sc,
                "name": it.get("name"),
                "category": it.get("category"),
                "path": it.get("path"),
                "ingredients": it.get("ingredients", [])[:20],
            }
        )

    write_utf8(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
