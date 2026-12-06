# Worked example: scrub typhus treatment

Used in the seminar "AI-assisted literature search and paper reading" for medical students at Kangwon National University (7 December 2026). Scrub typhus is common in Gangwon Province, Korea.

## Question

"In patients with scrub typhus, does azithromycin differ from doxycycline in time to defervescence, treatment failure, and adverse events?"

| PICO | Content |
| --- | --- |
| P | Patients with scrub typhus (*Orientia tsutsugamushi* infection) |
| I | Azithromycin |
| C | Doxycycline |
| O | Time to defervescence, treatment failure, adverse events |

## Queries

PubMed:

```
("Scrub Typhus"[MeSH] OR "scrub typhus"[tiab] OR "Orientia tsutsugamushi"[tiab] OR tsutsugamushi[tiab])
AND (azithromycin[tiab] OR "Azithromycin"[MeSH] OR doxycycline[tiab] OR "Doxycycline"[MeSH])
```

RCT-restricted version: add `AND (randomized controlled trial[pt] OR randomized[tiab] OR randomly[tiab] OR trial[ti])`.

Crossref and OpenAlex: `scrub typhus azithromycin doxycycline`

## Commands (run from the project root)

```bash
python .agents/skills/med-literature-search/scripts/search_pubmed.py --query '<PubMed query>' --email you@example.com --out results/scrub-typhus/pubmed.csv
python .agents/skills/med-literature-search/scripts/search_crossref.py --query "scrub typhus azithromycin doxycycline" --email you@example.com --out results/scrub-typhus/crossref.csv
python .agents/skills/med-literature-search/scripts/search_openalex.py --query "scrub typhus azithromycin doxycycline" --out results/scrub-typhus/openalex.csv
python .agents/skills/med-literature-search/scripts/merge_results.py --dir results/scrub-typhus --plot
python .agents/skills/med-literature-search/scripts/enrich_oa.py --dir results/scrub-typhus --email you@example.com
```

On Windows PowerShell, wrap the PubMed query in single quotes so the inner double quotes are kept.

## Second exercise

Apply the same workflow to a new question without rewriting the prompt:

"What is the case fatality rate of severe fever with thrombocytopenia syndrome (SFTS) in Korea, and what predicts death?" (PECO; P = SFTS patients in Korea, E = clinical and laboratory factors, O = death)

## Points students should check

1. Do the MeSH headings exist?
2. Does the PubMed count in the browser match the script output?
3. Open three DOI links: does the title match?
4. Why do the three databases return different numbers?

## Reference results (live API check, 5 December 2026)

Numbers will grow over time; use them only to judge whether a run looks plausible.

| Database | Setting | Total hits |
| --- | --- | --- |
| PubMed | query above, no filters | 534 |
| Crossref | `scrub typhus azithromycin doxycycline`, journal articles | 21,806 (relevance-ranked; most are loose matches) |
| OpenAlex | same keywords, title and abstract | 239 |

Top 200 PubMed + top 100 Crossref + top 100 OpenAlex records gave 310 unique DOIs; 11 DOIs were found in all three. Of the 200 PubMed records, 13 had no DOI and are matched by title. Randomized trials retrieved by PubMed included:

- Varghese GM, et al. Intravenous doxycycline, azithromycin, or both for severe scrub typhus. N Engl J Med. 2023. doi:10.1056/NEJMoa2208449
- Phimda K, et al. Doxycycline versus azithromycin for treatment of leptospirosis and scrub typhus. Antimicrob Agents Chemother. 2007. doi:10.1128/AAC.00508-07
- Kabir KI, et al. Oral azithromycin versus doxycycline in the treatment of children with uncomplicated scrub typhus: a randomized controlled trial. Pediatr Infect Dis J. 2022. doi:10.1097/INF.0000000000003372
- Sharma A, et al. Open-labeled randomized controlled trial on efficacy of azithromycin versus doxycycline in pediatric scrub typhus. Pediatr Infect Dis J. 2023. doi:10.1097/INF.0000000000004104
