#!/usr/bin/env python3
"""Check whether papers are open access, by DOI, PMID, or PMCID.

Uses the NCBI PMC ID Converter (no key) to find PubMed Central copies and,
when OPENALEX_API_KEY is set (environment or .env), OpenAlex for open-access
status and the best free URL. Standard library only.

Example:
    python check_oa.py 10.1056/NEJMoa2208449 17638700 --out papers/access.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

IDCONV = "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/"
OPENALEX = "https://api.openalex.org/works"
UA = {"User-Agent": "med-paper-reading-skill/1.0"}
FIELDS = ["input", "doi", "pmid", "pmcid", "is_oa", "oa_status", "oa_url", "access"]


def get_json(url: str, params: dict) -> dict:
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    return {}


def load_key() -> str:
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if not key and os.path.exists(".env"):
        with open(".env", encoding="utf-8") as fh:
            for line in fh:
                if line.strip().startswith("OPENALEX_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def norm_doi(x: str) -> str:
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", x.strip(), flags=re.I).lower()


def classify(x: str) -> tuple[str, str]:
    x = x.strip()
    if re.fullmatch(r"(?i)pmc\d+", x):
        return "pmcid", x.upper()
    if x.isdigit():
        return "pmid", x
    return "doi", norm_doi(x)


def idconv(kind: str, ids: list[str], email: str) -> dict[str, dict]:
    """PMC ID Converter; one identifier type per request. Returns {requested-id: record}."""
    out: dict[str, dict] = {}
    for i in range(0, len(ids), 200):
        data = get_json(IDCONV, {"ids": ",".join(ids[i:i + 200]), "idtype": kind,
                                 "format": "json", "tool": "med-paper-reading-skill",
                                 "email": email})
        for rec in data.get("records", []):
            out[str(rec.get("requested-id", "")).lower()] = rec
        time.sleep(0.4)
    return out


def openalex(kind: str, values: list[str], key: str) -> dict[str, dict]:
    found = {}
    for i in range(0, len(values), 50):
        chunk = values[i:i + 50]
        data = get_json(OPENALEX, {"filter": f"{kind}:" + "|".join(chunk), "per_page": 50,
                                   "api_key": key, "select": "doi,ids,open_access"})
        for w in data.get("results", []):
            if kind == "doi":
                found[norm_doi(w.get("doi") or "")] = w
            else:
                pm = ((w.get("ids") or {}).get("pmid") or "").rstrip("/").rsplit("/", 1)[-1]
                found[pm] = w
        time.sleep(0.2)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ids", nargs="+", help="DOIs, PMIDs, or PMCIDs")
    ap.add_argument("--email", default="anonymous@example.com",
                    help="contact e-mail for NCBI (must be a valid address format)")
    ap.add_argument("--out", help="optional CSV output path")
    args = ap.parse_args()

    rows = []
    for raw in args.ids:
        kind, value = classify(raw)
        rows.append({"input": raw, "doi": value if kind == "doi" else "",
                     "pmid": value if kind == "pmid" else "",
                     "pmcid": value if kind == "pmcid" else "",
                     "is_oa": "", "oa_status": "", "oa_url": "", "access": ""})

    # PubMed Central copies (also fills missing DOI/PMID)
    for kind in ("doi", "pmid", "pmcid"):
        wanted = [r[kind] for r in rows if r[kind] and r["input"] and classify(r["input"])[0] == kind]
        if not wanted:
            continue
        found = idconv(kind, wanted, args.email)
        for r in rows:
            rec = found.get(r[kind].lower()) if r[kind] else None
            if not rec or rec.get("status") == "error":
                continue
            r["doi"] = r["doi"] or norm_doi(str(rec.get("doi", "")))
            r["pmid"] = r["pmid"] or str(rec.get("pmid", "") or "")
            r["pmcid"] = r["pmcid"] or rec.get("pmcid", "")

    key = load_key()
    if key:
        by_doi = openalex("doi", sorted({r["doi"] for r in rows if r["doi"]}), key)
        by_pmid = openalex("pmid", sorted({r["pmid"] for r in rows if not r["doi"] and r["pmid"]}), key)
        for r in rows:
            w = by_doi.get(r["doi"]) if r["doi"] else by_pmid.get(r["pmid"])
            if w:
                oa = w.get("open_access") or {}
                r["is_oa"] = oa.get("is_oa", "")
                r["oa_status"] = oa.get("oa_status", "")
                r["oa_url"] = oa.get("oa_url") or ""
    else:
        print("Note: OPENALEX_API_KEY not set; only PubMed Central was checked.", file=sys.stderr)

    for r in rows:
        if r["pmcid"]:
            r["is_oa"] = True
            r["oa_url"] = r["oa_url"] or f"https://pmc.ncbi.nlm.nih.gov/articles/{r['pmcid']}/"
            r["access"] = "PubMed Central"
        elif r["is_oa"] is True:
            r["access"] = "open access"
        elif r["is_oa"] is False:
            r["access"] = "not open access (use abstract or library copy)"
        else:
            r["access"] = "unknown"
        print(f"{r['input']}: {r['access']}" + (f" -> {r['oa_url']}" if r["oa_url"] else ""))

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print("Saved", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
