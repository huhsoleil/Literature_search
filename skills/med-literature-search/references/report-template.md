# Report template: docs/<slug>_summary.md

Write in the user's language (Korean by default for Korean users). Keep titles, journal names, and author names in the original language.

```markdown
# <Topic> literature search

- Search date: YYYY-MM-DD
- Question (PICO): P = ..., I = ..., C = ..., O = ...

## 1. Search strategies

| Database | Query | Total hits | Retrieved |
| --- | --- | --- | --- |
| PubMed | ... | ... | ... |
| Crossref | ... | ... | ... |
| OpenAlex | ... | ... | ... |

Unique works after de-duplication by DOI: N

## 2. Publication trend

![Works per year](../results/<slug>/by_year.png)

One or two sentences describing the trend.

## 3. Key works

| Year | First author | Title | Journal | Cited by (source) | DOI | OA |
| --- | --- | --- | --- | --- | --- | --- |

## 4. Open-access works for reading

- Title, journal, year, OA link

## 5. Notes and limitations

- Keyword-ranked databases (Crossref, OpenAlex) include loosely related works.
- This is not a systematic search (no Embase, CENTRAL, grey literature, or peer-reviewed strategy).
- Every record was retrieved from the APIs on the search date; verify DOIs before citing.
```
