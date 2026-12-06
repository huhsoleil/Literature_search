#!/usr/bin/env python3
"""Search OpenAlex (/works) and save a CSV.

Standard library only. Requires a free API key in the environment variable
OPENALEX_API_KEY or in a .env file in the current folder. Example:
    python search_openalex.py --query "scrub typhus azithromycin doxycycline" \
        --per-page 100 --out results/scrub/openalex.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.openalex.org/works"
FIELDS = ["doi", "pmid", "title", "journal", "year", "type",
          "cited_by", "is_oa", "oa_url", "openalex_id"]


def load_key() -> str:
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if key:
        return key
    if os.path.exists(".env"):
        with open(".env", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("OPENALEX_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def fetch_json(params: dict, retries: int = 3) -> dict:
    url = BASE + "?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "med-literature-search-skill/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            if err.code in (401, 403):
                raise SystemExit("OpenAlex rejected the API key. Check OPENALEX_API_KEY "
                                 "(get a free key at https://openalex.org/settings/api).")
            raise
    raise RuntimeError("unreachable")


def _strip(url: str | None, prefix: str) -> str:
    return (url or "").replace(prefix, "")


def parse_works(payload: dict) -> tuple[int, list[dict]]:
    rows = []
    for w in payload.get("results", []):
        loc = w.get("primary_location") or {}
        src = loc.get("source") or {}
        oa = w.get("open_access") or {}
        ids = w.get("ids") or {}
        rows.append({
            "doi": _strip(w.get("doi"), "https://doi.org/").lower(),
            "pmid": _strip(ids.get("pmid"), "https://pubmed.ncbi.nlm.nih.gov/").strip("/"),
            "title": (w.get("display_name") or "").strip(),
            "journal": src.get("display_name", ""),
            "year": w.get("publication_year", ""),
            "type": w.get("type", ""),
            "cited_by": w.get("cited_by_count", ""),
            "is_oa": oa.get("is_oa", ""),
            "oa_url": oa.get("oa_url") or "",
            "openalex_id": _strip(w.get("id"), "https://openalex.org/"),
        })
    return int(payload.get("meta", {}).get("count", 0)), rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", required=True, help="keywords for search=")
    ap.add_argument("--per-page", type=int, default=100, help="records to keep (max 100)")
    ap.add_argument("--filter", default="", help="optional OpenAlex filter, e.g. publication_year:>2015")
    ap.add_argument("--fulltext", action="store_true",
                    help="search title, abstract and full text (default: title and abstract only)")
    ap.add_argument("--out", required=True, help="output CSV path")
    args = ap.parse_args()

    key = load_key()
    if not key:
        print("OPENALEX_API_KEY not found. Get a free key at https://openalex.org/settings/api "
              "and put OPENALEX_API_KEY=<key> in .env", file=sys.stderr)
        return 2
    params = {"per_page": min(args.per_page, 100), "api_key": key,
              "select": "id,doi,ids,display_name,publication_year,type,"
                        "primary_location,cited_by_count,open_access"}
    filters = [args.filter] if args.filter else []
    if args.fulltext:
        params["search"] = args.query
    else:
        # The plain search= parameter also matches full text and inflates hits.
        filters.insert(0, "title_and_abstract.search:" + args.query.replace(",", " "))
        params["sort"] = "relevance_score:desc"
    if filters:
        params["filter"] = ",".join(filters)
    total, rows = parse_works(fetch_json(params))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    meta = {"database": "OpenAlex", "query": args.query, "filter": args.filter,
            "scope": "title, abstract, full text" if args.fulltext else "title and abstract",
            "search_date": dt.date.today().isoformat(),
            "total_hits": total, "retrieved": len(rows)}
    with open(os.path.splitext(args.out)[0] + "_meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)

    n_oa = sum(1 for r in rows if r["is_oa"] is True)
    print(f"OpenAlex: {total} hits, top {len(rows)} saved to {args.out} ({n_oa} open access)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
