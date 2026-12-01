# Editorial review — Round 14 (2026-12-01)

**Manuscript.** *Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury* — submission copy v2.7 → v2.8.

**Trigger.** Author instruction: publish Zenodo 0.8.0 and change the DOI. The deposit was in fact minted as **0.8.1** (see Finding 3); this round is the archive move and everything that had to be true before the DOI could be cited.

**Scope of this round.** Not a reading round. Publishing a DOI converts three sentences from true to false and converts three metadata files from "stale but harmless" to "wrong in public". The audit was therefore scoped to: *what does this publication make untrue, and what would a reviewer find if they resolved the DOI?*

| Role | Scope |
|---|---|
| R1 — Journal editor | Data availability accuracy, what a resolving DOI must show |
| R2 — Reproducibility auditor | Archive contents vs claimed contents; tag, size, checksum |
| R3 — Metadata curator | `.zenodo.json`, `CITATION.cff`, checklist, upload manifest |
| R4 — Gate engineer | Which existing assertions this publication breaks |

---

## Decision: publish, then minor revision (completed in this round)

---

## Finding 1 — The deposit would have described a package without the last three rounds of work

**R3.** `.zenodo.json` was last written on 2026-11-27, before the Veteran-cohort panel existed. Its description listed five analyses and mentioned none of the replication work. Because the workflow reads `.zenodo.json` from the dispatched branch rather than from the tag, publishing 0.8.1 unchanged would have attached a 2026-11-27 description to a 2026-12-01 package.

**Fix.** The description now names the eight-accession VA Million Veteran Program panel, the per-cell leave-one-out sensitivity, the 44-cell BH family, the 11/13 same-analyte census (3 nominal, 0 discordant, 8 null), all four FDR survivors with their tier, and the fact that the single independent survivor rests on one of five instruments. Every number was re-derived from `layer1/mvp_nonukb_replication.tsv` and `layer1/decode_mr_nonukb_plus_mvp.tsv` immediately before the commit.

## Finding 2 — `CITATION.cff` cited a paper with a different title

**R3.** The file's `title` was *"Contrasting perioperative acute lung injury endotypes: CPB-ARDS vs one-lung ventilation lung injury"* — an earlier working title. Anyone using GitHub's "Cite this repository" button, or resolving the deposit, would have received a citation to a paper that does not exist under that name. `doi` and `version` still pointed at 0.5.1.

**Fix.** Title set to the deposit title (identical to the manuscript title), `doi` to the 0.8.1 version DOI, `version` to 0.8.1, `date-released` to 2026-12-01. The comment block now records that 0.5.1 predates the panel rather than implying it is current.

## Finding 3 — Minting a new version silently broke three historical gates

**R4.** This is the round's only methodological finding, and it is the third appearance of the same failure mode.

The gate asserted that v1.3 cites `deposit["previous_version"]["doi"]`, and that v2.0 and v2.1 cite `dep_doi` — i.e. **the DOI that was most recently minted**, not the DOI those files actually pin. Both readings were correct while 0.5.1 was the head of the record. The moment 0.8.1 was published, `dep_doi` became 24715689 and `previous_version` became 0.5.1, so three frozen manuscripts were suddenly "wrong" for citing the DOIs they were written to cite.

`config/build_plosone_v13.py` had the same defect in a sharper form: it read `previous_version` to reach the 0.5.0 snapshot, one level of nesting deep. It survived exactly one republication.

**Fix.** The record now carries an explicit `lineage` array — version, DOI, tag, record URL, file size and checksum, and which manuscript versions cite it. The gate builds `doi_for_manuscript` from it, and the invariant is stated in the right direction:

> each frozen manuscript must cite its own era's DOI, may name an *older* version only to declare it superseded, and may never name a *newer* one.

`build_plosone_v13.py` now looks its snapshot up by version (0.5.0) instead of by position, and rebuilds v1.3 **byte-identically**.

This is the same trap that produced the r10 and r11 failures in earlier rounds: an expectation pinned to the current state of a growing object. The general rule, now enforced in one more place: **assertions about frozen files must be pinned by version, never by recency.**

## Consequences handled in v2.8

| Item | v2.7 (true then) | v2.8 (true now) |
|---|---|---|
| Deposit version | 0.5.1, DOI `10.5281/zenodo.24673454` | **0.8.1, DOI `10.5281/zenodo.24715689`** |
| Contains the Veteran panel? | No — stated in bold | Yes |
| Tag pointer | `v0.8.0-editorial-v2.7` | `v0.8.1-zenodo-archive-v2.7` |
| Archive size / MD5 | 32,021,604 / `fd2e500c…` | **32,880,878 / `3082390b…`** |
| Prior version | current | `0.5.1`, **superseded**, still resolvable |

**The archive cannot contain its own DOI.** The DOI is minted from the tag, so the tag necessarily predates it; the manuscript inside the 0.8.1 archive is v2.7 and cites 0.5.1. Rather than break the recursion, v2.8 states the relationship in one sentence — *"The manuscript inside that archive is version 2.7; it differs from this version only in this paragraph"* — and a gate assertion (`r14_v28_discloses_which_manuscript_is_archived`) fails if that disclosure is removed while the difference still exists.

## Verification

| Check | Result |
|---|---|
| Deposit published | yes — version 0.8.1, record 24715689, concept unchanged at 24671639 |
| Independent verification | unauthenticated `GET /api/records/24715689`, reconciled field by field against the runner artifact (version, parent concept, file size, MD5, licence, ORCID) |
| Gate D | **226 PASS / 0 FAIL**, 14 of them new `r14_*` |
| Gate A / B / C / E | PASS |
| MANIFEST | 315 rows, every hash matches, every entry git-tracked |
| References | 1–23 |
| Abstract | 297 words, **byte-identical to v2.7** (no result moved this round) |
| DOCX | 140 paragraphs, 5 tables, 0 backticks |

---

## Residual issues carried forward

1. **The archive is one manuscript revision behind by construction.** Disclosed, gated, not fixable without re-depositing after every citation change.
2. **0.5.1 remains resolvable and predates the panel.** A reader who resolves the old DOI lands on a package without the replication work. The record's `notes` field now warns about this at the deposit level, not only in the manuscript.
3. **No independent cell survives FDR and leave-one-out together.** Unchanged from Rounds 11–13; this is the paper's conclusion, not a defect.
4. **Phenotype construction differs between panels** (repeated-measures maximum in the Veteran files vs single time point on the discovery side), and sepsis is a PheCode phenotype on both sides rather than Sepsis-3. Disclosed in Limitations; not resolvable with public summary data.
5. **Zenodo metadata is read from the dispatched branch, not from the tag.** A future deposit whose tag and branch disagree on `.zenodo.json` would describe itself inaccurately. Not fixed here; recorded so the next deposit checks it.
