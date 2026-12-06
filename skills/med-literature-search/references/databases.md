# Databases and APIs

| | PubMed | Crossref | OpenAlex |
| --- | --- | --- | --- |
| Coverage | Biomedical and life sciences (MEDLINE, PMC, preprints) | All works with a Crossref DOI, all disciplines | Open catalog of scholarly works, all disciplines |
| Strength | MeSH, publication types, precise Boolean search | DOI metadata, citation counts from Crossref members | Citation counts, open-access status and links, topics |
| Endpoint | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi`, `esummary.fcgi` | `https://api.crossref.org/works` | `https://api.openalex.org/works` |
| Key | Not required; optional `NCBI_API_KEY` raises the limit | Not required | Required (free) since 13 February 2026 |
| Rate limit | 3 requests/s without key, 10/s with key | Polite pool when `mailto` is sent | Free key gives a daily usage budget |
| Identify yourself | `tool` and `email` parameters | `mailto` parameter and User-Agent | `api_key` parameter |

## Getting keys

- OpenAlex: create an account at https://openalex.org, copy the key from https://openalex.org/settings/api, and put `OPENALEX_API_KEY=<key>` in a `.env` file in the project root. Add `.env` to `.gitignore`.
- NCBI (optional): sign in at https://account.ncbi.nlm.nih.gov/settings/ and create an API key; set `NCBI_API_KEY`.

## Fields saved by the scripts

| Column | PubMed | Crossref | OpenAlex |
| --- | --- | --- | --- |
| doi | articleids (doi) | DOI | doi |
| pmid | uid | — | ids.pmid |
| title | title | title | display_name |
| first_author | authors[0] | author[0] | — |
| journal | fulljournalname | container-title | primary_location.source |
| year | pubdate | published / issued | publication_year |
| type | pubtype | type | type |
| cited_by | — | is-referenced-by-count | cited_by_count |
| is_oa, oa_url | — | — | open_access |

Citation counts differ between Crossref and OpenAlex because they index different citing sources. Report which source a count comes from.

## Documentation

- NCBI E-utilities: https://www.ncbi.nlm.nih.gov/books/NBK25501/
- Crossref REST API: https://api.crossref.org/swagger-ui/index.html
- OpenAlex API: https://developers.openalex.org/
