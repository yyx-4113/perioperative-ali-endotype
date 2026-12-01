# Editorial review — Round 16 (2026-12-01)

**Manuscript.** *Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury* — submission copy v2.8 → v2.9.

**Trigger.** Author instruction: 降 ai 和润色.

**Scope of this round.** Not a content round and not a reading round for new evidence. The question was narrow: *does this manuscript read as though a machine smoothed it, and can that be removed without moving a single number?* Nothing in the analysis, the tables, the figures, the SI files, the deposit record or the DOI is in scope. The pass is applied by `config/build_submission_v29.py`, which refuses to write unless its invariants hold.

---

## Decision: accept as an expression-only revision; no re-review of results required

---

## 1. What "AI 味" actually measured here

Generic advice ("avoid 值得注意的是") does not apply: this manuscript never had that register. Its fingerprints are structural and countable.

| Metric | v2.8 | v2.9 | What it means |
|---|---|---|---|
| Bold spans, whole file | 129 | 42 | one span per 67 words; many on bare numerals (`**64**`, `**3**`, `**0**`) |
| of which emphasis rather than a run-in label | 87 | 0 | the remaining 42 are labels, banners and one glossary emphasis |
| `", not "` antitheses | 30 | 26 | the dominant rhetorical tic |
| Standalone aphorism paragraphs | 3 | 0 | see Findings 2–4 |
| Ethics statement printed nearly verbatim | 3× | 2× | Methods, Limitations 9, Data availability |
| Occurrences of "reformulated" | 6 | 5 | Abstract, Methods ×2, Limitations banner, Limitations 1, Registration |

Three of those are worth naming as findings, because each is a different failure mode.

## 2. Finding 1 — bold was doing the reader's thinking (§ whole body)

**R1.** Emphasis bold is legitimate in PLOS ONE for run-in labels (`Ethics.`, `Table 1.`, `S3 Table.`) and for nothing else. v2.8 bolded 87 spans of running argument, among them `**716 cases / 4,399 controls**`, `**18**`, `**24**`, `**0**`, `**both**`, `**not**`. Two consequences: the prose tells the reader which sentences to admire, and the numbers that carry the paper stop being distinguishable from the numbers that merely appear in it.

**Fix.** A whitelist, not a mood: bold survives only where the span is a run-in label (Author./Affiliation./Correspondence., the back-matter labels, Fig N., Table N., S N Table., S1 Methods.), one of the five dated disclosure/correction banners, or the glossary emphasis `within that pair`. Everything else is stripped. 129 → 42 spans, and the 42 are asserted one-for-one against the DOCX bold runs, so no emphasis can creep back in silently.

## 3. Finding 2 — three aphorisms were standing where an argument should be

**R1.** Each of these opened a paragraph as a freestanding verdict:

| 位置 | 原文 | 改文 | 理由 |
|---|---|---|---|
| Results, coloc | **Instrument coverage, not sample size, decides what these cells can mean.** | What these cells can mean is limited more sharply by instrument coverage than by sample size. | the claim survives; the epigram does not. Same content, ordinary sentence order |
| Results, coloc | Thus prior-robustness under a single-causal model did **not** imply model-robustness: | Prior-robustness under a single-causal model therefore did not guarantee model-robustness: | removes the bolded negation that made the sentence perform rather than state |
| Discussion | **Prior robustness is not model robustness.** | Prior robustness therefore did not survive the change of model. | an aphorism repeated what the preceding clause had already shown; the rewrite points backwards instead of announcing |
| Discussion | Numeric self-consistency is not correctness: | Agreement between documents is not evidence that either is correct: | keeps the methodological point, drops the two-noun slogan form |

## 4. Finding 3 — "X, not Y" thirty times is a habit, not precision

**R1.** Four of the thirty were doing real work and stayed (`neutrophil count, not ARDS`; `technical, not independent-sample replication`; `hypothesis-generating, not validated`; `0.9306, not 1`). The rest were removable without loss:

| 位置 | 原文 | 改文 |
|---|---|---|
| Results, CXCL8 | The LD matrix … had a small negative eigenvalue (minimum −1.2451035×10⁻⁵); this is reported, not hidden. | …; it is disclosed because it conditions the SuSiE fit. |
| Results, CXCL8 | Accordingly, this is **one shared credible-set pair**, not a confirmed shared causal variant and not a region-wide H4 verdict. | This is therefore one shared credible-set pair; it is neither a confirmed shared causal variant nor a region-wide H4 verdict. |
| Results, power | These nulls are therefore **underpowered**, not evidence of no effect; they cannot be converted into a positive ARDS claim by changing estimators. | These nulls are therefore underpowered; they do not establish that there is no effect, and no change of estimator can turn them into a positive ARDS claim. |
| Discussion | Reporting these three levels separately — … — is the main substantive reason for the paper. | The main substantive contribution of the paper is that these three levels are reported separately: … |
| Discussion | **Crucially,** the CXCL8 pair concerns **neutrophil count**, not ARDS. | The CXCL8 pair concerns neutrophil count, not ARDS. |
| Discussion | A **reviewer** who sees only the single-causal-variant result would conclude "no shared variant" | A **reader** who saw only the single-causal-variant result would conclude "no shared variant" |
| Methods | the correct statement is that **no directly usable larger ARDS GWAS exists**, not that no larger GWAS exists. | The precise statement is therefore that no directly usable larger ARDS GWAS exists, although larger studies do. |
| Intro | Genetic evidence could in principle separate shared from context-specific mechanisms. | Genetic data offer a way to separate shared from context-specific mechanisms that protein measurements alone do not. |
| Intro | (i) determine whether …, (ii) grade …, and (iii) quantify … | into three parts: whether …; how …; and what … |
| Results | Order follows the evidence tiers: primary → secondary → boundary → sensitivity. | Results are ordered by evidence tier — primary, secondary, boundary, sensitivity — and all null results are retained. |

`reviewer` → `reader` is not cosmetic: a reviewer has seen the manuscript, a reader has not, and the sentence describes first contact with one result in isolation.

## 5. Finding 4 — the ethics statement appeared three times, twice nearly verbatim

**R2.** Methods §Ethics, Limitations item 9 and Data availability §Ethics all stated that no institutional review was sought, with the same justification, in three different wordings. Redundancy at that density reads as managed compliance rather than disclosure, and it invites the question of which version is authoritative.

**Fix.** Methods and Data availability keep the full statement (the two places a journal actually looks). Limitations item 9 becomes a pointer:

> **Ethics.** No institutional review was sought for secondary analysis of public, de-identified data; the basis for that decision and the originating studies' approvals are stated in Materials and Methods and repeated under Data availability.

Limitations item 1 likewise stopped restating the 2026-11-08 banner and the 2026-11-07 Methods block:

> 1. **Post-hoc status.** Both amendments post-date the analyses they govern (estimator 2026-11-07; primary question 2026-11-08), so the paper is hypothesis-generating and methodological. A confirmatory claim would require prospective registration on independent data.

Nothing was deleted from the disclosure record: the banner, the two Methods blocks and Registration all remain, and the count of `"not submitted for institutional review"` is now asserted to be exactly 2.

## 6. Finding 5 — the abstract asked a rhetorical question and ended on a slogan

**R1.** Two constructions in the abstract are journal-facing problems rather than style preferences. "how model-dependent are colocalisation verdicts … and how should endophenotype-level evidence be graded …?" poses questions where PLOS expects statements of what was done and found. The closing "Colocalisation verdicts robust to prior choice were not robust to the causal-variant model" is the anaphora again, in the one paragraph every editor reads.

**Fix.** The question is restated as a statement of the reformulated aim; the closing pair becomes "Verdicts robust across a 27-point prior grid did not survive a model change." Word count 297 → 298, inside the 300 cap, and the abstract now carries no bold and no citation. Both are asserted.

## 7. Finding 6 — one sentence in Data availability had quietly become false

**R2.** v2.8 said of the archived manuscript: *"it differs from this version only in this paragraph."* That was true of v2.8. It is false of v2.9, and it would have been a false statement about a resolving DOI — exactly the class of error Round 14 was spent correcting.

**Fix.** "The manuscript inside that archive is version 2.7. This copy carries the same numbers and differs from it in this paragraph and in wording only." The strong claim (numbers identical) is kept because it is now checked: no numeric value in v2.9 is absent from v2.8.

---

## 8. What the builder will not let happen

`config/build_submission_v29.py` aborts unless all of the following hold, and each is re-asserted independently in Gate D as `r16_*`:

| Invariant | Check |
|---|---|
| no invented number | every numeric token in v2.9 exists in v2.8 (`27` enters the abstract, where v2.8 did not print it; the value is the Methods' 27-point grid) |
| citations frozen | the ordered `[n]` list is identical, 27 entries |
| tables frozen | every `\|` row byte-identical |
| headings frozen | every `#` line byte-identical |
| references frozen | the whole References→Supporting Information section byte-identical |
| abstract ≤ 300 words, no bold, no citation | derived from the file |
| contract phrases survive | the five strings Gate D matches by regex (`no discriminative power between the CPB and OLV arms`, `no three-layer mutual validation`, `hypothesis-generating, not validated`, `No cell in this panel met both criteria`, the two disclosure banners) |
| DOCX bold = Markdown labels | one Word bold run per surviving label span, computed from the Markdown, not typed in |

## 9. Gates

| Gate | Result |
|---|---|
| A — accession / MIMIC hard lock | PASS (24 eligible, 10 blocked; MIMIC locked) |
| B — MR quality contract | PASS (8 proteins, 3 multi-IV) |
| C — analysis completeness | PASS (10/10 required artefacts) |
| D — automatable scan | **248 PASS / 0 FAIL** (adds 14 `r16_*`) |
| E — MANIFEST repro | PASS (325 rows, every hash re-verified, all git-tracked) |

Word counts, same convention as every prior round: abstract 298, main text 7,358, references 714, whole file 8,706.

## 10. Left for the author

1. **Precision in prose.** Full-precision values (`0.968144991843966`, `0.0741324921135647`) are kept deliberately: they are the audit trail, and truncating them would break the one-number-one-artefact rule. A copy editor may ask for 0.968 / 0.074. If you accept, it must be done as a display change with the full values moved to the SI tables, not as an edit here.
2. **`we` in a single-author paper.** Left unchanged throughout. PLOS accepts it; switching to `I` is a voice decision, not a copy-edit, and would touch ~30 sentences.
3. **Two aphorisms kept on purpose** — "Two OpenGWAS identifiers are not two cohorts." and "Agreement between documents is not evidence that either is correct." Removing all of them would cost the paper two of its sharper sentences; keeping two out of five is the judgement call in this round.
