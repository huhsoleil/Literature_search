#!/usr/bin/env python3
"""Search PubMed with NCBI E-utilities (esearch + esummary) and save a CSV.

Standard library only. Example:
    python search_pubmed.py --query '"Scrub Typhus"[MeSH] AND azithromycin[tiab]' \
        --email you@example.com --max 200 --out results/scrub/pubmed.csv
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

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "med-literature-search-skill"
FIELDS = ["pmid", "pmcid", "doi", "title", "first_author", "journal", "year", "pub_types"]


def fetch_json(endpoint: str, params: dict, retries: int = 3) -> dict:
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(retries):
        try:
            req = urllib.request.Request(BASE + endpoint, data=data,
                                         headers={"User-Agent": TOOL})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise RuntimeError("unreachable")


def parse_esearch(payload: dict) -> tuple[int, list[str], str]:
    res = payload.get("esearchresult", {})
    if "ERROR" in res:
        raise RuntimeError(f"PubMed error: {res['ERROR']}")
    return (int(res.get("count", 0)), list(res.get("idlist", [])),
            res.get("querytranslation", ""))


def parse_esummary(payload: dict) -> list[dict]:
    result = payload.get("result", {})
    rows = []
    for uid in result.get("uids", []):
        rec = result.get(uid, {})
        doi, pmcid = "", ""
        for aid in rec.get("articleids", []):
            if aid.get("idtype") == "doi" and not doi:
                doi = aid.get("value", "")
            elif aid.get("idtype") == "pmc" and not pmcid:
                pmcid = aid.get("value", "")
        authors = rec.get("authors", [])
        rows.append({
            "pmid": uid,
            "pmcid": pmcid,
            "doi": doi.lower(),
            "title": rec.get("title", "").strip(),
            "first_author": authors[0].get("name", "") if authors else "",
            "journal": rec.get("fulljournalname") or rec.get("source", ""),
            "year": (rec.get("pubdate") or "")[:4],
            "pub_types": "; ".join(rec.get("pubtype", [])),
        })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", required=True, help="PubMed query string")
    ap.add_argument("--email", required=True, help="contact e-mail sent to NCBI")
    ap.add_argument("--max", type=int, default=200, help="max records (default 200)")
    ap.add_argument("--out", required=True, help="output CSV path")
    args = ap.parse_args()

    common = {"db": "pubmed", "tool": TOOL, "email": args.email}
    api_key = os.environ.get("NCBI_API_KEY")
    if api_key:
        common["api_key"] = api_key
    pause = 0.12 if api_key else 0.4

    count, ids, translation = parse_esearch(fetch_json("esearch.fcgi", {
        **common, "term": args.query, "retmax": args.max,
        "retmode": "json", "sort": "relevance"}))
    rows: list[dict] = []
    for i in range(0, len(ids), 100):
        time.sleep(pause)
        rows += parse_esummary(fetch_json("esummary.fcgi", {
            **common, "id": ",".join(ids[i:i + 100]), "retmode": "json"}))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    meta = {"database": "PubMed", "query": args.query,
            "query_translation": translation,
            "search_date": dt.date.today().isoformat(),
            "total_hits": count, "retrieved": len(rows)}
    with open(os.path.splitext(args.out)[0] + "_meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)

    print(f"PubMed: {count} hits, {len(rows)} records saved to {args.out}")
    print(f"Query as translated by PubMed: {translation}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
