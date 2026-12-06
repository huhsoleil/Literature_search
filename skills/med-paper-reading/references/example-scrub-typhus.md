# Worked example: reading trials on scrub typhus treatment

From the seminar "AI-assisted literature search and paper reading" for medical students at Kangwon National University (7 December 2026).

## Starting point

The `med-literature-search` skill produced `results/scrub-typhus/merged.csv` and an open-access list. Students choose 3 to 5 open-access papers comparing azithromycin and doxycycline, save the PDFs in `papers/`, and run:

```bash
uv run .agents/skills/med-paper-reading/scripts/extract_pdf_text.py papers/*.pdf
```

On Windows PowerShell, list the files one by one if `papers/*.pdf` is not expanded.

Check access first (Varghese 2023 and Phimda 2007 have PubMed Central copies; Watt 2000 does not):

```bash
python .agents/skills/med-paper-reading/scripts/check_oa.py 10.1056/NEJMoa2208449 17638700 10.1016/S0140-6736(00)02728-8 --email you@example.com
```

## Prompts students use in Antigravity

```
Use the med-paper-reading skill to read papers/<file>.txt.
I am a medical student. Explain the design, the main result with its 95% CI, and three questions about its validity, citing pages.
```

```
Read all papers in papers/ and make an evidence table comparing azithromycin and doxycycline for scrub typhus.
Explain why the results agree or differ.
```

## What a good answer contains

- Design named correctly (for example, randomized non-inferiority trial) and the guideline (CONSORT, with the non-inferiority extension)
- Primary outcome and effect size quoted with page numbers
- Questions such as: Was the non-inferiority margin justified? Were outcome assessors blinded? Did children or pregnant women differ from adults in the results?
- No numbers that are absent from the papers

## Then in NotebookLM

Upload the same PDFs and compare NotebookLM's evidence table with the agent's table. Disagreements are a good discussion topic: which one matches the original text?
