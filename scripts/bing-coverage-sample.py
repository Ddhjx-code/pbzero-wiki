#!/usr/bin/env python3
"""Sample Bing index coverage for a site's sitemap URLs.

Usage: python3 scripts/bing-coverage-sample.py e33 30
"""
import importlib.util
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("bing", os.path.join(ROOT, "scripts", "bing-api.py"))
bing = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bing)

PROXIES = ["http://127.0.0.1:7897", "http://127.0.0.1:58984", ""]


def call_safe(**params):
    for attempt in range(6):
        px = PROXIES[attempt % len(PROXIES)]
        os.environ["HTTPS_PROXY"] = os.environ["https_proxy"] = px
        os.environ["HTTP_PROXY"] = os.environ["http_proxy"] = px
        try:
            return bing.call("GetUrlInfo", **params)
        except SystemExit:
            time.sleep(3 + attempt)
        except Exception:  # noqa: BLE001
            time.sleep(2 + attempt)
    return None


def dot(v):
    m = re.search(r"/Date\((-?\d+)", str(v))
    if not m:
        return None
    ms = int(m.group(1))
    if ms <= 0:
        return None
    return datetime(1970, 1, 1) + timedelta(milliseconds=ms)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "e33"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    site = bing.SITES[name]
    local = os.environ.get("SITEMAP_FILE")
    if local and os.path.exists(local):
        xml = open(local, encoding="utf-8").read()
    else:
        req = urllib.request.Request(f"{site}sitemap.xml", headers={"User-Agent": "Mozilla/5.0"})
        xml = urllib.request.urlopen(req, timeout=30).read().decode()
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    random.seed(7)
    sample = random.sample(urls, min(limit, len(urls)))
    known = crawled = 0
    for i, u in enumerate(sample, 1):
        d = call_safe(siteUrl=site, url=u)
        disc = dot(d.get("DiscoveryDate")) if d else None
        craw = dot(d.get("LastCrawledDate")) if d else None
        if disc:
            known += 1
        if craw:
            crawled += 1
        mark = "抓过" if craw else ("仅发现" if disc else "未知")
        print(f"  [{i:>2}/{len(sample)}] {mark}  {u.replace(site,'/')[:52]}")
        time.sleep(2.0)
    print(f"\n{name}: 抽样 {len(sample)}/{len(urls)} 页 → 发现 {known} ({known/len(sample)*100:.0f}%)，抓过 {crawled} ({crawled/len(sample)*100:.0f}%)")


if __name__ == "__main__":
    main()
