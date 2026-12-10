#!/usr/bin/env python3
"""Work out which pages leave the site and where they should 301 to.

The 138 entity pages (weapons, trophies, bosses) are one template with the
name and the reward swapped. Everything they say per entity already lives in
src/data/entities/*.json and is rendered on the hub tables, so retiring them
costs no facts - it only removes 138 near-duplicate documents.

Usage:
    python3 scripts/plan-prune.py            # print the plan
    python3 scripts/plan-prune.py --json f   # write {slug: destination}
"""
import json
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
ENTS = os.path.join(ROOT, "src/data/entities")


def ent_slugs(name):
    path = os.path.join(ENTS, f"{name}.json")
    data = json.load(open(path, encoding="utf-8"))
    return [x["slug"] for x in data] if isinstance(data, list) else []


# Entity pages: hub already renders the whole table, so the page is a duplicate.
RETIRE = {}
for slug in ent_slugs("weapons"):
    RETIRE[slug] = "/weapons"
for slug in ent_slugs("trophies"):
    RETIRE[slug] = "/trophy-list"
for slug in ent_slugs("bosses") + ent_slugs("bosses-prelaunch"):
    RETIRE[slug] = "/boss-list"

# Non-entity pages that duplicate or no longer answer anything.
EXTRA = {
    "blades": "/weapons",              # second weapon index, same table
    "boss-video-guides": "/boss-guide",  # no videos on it
    "npcs": "/characters",             # 202 words, all in the character hub
    "seven-stars": "/boss-list",       # one boss, written as a page
    "pre-order-guide": "/release-date",  # game shipped 2026-10-29
    "patch-notes": "/news",            # news hub already carries the patches
}
RETIRE.update(EXTRA)


def main():
    existing = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(PAGES, "*.json"))}
    retire = {s: d for s, d in RETIRE.items() if s in existing}
    keep = sorted(existing - set(retire))

    for s in sorted(retire):
        print(f"  -{s:34} -> {retire[s]}")
    print(f"\n退场 {len(retire)} 页，保留 {len(keep)} 页（含首页共 {len(keep) + 1} URL）")
    print("\n保留:")
    for s in keep:
        print(f"  {s}")

    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        json.dump({"retire": retire, "keep": keep}, open(out, "w"), indent=2, ensure_ascii=False)
        print(f"\nwritten {out}")


if __name__ == "__main__":
    main()
