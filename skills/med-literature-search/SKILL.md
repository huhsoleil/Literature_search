---
name: med-literature-search
description: Turns a clinical or research question into PICO, builds search strategies, and searches PubMed, Crossref, and OpenAlex through their public APIs, then merges and de-duplicates the results by DOI and writes a cited summary report. Use when the user asks to find papers, run a literature search, list studies on a topic, check publication trends, or collect open-access articles for reading. 임상 질문으로 PubMed·Crossref·OpenAlex 문헌을 검색하고 통합 보고서를 만든다.
license: CC0-1.0
metadata:
  author: Sun Huh (huhsoleil)
  version: "1.0.0"
---

# Literature search (문헌검색)

Searches three bibliographic databases with bundled Python scripts and produces a reproducible, verifiable result set. Every bibliographic fact in the output must come from an API response, never from memory.

## Requirements

- Python 3.9 or later. If the project uses uv, run scripts with `uv run python`; otherwise `python` (or `python3`).
- The scripts use only the Python standard library. The optional year plot uses matplotlib (`uv run --with matplotlib python ...`).
- OpenAlex requires a free API key (since February 2026). Read it from the environment variable `OPENALEX_API_KEY` or a `.env` file in the project root. Never print, log, or write the key anywhere else.
- PubMed and Crossref need no key. Pass the user's e-mail with `--email`; ask for it once if unknown.

In the commands below, `<skill-dir>` is the folder that contains this SKILL.md (for example `.agents/skills/med-literature-search`).

## Workflow

### Step 1. Frame the question

Restate the user's question as a PICO table (Population, Intervention or exposure, Comparison, Outcome). For questions that are not about interventions, use PECO or a simple concept list. Show the table and wait for confirmation before searching.

### Step 2. Build search strategies

Read `references/search-strategy.md`, then write:

- A PubMed query: synonyms within a concept joined with OR, concepts joined with AND, MeSH terms plus free-text `[tiab]` terms, and filters only if the user asked for them.
- A short keyword query (3 to 6 English words) for Crossref and OpenAlex.

Present the queries in a table with a one-line explanation of each part, and get confirmation. Pick a short English slug for the topic (for example `scrub-typhus-azithro`); all outputs go to `results/<slug>/` so earlier searches are never overwritten.

### Step 3. Run the searches

```bash
python <skill-dir>/scripts/search_pubmed.py --query "<pubmed query>" --email <e-mail> --max 200 --out results/<slug>/pubmed.csv
python <skill-dir>/scripts/search_crossref.py --query "<keywords>" --email <e-mail> --rows 100 --out results/<slug>/crossref.csv
python <skill-dir>/scripts/search_openalex.py --query "<keywords>" --per-page 100 --out results/<slug>/openalex.csv
```

Each script writes the CSV plus a `*_meta.json` file recording the database, query, search date, and total hit count. If a script fails, report the full error message; do not substitute results from memory. If OpenAlex has no key, run the other two and tell the user how to obtain a key (`references/databases.md`).

### Step 4. Merge and de-duplicate

```bash
python <skill-dir>/scripts/merge_results.py --dir results/<slug> --plot
```

This writes `merged.csv` (one row per unique work, with the databases that found it), `merge_summary.md` (counts, overlap, top-cited works, open-access list), and `by_year.png` when matplotlib is available.

Then fill in open-access status for every work. The searches only return OA status for works that OpenAlex itself ranked, so most PubMed- and Crossref-only works start blank:

```bash
python <skill-dir>/scripts/enrich_oa.py --dir results/<slug> --email <e-mail>
```

It finds PubMed Central copies with the NCBI PMC ID Converter (pass `--email`), marks them as free full text, looks the rest up in OpenAlex by DOI or PMID, updates `merged.csv`, and rebuilds `merge_summary.md`. Report how many works remain with unknown status.

### Step 5. Report

Write `docs/<slug>_summary.md` using `references/report-template.md`. Copy numbers, titles, DOIs, and PMIDs exactly from the CSV and meta files. Add a short narrative: what the evidence base looks like (volume, trend, study types visible from titles and publication types), not conclusions about effectiveness.

### Step 6. Hand off to reading

List every open-access work in `merged.csv` that matches the PICO (check titles and `pub_types`), with its OA URL, as candidates for full-text reading. Give the total number of relevant OA works; if you show only a subset, say how many there are and what criterion you used (for example "randomized trials and systematic reviews comparing I and C"). If the `med-paper-reading` skill is available, suggest it for appraising selected papers; otherwise suggest uploading the PDFs to NotebookLM.

## Rules

- Never invent or "complete" a citation. If a field is missing in the API response, leave it blank.
- Always report database, query, date, and hit count for each search.
- Respect rate limits: the scripts pause between requests; do not run them in parallel loops.
- Do not send patient-identifiable information in queries.
- If a search returns 0 hits, propose a broader query and stop for confirmation.
- When the user asks for a systematic review search, say that this skill gives a scoping-level search and that a full systematic search also needs Embase, CENTRAL, and a librarian-reviewed strategy (PRISMA-S).

## References

- `references/search-strategy.md`: PICO, MeSH, Boolean logic, field tags, filters
- `references/databases.md`: API endpoints, fields, limits, keys
- `references/report-template.md`: output report format
- `references/example-scrub-typhus.md`: worked example from the Kangwon National University seminar (December 2026)
