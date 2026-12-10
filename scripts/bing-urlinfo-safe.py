#!/usr/bin/env python3
"""Robust wrapper: query Bing GetUrlInfo for a list of paths with proxy fallback.

The machine's default proxy flaps between 502 and SSL EOF, so every call is
retried across both known proxies. Usage:
    python3 scripts/bing-urlinfo-safe.py /weapons /map ...
"""
import importlib.util
import os
import re
import sys
import time
import urllib.error
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("bing", os.path.join(ROOT, "scripts", "bing-api.py"))
bing = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bing)

PROXIES = ["http://127.0.0.1:7897", "http://127.0.0.1:58984", ""]


def call_safe(method, **params):
    last = None
    for attempt in range(8):
        os.environ["HTTPS_PROXY"] = os.environ["https_proxy"] = PROXIES[attempt % len(PROXIES)]
        os.environ["HTTP_PROXY"] = os.environ["http_proxy"] = PROXIES[attempt % len(PROXIES)]
        try:
            return bing.call(method, **params)
        except SystemExit as exc:  # bing.call sys.exit()s on HTTPError
            last = str(exc)[:80]
            if "400" in last and "Throttle" in last:
                time.sleep(4 + 2 * attempt)
                continue
            time.sleep(2 + attempt)
        except Exception as exc:  # noqa: BLE001 - network flake
            last = f"{type(exc).__name__}: {exc}"
            time.sleep(2 + attempt)
    print(f"    !! 放弃 {method} {params.get('url','')} ({last})")
    return None


def fmt(v):
    m = re.search(r"/Date\((-?\d+)", str(v))
    if not m:
        return "-"
    ms = int(m.group(1))
    if ms <= 0:
        return "从未"
    return (datetime(1970, 1, 1) + timedelta(milliseconds=ms) + timedelta(hours=8)).strftime("%m-%d %H:%M")


def main():
    site = "https://pbzero.wiki/"
    for path in sys.argv[1:]:
        url = "https://pbzero.wiki" + path
        d = call_safe("GetUrlInfo", siteUrl=site, url=url)
        if d is None:
            print(f"{path:24} 查询失败")
        else:
            print(f"{path:24} 发现={fmt(d.get('DiscoveryDate')):9} 抓取={fmt(d.get('LastCrawledDate')):9} size={d.get('DocumentSize')}")
        time.sleep(2.5)


if __name__ == "__main__":
    main()
