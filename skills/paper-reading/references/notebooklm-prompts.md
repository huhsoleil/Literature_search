# NotebookLM prompts

NotebookLM (https://notebooklm.google) answers only from the sources you upload and links each statement to its source. Use it when there are several papers, or when the reader wants audio overviews, mind maps, flashcards, or quizzes.

## Setup

1. New notebook → add sources: upload PDFs, or paste PubMed Central or other open-access URLs as website sources.
2. Rename the notebook after the question.
3. Click the citation numbers in every answer to check the original text.

## Chat prompts

Evidence table:

```
For each paper, make a table of study design, country, number of participants, interventions compared, primary outcome, and main result with 95% CI. Cite the source for each cell.
```

Agreement and disagreement:

```
Do the papers agree on the effect of <intervention> compared with <comparison>? If not, explain whether the populations, doses, outcome definitions, or designs differ.
```

Guided reading for students:

```
Explain the largest randomized trial to a medical student who is reading a paper for the first time, following Introduction, Methods, Results, and Discussion. End with three questions about methodological weaknesses that I should check myself.
```

Statistics:

```
Explain the effect measures used in these papers (for example risk ratio, hazard ratio, confidence interval) using the actual numbers reported.
```

## Studio: custom report

```
Write a one-page evidence summary for medical students in Korean.
Sections: 1) clinical question 2) evidence table 3) conclusion 4) limitations of the evidence 5) considerations for clinical application 6) references.
```

## Studio: other outputs

- Mind map: overview of concepts across papers
- Flashcards and quiz: self-study before examinations
- Audio overview: listening summary; check facts against the text
