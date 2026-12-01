#!/usr/bin/env python3
"""Check every link in data/resources.json.

Treats 401/403/405/429 as "blocked" (many sites reject bots), and only fails
the run on 404/410, which usually mean the resource moved or disappeared.

Usage:
    python3 scripts/check_links.py
"""

import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "resources.json"
TIMEOUT = 25
WORKERS = 8
UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 "
    "chinese-learning-resources-link-checker"
)


def check(resource):
    request = urllib.request.Request(
        resource["url"],
        headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            response.read(512)
            return resource, response.status, None
    except urllib.error.HTTPError as exc:
        return resource, exc.code, None
    except Exception as exc:  # noqa: BLE001 - report every failure as a warning
        return resource, None, str(exc)


def classify(status):
    if status is None:
        return "error"
    if 200 <= status < 400:
        return "ok"
    if status in (401, 403, 405, 429):
        return "blocked"
    if status in (404, 410):
        return "broken"
    return "error"


def main():
    resources = json.loads(DATA.read_text(encoding="utf-8"))["resources"]
    results = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(check, resource) for resource in resources]
        for future in as_completed(futures):
            results.append(future.result())

    groups = {"ok": [], "blocked": [], "broken": [], "error": []}
    for resource, status, detail in results:
        groups[classify(status)].append((resource, status, detail))

    for name in ("broken", "error", "blocked"):
        items = groups[name]
        if not items:
            continue
        print(f"\n{name.upper()} ({len(items)})")
        for resource, status, detail in sorted(items, key=lambda item: item[0]["name"]):
            reason = f"HTTP {status}" if status is not None else detail
            print(f"  - {resource['name']}: {resource['url']} ({reason})")

    print(
        f"\nChecked {len(resources)} links: "
        f"{len(groups['ok'])} ok, {len(groups['blocked'])} blocked, "
        f"{len(groups['error'])} errors, {len(groups['broken'])} broken"
    )
    if groups["broken"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
