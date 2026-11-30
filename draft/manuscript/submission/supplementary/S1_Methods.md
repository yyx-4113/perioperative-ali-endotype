# S1 Methods. Post-hoc amendments

Both amendments below were made after the analyses had been completed. They are reproduced here in plain language for transparency. Neither amendment changed an estimate, threshold, region, test statistic, or correction family. The machine-readable analysis record is preserved in the archived repository.

## 1. Estimator amendment (2026-11-07)

### Reason for the amendment

The original analysis plan assumed that most plasma proteins would have fewer than one usable *cis* instrument. An instrument-count check showed that this premise was wrong: after linkage-disequilibrium clumping, the deCODE plasma pQTL data yielded 19 independent *cis* leads across eight MR-eligible proteins, with several proteins having three or more instruments. The original plan had therefore specified an estimator that did not match the observed instrument structure.

### Amended estimator contract

The primary estimator was stratified by the number of independent *cis* instruments actually available for each protein:

- one instrument: Wald ratio;
- three or more instruments: fixed-effect inverse-variance weighted (IVW) estimate;
- two instruments: exploratory only, not included in the primary inferential family.

No protein was discarded because of a low instrument count. All eight proteins are reported with their instrument count, effect estimate, standard error, 95% confidence interval, p value, and power calculation, irrespective of direction.

### Consequences for reporting

Three correction families are reported separately and are never pooled:

1. the historical 8-protein IVW family, retained for lineage;
2. the amended 7-protein primary family, which excludes the two-instrument protein PSME2;
3. a parallel strict single-lead Wald sensitivity analysis over the same seven proteins.

The MR estimates themselves were not re-run. Only the estimator designation and the composition of the primary correction family changed. HMOX1 changed direction between the IVW and strict single-lead tracks (odds ratio 0.789 versus 2.081) and had a borderline MR-Egger intercept (p = 0.053); its null result is therefore not interpreted as evidence of no causal effect.

## 2. Primary-question reformulation (2026-11-08)

### Reason for the reformulation

The originally planned question was whether cardiopulmonary bypass and one-lung ventilation constitute separable endotypes. That question could not be tested at the planned claim level for three reasons:

- no paired human CPB and OLV transcriptomes from the same patients were available;
- the two public transcriptomic arms differed in six dimensions (species, tissue, cell composition, platform, age, and timepoint);
- the directly usable ARDS genome-wide association study contained only 716 cases, which made the disease endpoint severely underpowered.

### Reformulated primary question

After all analyses had been completed, the primary question was restated as:

1. how dependent are colocalisation verdicts for plasma-protein *cis* signals on the assumed number of causal variants;
2. how should endophenotype-level evidence be graded when the ARDS endpoint is underpowered;
3. what case-count boundary must a future ARDS study cross before a causal claim is supportable.

The reformulation changed only which question was designated primary. No estimate, threshold, region, test, or correction family was added, removed, or re-run. All pre-specified results, including all null results, are reported with their original multiplicity corrections.

## 3. Status of the reported evidence

The reformulated question is post hoc, and the study was not prospectively registered. All findings, including the CXCL8–neutrophil credible-set pair, are hypothesis-generating and model-dependent. No confirmatory, ARDS-causal, or clinical endotype-verification claim is made. A confirmatory claim would require a prospectively registered question and independent data.
