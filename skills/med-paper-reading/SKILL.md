---
name: med-paper-reading
description: Guides structured reading and critical appraisal of research papers (PDF, text, DOI, or PMID). Identifies the study design, picks the matching reporting guideline (CONSORT, STROBE, PRISMA, STARD, TRIPOD+AI, CARE), extracts PICO and key results into an evidence table, lists methodological weaknesses as questions, and writes a one-page reading report with page-anchored quotes. Use when the user asks to read, summarize, appraise, compare, or explain papers, journal-club preparation, or building an evidence table. 논문을 구조적으로 읽고 비판적으로 평가해 요약 보고서를 만든다.
license: CC0-1.0
metadata:
  author: Sun Huh (huhsoleil)
  version: "1.0.0"
---

# Paper reading (논문 읽기)

Helps a reader, often a medical student, understand and appraise papers without replacing their judgment. Every statement about a paper must be traceable to a page or section of that paper.

## Inputs

- PDF files in the project (for example `papers/*.pdf`)
- Plain text or pasted abstracts
- DOIs or PMIDs: check open access first (see "Open-access check" below), then fetch the open-access full text or, failing that, the abstract. If only the abstract is available, say so and limit the appraisal to it.

### Open-access check

Before asking for or downloading a full text, determine whether it is legally free to read:

1. If the `med-literature-search` skill was run, read `is_oa`, `oa_url`, and `pmcid` from `results/<slug>/merged.csv` (run its `enrich_oa.py` first if `is_oa` is blank).
2. Otherwise run:

```bash
python <skill-dir>/scripts/check_oa.py <DOI or PMID> [<DOI or PMID> ...]
```

It reports PubMed Central availability and OpenAlex open-access status and URL for each identifier (OpenAlex needs `OPENALEX_API_KEY` in `.env`).

3. Report for each paper: open access (with the URL) or not open access. For papers that are not open access, use the abstract, or ask the user to supply the PDF through their library. Never use or suggest unauthorized copies (for example shadow libraries).

To read a PDF, extract its text with page markers:

```bash
uv run <skill-dir>/scripts/extract_pdf_text.py papers/paper1.pdf
```

The script declares its own dependency (pypdf), so `uv run` installs it automatically. Without uv: `pip install pypdf` then `python <skill-dir>/scripts/extract_pdf_text.py ...`. It writes `papers/paper1.txt` with `[page N]` markers. `<skill-dir>` is the folder that contains this SKILL.md.

## Workflow

### Step 1. Orient (first pass, 5 minutes)

Read title, abstract, figures, tables, and conclusion. Report:

- the research question in one sentence
- the study design (see `references/appraisal-by-design.md`)
- the matching reporting guideline (`references/reporting-guidelines.md`)

### Step 2. Structured summary (second pass)

Fill the summary table in `references/reading-report-template.md`: PICO or PECO, setting, sample size, follow-up, primary outcome with effect size and 95% CI, key secondary outcomes, funding and conflicts of interest. Quote numbers exactly and give the page, for example "(p. 4, Table 2)".

### Step 3. Critical appraisal (third pass)

Use the design-specific questions in `references/appraisal-by-design.md`. Present weaknesses as questions the reader should check ("Was allocation concealed? The methods on p. 3 do not say."), not as verdicts. Separate what the authors state from what you infer.

### Step 4. Explain for the reader

Adjust to the reader's level. For students, explain the IMRaD structure, unfamiliar statistics (for example hazard ratio, NNT, confidence interval), and why the design answers or does not answer the question. Offer 3 self-check questions.

### Step 5. Compare papers (when there are several)

Build an evidence table (one row per paper) and describe where results agree or differ and why (population, dose, outcome definitions, design, risk of bias). Do not pool numbers into a meta-analysis unless the user asks and the data allow it.

### Step 6. Report

Write `docs/reading_<slug>.md` from `references/reading-report-template.md`. For a larger set of papers, or for audio summaries, flashcards, and quizzes, suggest NotebookLM with the prompts in `references/notebooklm-prompts.md`.

## Rules

- Do not state a result, number, or quote that is not in the paper. If the text is missing or unreadable (scanned PDF), say so.
- Mark every claim with its page or section.
- Keep the appraisal educational. Do not give treatment recommendations for an individual patient.
- Do not upload papers containing identifiable patient data to external services.
- Respect copyright: summarize and quote briefly; do not reproduce full sections.
- State the access status (open access, PubMed Central, abstract only) of every paper in the report.

## References

- `references/appraisal-by-design.md`: design identification and appraisal questions
- `references/reporting-guidelines.md`: design-to-guideline map with links
- `references/reading-report-template.md`: one-page report and evidence table
- `references/notebooklm-prompts.md`: prompts for NotebookLM chat and reports
- `references/example-scrub-typhus.md`: worked example from the Kangwon National University seminar
