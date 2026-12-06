#!/usr/bin/env python3
"""Search Crossref REST API (/works) and save a CSV.

Standard library only. Example:
    python search_crossref.py --query "scrub typhus azithromycin doxycycline" \
        --email you@example.com --rows 100 --out results/scrub/crossref.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.crossref.org/works"
FIELDS = ["doi", "title", "first_author", "journal", "year", "type", "cited_by"]


def fetch_json(params: dict, email: str, retries: int = 3) -> dict:
    url = BASE + "?" + urllib.parse.urlencode(params)
    ua = f"med-literature-search-skill/1.0 (mailto:{email})"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code in (429, 503) and attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            raise
    raise RuntimeError("unreachable")


def _year(item: dict) -> str:
    for key in ("published", "published-print", "published-online", "issued"):
        parts = item.get(key, {}).get("date-parts", [[None]])
        if parts and parts[0] and parts[0][0]:
            return str(parts[0][0])
    return ""


def parse_works(payload: dict) -> tuple[int, list[dict]]:
    msg = payload.get("message", {})
    rows = []
    for item in msg.get("items", []):
        authors = item.get("author", [])
        first = ""
        if authors:
            a = authors[0]
            first = " ".join(x for x in (a.get("family"), a.get("given")) if x) or a.get("name", "")
        title = " ".join(item.get("title", [])).strip()
        rows.append({
            "doi": item.get("DOI", "").lower(),
            "title": re.sub(r"<[^>]+>", "", title),
            "first_author": first,
            "journal": "; ".join(item.get("container-title", [])),
            "year": _year(item),
            "type": item.get("type", ""),
            "cited_by": item.get("is-referenced-by-count", ""),
        })
    return int(msg.get("total-results", 0)), rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", required=True, help="keywords for query.bibliographic")
    ap.add_argument("--email", required=True, help="mailto for Crossref polite pool")
    ap.add_argument("--rows", type=int, default=100, help="records to keep (max 1000)")
    ap.add_argument("--type", default="journal-article",
                    help='Crossref work type filter (default journal-article; "" for all types)')
    ap.add_argument("--out", required=True, help="output CSV path")
    args = ap.parse_args()

    params = {"query.bibliographic": args.query, "rows": min(args.rows, 1000),
              "mailto": args.email,
              "select": "DOI,title,author,container-title,published,published-print,"
                        "published-online,issued,type,is-referenced-by-count"}
    if args.type:
        params["filter"] = f"type:{args.type}"
    total, rows = parse_works(fetch_json(params, args.email))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    meta = {"database": "Crossref", "query": args.query, "type_filter": args.type,
            "search_date": dt.date.today().isoformat(),
            "total_hits": total, "retrieved": len(rows),
            "note": "Crossref ranks by relevance; total_hits counts loose keyword matches."}
    with open(os.path.splitext(args.out)[0] + "_meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)

    print(f"Crossref: {total} hits, top {len(rows)} saved to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
