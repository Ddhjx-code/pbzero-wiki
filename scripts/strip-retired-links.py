#!/usr/bin/env python3
"""Strip in-content links that point at pages being retired.

The hub tables were built as link farms into the 138 entity pages. Once those
pages go, every one of those anchors is a 301 hop, which is exactly the crawl
waste the prune is meant to remove. The anchor text is still worth keeping, so
each `<a href="/retired">Text</a>` becomes just `Text`.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
plan = json.load(open("/tmp/prune.json"))
RETIRE = set(plan["retire"])

ANCHOR = re.compile(r'<a\s+[^>]*href="/(' + "|".join(map(re.escape, sorted(RETIRE, key=len, reverse=True))) + r')"[^>]*>(.*?)</a>', re.S)


def clean_text(html):
    return ANCHOR.sub(lambda m: m.group(2), html)


def walk(node, counter):
    if isinstance(node, dict):
        return {k: walk(v, counter) for k, v in node.items()}
    if isinstance(node, list):
        return [walk(v, counter) for v in node]
    if isinstance(node, str) and "<a" in node:
        new = clean_text(node)
        counter[0] += len(ANCHOR.findall(node))
        return new
    return node


def main():
    dry = "--dry-run" in sys.argv
    total = 0
    for slug in sorted(plan["keep"]):
        path = os.path.join(PAGES, f"{slug}.json")
        data = json.load(open(path, encoding="utf-8"))
        counter = [0]
        out = walk(data, counter)
        if counter[0]:
            print(f"  {slug:38} -{counter[0]:>3} 条")
            total += counter[0]
            if not dry:
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump(out, fh, ensure_ascii=False, indent=2)
                    fh.write("\n")
    print(f"\n共剥离 {total} 条指向退场页的内链{'（dry-run）' if dry else ''}")


if __name__ == "__main__":
    main()
