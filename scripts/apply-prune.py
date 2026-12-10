#!/usr/bin/env python3
"""Remove the retired page files and write the 301 map into vercel.json.

Static export means Next.js cannot answer a redirect itself, so retired URLs are
handled by vercel.json, which is evaluated before the static files are served.
Every retired URL keeps answering with a 301 to the hub that now carries its
content, so nothing that was ever linked or indexed starts returning 404.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
plan = json.load(open("/tmp/prune.json"))
RETIRE = plan["retire"]

# Aliases that already existed, plus the ones whose old destination is retired.
ALIASES = {
    "/the-hunt": "/boss-list",
    "/puppet-boss": "/boss-list",
    "/commander-cleave": "/boss-list",
    "/drunken-sword-boss": "/boss-list",
}

removed = []
for slug in sorted(RETIRE):
    path = os.path.join(PAGES, f"{slug}.json")
    if os.path.exists(path):
        os.remove(path)
        removed.append(slug)

redirects = [{"source": f"/{s}", "destination": d, "permanent": True} for s, d in sorted(RETIRE.items())]
redirects += [{"source": s, "destination": d, "permanent": True} for s, d in sorted(ALIASES.items())]

with open(os.path.join(ROOT, "vercel.json"), "w", encoding="utf-8") as fh:
    json.dump({"redirects": redirects}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

left = sorted(os.path.basename(p)[:-5] for p in os.listdir(PAGES) if p.endswith(".json"))
print(f"删除 {len(removed)} 个页面文件，剩 {len(left)} 个")
print(f"vercel.json 写入 {len(redirects)} 条 301")
