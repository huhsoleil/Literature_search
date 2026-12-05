#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib"]
# ///
"""Merge pubmed.csv, crossref.csv and openalex.csv in one folder by DOI.

Writes merged.csv, merge_summary.md and (with --plot and matplotlib) by_year.png.
Example:
    python merge_results.py --dir results/scrub --plot
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys

SOURCES = [("PubMed", "pubmed.csv"), ("Crossref", "crossref.csv"), ("OpenAlex", "openalex.csv")]
FIELDS = ["doi", "pmid", "pmcid", "title", "first_author", "journal", "year", "type", "pub_types",
          "cited_by_crossref", "cited_by_openalex", "is_oa", "oa_url", "found_in"]


def norm_doi(doi: str) -> str:
    doi = (doi or "").strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi)


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (title or "").lower())[:120]


def read_csv(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def merge(folder: str) -> tuple[list[dict], dict]:
    merged: dict[str, dict] = {}
    title_index: dict[str, str] = {}
    counts = {}
    for name, fname in SOURCES:
        path = os.path.join(folder, fname)
        if not os.path.exists(path):
            continue
        rows = read_csv(path)
        counts[name] = len(rows)
        for r in rows:
            doi, tkey = norm_doi(r.get("doi", "")), norm_title(r.get("title", ""))
            if not doi and not tkey:
                continue
            if doi:
                key = doi
                prior = title_index.get(tkey) if tkey else None
                if prior and prior.startswith("title:") and doi not in merged:
                    merged[doi] = merged.pop(prior)  # earlier copy lacked a DOI
                    title_index[tkey] = doi
            else:
                key = title_index.get(tkey, f"title:{tkey}")
            rec = merged.setdefault(key, {**{f: "" for f in FIELDS}, "found_in": []})
            for f in FIELDS[:-1]:
                if not rec[f] and r.get(f, "") not in ("", None):
                    rec[f] = r[f]
            if r.get("cited_by", "") not in ("", None) and name in ("Crossref", "OpenAlex"):
                rec[f"cited_by_{name.lower()}"] = r["cited_by"]
            if doi:
                rec["doi"] = doi
            if name not in rec["found_in"]:
                rec["found_in"].append(name)
            if tkey:
                title_index.setdefault(tkey, key)
    records = list(merged.values())
    for rec in records:
        rec["found_in"] = "; ".join(rec["found_in"])
    return records, counts


def _int(v) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return -1


def _cites(r: dict) -> int:
    return max(_int(r["cited_by_crossref"]), _int(r["cited_by_openalex"]))


def write_summary(folder: str, records: list[dict], counts: dict) -> str:
    metas = []
    for name, fname in SOURCES:
        mpath = os.path.join(folder, fname.replace(".csv", "_meta.json"))
        if os.path.exists(mpath):
            with open(mpath, encoding="utf-8") as fh:
                metas.append(json.load(fh))
    overlap = collections.Counter(r["found_in"] for r in records)
    lines = ["# Merge summary", "", "## Searches", "",
             "| Database | Query | Date | Total hits | Retrieved |", "| --- | --- | --- | --- | --- |"]
    for m in metas:
        q = str(m.get("query", "")).replace("|", "\\|")
        lines.append(f"| {m['database']} | {q} | {m['search_date']} | {m['total_hits']} | {m['retrieved']} |")
    lines += ["", f"Unique works after de-duplication: **{len(records)}**", "",
              "## Overlap", "", "| Found in | Works |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in overlap.most_common()]
    top = sorted(records, key=_cites, reverse=True)[:10]
    lines += ["", "## Top 10 by citations", "",
              "Citation counts differ by source; both are shown.", "",
              "| Year | First author | Title | Journal | Cited by (Crossref) | Cited by (OpenAlex) | DOI |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in top:
        doi = f"[{r['doi']}](https://doi.org/{r['doi']})" if r["doi"] else ""
        title = r["title"].replace("|", "\\|")
        lines.append(f"| {r['year']} | {r['first_author']} | {title} | {r['journal']} | {r['cited_by_crossref']} | {r['cited_by_openalex']} | {doi} |")
    oa = [r for r in records if str(r["is_oa"]).lower() == "true"]
    lines += ["", f"## Open-access works ({len(oa)})", ""]
    for r in sorted(oa, key=lambda r: _int(r["year"]), reverse=True):
        link = r["oa_url"] or (f"https://doi.org/{r['doi']}" if r["doi"] else "")
        lines.append(f"- {r['year']}. {r['title']}. {r['journal']}. {link}")
    path = os.path.join(folder, "merge_summary.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def plot_years(folder: str, records: list[dict]) -> str | None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipped plot. Run with: "
              "uv run --with matplotlib python merge_results.py ...")
        return None
    years = collections.Counter(_int(r["year"]) for r in records if _int(r["year"]) > 1900)
    if not years:
        return None
    xs = list(range(min(years), max(years) + 1))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(xs, [years.get(x, 0) for x in xs], color="#4C72B0")
    ax.set_xlabel("Publication year")
    ax.set_ylabel("Number of works")
    ax.set_title("Works per year (merged, de-duplicated)")
    fig.tight_layout()
    path = os.path.join(folder, "by_year.png")
    fig.savefig(path, dpi=150)
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", required=True, help="folder holding the three CSV files")
    ap.add_argument("--plot", action="store_true", help="draw by_year.png (needs matplotlib)")
    args = ap.parse_args()

    records, counts = merge(args.dir)
    if not records:
        print("No input CSV files found in", args.dir, file=sys.stderr)
        return 1
    out = os.path.join(args.dir, "merged.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    summary = write_summary(args.dir, records, counts)
    print("Records per database:", ", ".join(f"{k} {v}" for k, v in counts.items()))
    print(f"Unique works: {len(records)} -> {out}")
    print("Summary:", summary)
    if args.plot:
        p = plot_years(args.dir, records)
        if p:
            print("Plot:", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
