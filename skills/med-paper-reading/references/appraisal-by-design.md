# Study design and appraisal questions

## Identify the design

1. Did the investigators assign the exposure or intervention?
   - Yes, randomly → randomized controlled trial (RCT)
   - Yes, not randomly → non-randomized trial or quasi-experiment
2. No assignment (observational):
   - Groups defined by exposure, followed forward → cohort study
   - Groups defined by outcome (cases vs controls) → case-control study
   - Exposure and outcome measured at one time → cross-sectional study
   - One or a few patients described → case report or case series
3. Compares a test against a reference standard → diagnostic accuracy study
4. Builds or validates a model that predicts risk → prediction model study
5. Combines previous studies with a stated search → systematic review, with or without meta-analysis

## Questions for every paper

- Is the research question clear and clinically important?
- Who was studied, where, and when? Would the results apply to my patients?
- What is the primary outcome, and was it pre-specified (protocol or registration number)?
- How large is the effect, and how precise (95% CI), not just the P value?
- Who funded the study, and are there conflicts of interest?

## RCT

- Random sequence generation and allocation concealment
- Blinding of participants, clinicians, and outcome assessors
- Baseline balance between groups
- Loss to follow-up; intention-to-treat analysis
- Sample size calculation and whether the trial was powered for the primary outcome
- Non-inferiority trials: is the margin justified, and was per-protocol analysis also reported?
- Tool: Cochrane Risk of Bias 2 (RoB 2)

## Cohort and case-control

- Selection of participants; comparability of groups
- Measurement of exposure and outcome (same method in both groups?)
- Confounders identified and adjusted for
- Follow-up length and completeness (cohort); recall bias (case-control)
- Tools: Newcastle-Ottawa Scale, ROBINS-I (for non-randomized interventions), ROBINS-E (exposures)

## Cross-sectional

- Sampling frame and response rate
- Validity of questionnaires or measurements
- Cannot establish temporal order: avoid causal language

## Diagnostic accuracy

- Spectrum of patients similar to practice
- Reference standard adequate and applied to all
- Index test interpreted blind to the reference standard
- Sensitivity, specificity, predictive values with 95% CI; prevalence in the sample
- Tool: QUADAS-2

## Prediction model (including AI)

- Data source, outcome definition, predictors available at prediction time
- Events per variable, missing data handling
- Internal validation (bootstrap or cross-validation) and external validation
- Discrimination (C statistic) and calibration (plot, slope)
- Tool: PROBAST (PROBAST+AI)

## Systematic review and meta-analysis

- Protocol registration (PROSPERO)
- Comprehensive search (multiple databases, dates, strategy reported)
- Duplicate screening and extraction; risk-of-bias assessment
- Heterogeneity (I²) and whether pooling was appropriate
- Certainty of evidence (GRADE)
- Tool: AMSTAR 2

## Statistics to explain to students

| Term | Plain meaning |
| --- | --- |
| Relative risk (RR) | Risk in exposed ÷ risk in unexposed |
| Odds ratio (OR) | Odds in one group ÷ odds in the other; close to RR when the outcome is rare |
| Hazard ratio (HR) | Relative rate of the event over time |
| Absolute risk reduction (ARR) | Risk difference between groups |
| Number needed to treat (NNT) | 1 ÷ ARR: patients treated to prevent one event |
| 95% confidence interval | Range of effect sizes compatible with the data |
| Non-inferiority margin | Largest loss of effect the investigators accept |
