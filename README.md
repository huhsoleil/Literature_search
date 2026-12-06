# Medical_literature_search_reading

[![skills.sh](https://skills.sh/b/huhsoleil/medical_literature_search_reading)](https://skills.sh/huhsoleil/medical_literature_search_reading)

**Medical literature search and reading with AI agents**

Agent Skills for AI-assisted literature search and paper reading, written for medical students and clinicians. Compatible with Antigravity, Claude Code, Codex, Cursor, Gemini CLI, and other agents that read `SKILL.md`.

AI를 활용해 문헌을 검색하고 논문을 읽는 방법을 익히기 위한 Agent Skill 모음입니다. 강원대학교 의과대학 세미나 "AI 활용 문헌검색 및 논문 읽기"(2026년 12월 7일)의 실습 내용을 바탕으로 만들었습니다.

## Skills

| Skill | What it does |
| --- | --- |
| [`med-literature-search`](skills/med-literature-search/SKILL.md) | 임상 질문을 PICO로 정리하고 PubMed·Crossref·OpenAlex API로 검색한 뒤 DOI 기준으로 통합해 보고서를 만듭니다. |
| [`med-paper-reading`](skills/med-paper-reading/SKILL.md) | 논문(PDF·텍스트·DOI·PMID)의 연구 설계와 보고지침을 확인하고, 요약표·비판적 평가 질문·근거표·읽기 보고서를 만듭니다. NotebookLM 프롬프트를 포함합니다. |

## Open-access check

Both skills check whether each paper can be read legally for free before any full text is used.

- `med-literature-search`: after merging, `enrich_oa.py` fills `is_oa`, `oa_url`, and `pmcid` for every work, using the NCBI PMC ID Converter and OpenAlex lookups by DOI or PMID. The report lists all relevant open-access works.
- `med-paper-reading`: `check_oa.py <DOI|PMID|PMCID ...>` reports PubMed Central availability and open-access status for each paper. Papers that are not open access are read from the abstract or a library copy supplied by the user.

## Install

Requires Node.js 22.20 or later for the installer (`npx`). Copy only the command you need; each box holds one command.

**Both skills, current project** (Antigravity, installed in `.agents/skills/`)

```bash
npx skills add huhsoleil/Medical_literature_search_reading -a antigravity
```

**`med-literature-search` only**

```bash
npx skills add huhsoleil/Medical_literature_search_reading --skill med-literature-search -a antigravity
```

**`med-paper-reading` only**

```bash
npx skills add huhsoleil/Medical_literature_search_reading --skill med-paper-reading -a antigravity
```

**All projects (global install)**

```bash
npx skills add huhsoleil/Medical_literature_search_reading -a antigravity -g
```

**List the skills without installing**

```bash
npx skills add huhsoleil/Medical_literature_search_reading -l
```

For another agent, replace `antigravity` after `-a` with that agent's name (for example, `claude-code`, `codex`, `cursor`, or `gemini-cli`).

## Requirements for running the skills

- Python 3.9 or later, or [uv](https://docs.astral.sh/uv/) (recommended; `uv run` installs script dependencies automatically)
- OpenAlex API key (free, required since February 2026): https://openalex.org/settings/api. Save it as `OPENALEX_API_KEY=<key>` in a `.env` file in the project root and add `.env` to `.gitignore`.
- PubMed and Crossref need no key; the scripts send your e-mail as NCBI and Crossref request.

## Example prompts

```text
쯔쯔가무시병 환자에서 azithromycin과 doxycycline의 해열 시간, 치료 실패, 부작용을 비교한 문헌을 찾아줘.
```

```text
papers/ 폴더의 논문을 med-paper-reading skill로 읽고 근거표와 타당성 질문 3개를 페이지 번호와 함께 정리해줘.
```

## Structure

```text
skills/
├─ med-literature-search/
│  ├─ SKILL.md
│  ├─ scripts/        search_pubmed.py, search_crossref.py, search_openalex.py, merge_results.py, enrich_oa.py
│  └─ references/     search-strategy.md, databases.md, report-template.md, example-scrub-typhus.md
└─ med-paper-reading/
   ├─ SKILL.md
   ├─ scripts/        check_oa.py, extract_pdf_text.py
   └─ references/     appraisal-by-design.md, reporting-guidelines.md, reading-report-template.md,
                      notebooklm-prompts.md, example-scrub-typhus.md
```

## Cautions

- Verify every DOI and PMID before citing. The skills forbid invented citations, but the reader is responsible for checking.
- Do not enter identifiable patient information.
- The literature search is scoping-level, not a systematic review search.

## Author and license

Sun Huh, Hallym University College of Medicine. Released under [CC0 1.0](LICENSE).
