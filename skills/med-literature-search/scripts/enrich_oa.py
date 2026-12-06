#!/usr/bin/env python3
"""Fill open-access status for every work in merged.csv, then rebuild merge_summary.md.

Searches return OA status only for the works OpenAlex itself ranked in its top
results, so most PubMed- and Crossref-only records start with a blank is_oa.
This script looks every remaining work up in OpenAlex by DOI (or PMID when there
is no DOI), 50 identifiers per request, and also treats a PubMed Central ID as
free full text. Standard library only; needs OPENALEX_API_KEY (.env or env var).

Example:
    python enrich_oa.py --dir results/scrub-typhus
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge_results as mr  # noqa: E402
from search_openalex import fetch_json, load_key  # noqa: E402

BATCH = 50
IDCONV = "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/"


def pmc_by_doi(dois: list[str], email: str) -> dict[str, str]:
    """Return {doi: pmcid} from the NCBI PMC ID Converter (DOIs only, 200 per call)."""
    import json
    import urllib.parse
    import urllib.request
    found: dict[str, str] = {}
    for chunk in _chunks(dois, 200):
        url = IDCONV + "?" + urllib.parse.urlencode({
            "ids": ",".join(chunk), "idtype": "doi", "format": "json",
            "tool": "med-literature-search-skill", "email": email})
        req = urllib.request.Request(url, headers={"User-Agent": "med-literature-search-skill/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for rec in data.get("records", []):
            if rec.get("pmcid"):
                found[mr.norm_doi(str(rec.get("requested-id", "")))] = rec["pmcid"]
        time.sleep(0.4)
    return found


def _chunks(items: list[str], size: int):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def lookup(kind: str, ids: list[str], key: str) -> dict[str, dict]:
    """Return {identifier: work} for kind 'doi' or 'pmid'."""
    found: dict[str, dict] = {}
    for chunk in _chunks(ids, BATCH):
        payload = fetch_json({
            "filter": f"{kind}:" + "|".join(chunk), "per_page": BATCH, "api_key": key,
            "select": "doi,ids,open_access,cited_by_count"})
        for w in payload.get("results", []):
            if kind == "doi":
                ident = mr.norm_doi(w.get("doi") or "")
            else:
                ident = ((w.get("ids") or {}).get("pmid") or "").rstrip("/").rsplit("/", 1)[-1]
            if ident:
                found[ident] = w
        time.sleep(0.2)
    return found


def apply(rec: dict, w: dict) -> None:
    oa = w.get("open_access") or {}
    rec["is_oa"] = oa.get("is_oa", "")
    if not rec.get("oa_url"):
        rec["oa_url"] = oa.get("oa_url") or ""
    if not rec.get("cited_by_openalex") and w.get("cited_by_count") is not None:
        rec["cited_by_openalex"] = w["cited_by_count"]
    if not rec.get("doi") and w.get("doi"):
        rec["doi"] = mr.norm_doi(w["doi"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", required=True, help="folder holding merged.csv")
    ap.add_argument("--email", default="anonymous@example.com",
                    help="contact e-mail for the NCBI PMC ID Converter")
    args = ap.parse_args()

    path = os.path.join(args.dir, "merged.csv")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        records = list(csv.DictReader(fh))
    for rec in records:
        for f in mr.FIELDS:
            rec.setdefault(f, "")

    # 1. PubMed Central copies are free full text. Find PMCIDs for DOIs first.
    need = sorted({mr.norm_doi(r["doi"]) for r in records if r["doi"] and not r.get("pmcid")})
    try:
        pmc = pmc_by_doi(need, args.email) if need else {}
    except Exception as exc:  # keep going with OpenAlex if NCBI is unreachable
        print(f"PMC ID Converter failed ({exc}); continuing with OpenAlex only.", file=sys.stderr)
        pmc = {}
    for rec in records:
        if not rec.get("pmcid") and mr.norm_doi(rec["doi"]) in pmc:
            rec["pmcid"] = pmc[mr.norm_doi(rec["doi"])]
    n_pmc = 0
    for rec in records:
        if rec.get("pmcid") and str(rec["is_oa"]).lower() != "true":
            rec["is_oa"] = True
            rec["oa_url"] = rec["oa_url"] or f"https://pmc.ncbi.nlm.nih.gov/articles/{rec['pmcid']}/"
            n_pmc += 1

    # 2. OpenAlex lookup for every record whose OA status is still unknown.
    key = load_key()
    unknown = [r for r in records if r["is_oa"] in ("", None)]
    n_found = 0
    if unknown and not key:
        print("OPENALEX_API_KEY not found; only PubMed Central IDs were used.", file=sys.stderr)
    elif unknown:
        by_doi = lookup("doi", sorted({mr.norm_doi(r["doi"]) for r in unknown if r["doi"]}), key)
        by_pmid = lookup("pmid", sorted({r["pmid"] for r in unknown if not r["doi"] and r["pmid"]}), key)
        for rec in unknown:
            w = by_doi.get(mr.norm_doi(rec["doi"])) if rec["doi"] else by_pmid.get(rec["pmid"])
            if w:
                apply(rec, w)
                n_found += 1

    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=mr.FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    counts = {name: "" for name, _ in mr.SOURCES}
    mr.write_summary(args.dir, records, counts)

    still = sum(1 for r in records if r["is_oa"] in ("", None))
    n_oa = sum(1 for r in records if str(r["is_oa"]).lower() == "true")
    print(f"OA status filled: {n_pmc} from PubMed Central IDs, {n_found} from OpenAlex lookups")
    print(f"Open access: {n_oa} of {len(records)} works; status still unknown: {still}")
    print("Updated", path, "and merge_summary.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
