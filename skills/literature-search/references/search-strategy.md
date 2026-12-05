# Search strategy guide

## 1. From question to concepts

| Framework | Use for | Elements |
| --- | --- | --- |
| PICO | Interventions, treatment comparisons | Population, Intervention, Comparison, Outcome |
| PECO | Exposures, risk factors | Population, Exposure, Comparison, Outcome |
| PIRD | Diagnostic accuracy | Population, Index test, Reference standard, Diagnosis |
| PCC | Scoping questions | Population, Concept, Context |

Usually only two or three elements become search concepts (often P and I). Outcomes are rarely searched because abstracts describe them inconsistently.

## 2. Synonyms per concept

For each concept, collect:

- the MeSH heading (check it exists at https://www.ncbi.nlm.nih.gov/mesh)
- free-text synonyms, spelling variants, abbreviations, organism names, drug generic names
- truncation with `*` only where it does not explode (for example `azithromycin*` is unnecessary; `random*` is common)

## 3. Boolean structure

```
(concept A: MeSH OR synonym1 OR synonym2)
AND
(concept B: MeSH OR synonym1 OR synonym2)
```

- OR inside a concept widens; AND between concepts narrows.
- Use parentheses around every OR group.
- Put phrases in double quotes.

## 4. PubMed field tags

| Tag | Meaning |
| --- | --- |
| `[MeSH]` or `[mh]` | MeSH heading, includes narrower terms |
| `[majr]` | MeSH as a major topic |
| `[tiab]` | Title or abstract words |
| `[ti]` | Title only |
| `[pt]` | Publication type, e.g. `randomized controlled trial[pt]` |
| `[dp]` | Date of publication, e.g. `2015:2026[dp]` |
| `[la]` | Language, e.g. `english[la]` |

Always combine `[MeSH]` and `[tiab]`: recent articles are not yet MeSH-indexed.

## 5. Optional filters (apply only when asked)

- RCTs (simplified sensitive filter adapted from the Cochrane Highly Sensitive Search Strategy; use the full Cochrane version for systematic reviews):
  `(randomized controlled trial[pt] OR controlled clinical trial[pt] OR randomized[tiab] OR placebo[tiab] OR randomly[tiab] OR trial[ti])`
- Systematic reviews: `systematic[sb]`
- Humans only: `NOT (animals[mh] NOT humans[mh])`
- Korea: `(Korea[mh] OR Korea*[tiab] OR Korean*[tiab])`

## 6. Keyword queries for Crossref and OpenAlex

These databases do not support MeSH or field tags. Use 3 to 6 English keywords in order of importance (for example `scrub typhus azithromycin doxycycline`). Results are ranked by relevance, so the total hit count includes loosely related works; judge relevance from the top-ranked records only.

- `search_crossref.py` keeps journal articles only by default (`--type journal-article`); without it, datasets, grants, and reference entries are mixed in. Use `--type ""` for all types.
- `search_openalex.py` searches titles and abstracts by default. OpenAlex's plain `search=` also matches full text and inflated a test query from 239 to 1,279 hits (December 2026); add `--fulltext` only when that is wanted.
- OpenAlex accepts extra filters with `--filter`, for example `publication_year:>2014`, `type:article`, `is_oa:true`, separated by commas.

## 7. Checking the strategy

- Paste the PubMed query into https://pubmed.ncbi.nlm.nih.gov/ and compare the count with the script output.
- Read the `query_translation` in `pubmed_meta.json` to see how PubMed mapped the terms.
- Check that 2 or 3 known key papers are retrieved; if not, add the missing synonyms.
- Too many hits (> 1,000): add a concept or a filter. Too few (< 20): drop the least essential concept or add synonyms.
