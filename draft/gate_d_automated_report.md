# Gate D — automated portion + live competitor re-check (2026-11-09, rev.3)

**Gate D is a MANUAL gate** (`gates/gate_d_novelty_check.md`). This report
covers the automatable checks **and** the live competitor re-verification that
can be done from this session. It does **not** declare Gate D passed; no
signature has been given. Generated evidence:
`draft/config/gate_d_automated_scan.py` → `draft/gate_d_automated_scan.tsv`
(full hit list), `gates/gate_d_novelty_check.md` (signed checklist, unsigned).

**Verdict: 需补材料 / NEEDS MATERIALS.** All automated PASS/FAIL assertions are
PASS in the final post-sealing run (0 FAIL); the exact counts live in
`draft/gate_d_automated_scan.tsv`, which is a regenerated report and is
deliberately **excluded from CORE / MANIFEST** so a re-run cannot invalidate the
release hash. Prohibited-phrase hits are rule/negation mentions, not claims; all
`[A##]` numeric references resolve; MANIFEST hashes and per-file git tracking
are verified; draft artefacts are registered. **Four** external/manual items
remain (section 5) — the fifth (the new OLV proteomics competitor citation) was
closed on 2026-11-09 after the author's confirmation.

**rev.2 change (2026-11-09, author-confirmed):** added the 21st reference
`[R21]` and its verified companion source C1, synchronised the manuscript, and
extended the scanner with reference-integrity assertions. No analysis was
re-run, no scientific conclusion changed, and no `[A##]` value other than the
two repository-state counters (`[A72]`, `[A73]`) changed.

---

## 1. Mandatory checklist (`gate_d_novelty_check.md` §2)

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | iThenticate similarity report (Methods, data availability, Limitations) | **PENDING — external service** | No iThenticate account/report in this session; not simulated |
| 2 | Every paper contains surgery-specific primary data | **PASS (text evidence)** | CPB patient-within-paired limma, OLV Stouffer z meta, self-built inclusion criteria; Results §5.3, Table 4 |
| 3 | Layer 1 = shared causal background with **no discriminatory power** between arms (no "three-layer mutual validation") | **PASS (text evidence)** | Results §5.1 closing paragraph |
| 4 | Six-dimensional cross-arm confounding; H1 hypothesis-generating, not validation | **PASS (text evidence)** | Results §5.3 closing paragraph + Limitations §7.7 |
| 5 | No retracted formulations ("CAPS 外部验证", "AUC 复现 0.820", "Berlin ARDS") as affirmative claims | **PASS (text evidence)** | All three appear only in negated form in Limitations §7.8 and in rule/negation contexts |
| 6 | Data availability: named URL only after repository + tag + MANIFEST checksum really exist; never "available on request" | **PASS as placeholder / NOT SUBMITTABLE** | Declarations §8 uses `[PLACEHOLDER — NOT SUBMITTABLE]`. A submission version cannot pass until the remote and Zenodo DOI exist |
| 7 | Every number traceable to artifacts and consistent with MANIFEST versions | **PASS (automatable part)** | `draft/manuscript/numeric_audit_trail.tsv` rows all resolve; no bare long decimal lacking an adjacent audit tag; MANIFEST per-file SHA-256 match; every entry git-tracked; draft artefacts registered in CORE |
| 8 | Re-verify competitor status **and** journal metrics live before submission | **COMPETITORS: DONE 2026-11-09. JOURNAL METRICS: PENDING** | Competitor entries re-checked live (section 3); no IF/JCR/CAS/CiteScore/SCIE/APC/word-limit value is stated anywhere, target journal TBD |
| 9 | **NEW 2026-11-09** — cite the newly found human OLV BALF proteomics report on ENPP2/PSME2 and disclaim priority | **CLOSED 2026-11-09 — author confirmed** | `[R21]` (Crossref DOI `10.1093/ajrccm/aamag162.4663`) + companion source C1 (institutional DSpace REST API, handle `1993/39952`); Introduction and Discussion each carry a disclosure-only paragraph with an explicit non-validation / no-priority boundary; §9 ledger item 8 |

## 2. What the automated scan actually checks (2026-11-09, rev.2)

`draft/config/gate_d_automated_scan.py` was revised this round. Five changes
are substantive, not cosmetic:

1. **Removed the hardcoded `len(man) == 168` assertion.** A gate expectation
   must be derived from the artifact, never hardcoded: after `draft/` CORE
   registration the MANIFEST legitimately grows, so a fixed row count would
   FAIL for a correct release and would silently "protect" a stale MANIFEST.
   Row count is now **INFO**; the assertions are per-file SHA-256 match and
   per-file `git ls-files` tracking.
2. **Working-tree cleanliness is INFO, not a Gate D assertion.** It belongs to
   Gate E and the release commit. The old `no_changes_outside_draft_dir` check
   would have produced a false FAIL for every legitimate authoritative edit.
3. **Added two content-level checks** (the previous round only checked
   wording/format): `draft_artefacts_all_in_MANIFEST` (expected set derived from
   the on-disk artefact tree, checked against MANIFEST) and
   `stale_status_claim:*` (four patterns that assert the **absence** of
   self-contradictory statements).
4. **rev.2: reference-integrity assertions.** All expectations are derived from
   `references_verified.tsv` / `references.md`; no literal "21" is used as a
   gate expectation. Checks: every `[R##]` cited in the manuscript resolves to a
   `VERIFIED` row; §10 matches the generated list line-for-line; the `N/N`
   reference-count fractions match the TSV (context-restricted so `4/4
   regions`, `8/8 checks` and `8/8 PASS` are not misread as reference counts);
   no stale "Twenty entries" wording; every companion source is `VERIFIED` and
   its handle is cited; `[R21]` appears at least twice **before** §10
   (Introduction + Discussion), so a references-only addition cannot pass.

The `stale_status_claim` checks were added because this round found four real
internal contradictions in the manuscript, all corrected in place:

| Stale claim (removed) | Contradicted by |
|---|---|
| "Abstract, Introduction, Discussion, reference list have **not** been written" | §0 status table, §10 references, §8 Declarations |
| "Figures are not hashed into MANIFEST" | the 2026-11-09 CORE registration |
| "no word count, similarity report or **verified reference list exists**" | 21/21 `VERIFIED` in `references_verified.tsv` |
| §4.3 hardcoded `168 / 172 / 4` while §5.5 said "no literal count is hard-coded here" | §5.5 itself; §4.3 now cites `[A72]`–`[A74]` only |

Scan categories: prohibited phrasing (3-line negation window), `[A##]`
resolution, bare long decimals, mandatory Gate D text, MANIFEST hash/tracking,
draft CORE registration, stale status claims, reference integrity, working-tree
INFO.

## 3. Competitor de-duplication — live re-check, 2026-11-09

Full table, URLs and boundary conditions in `gates/gate_d_novelty_check.md`
§1/§1.1. Key outcomes:

| Competitor | 2026-11-09 live result | Differentiator held |
|---|---|---|
| PMC11167213 (Cao et al., *Intensive Care Med* 2024, PMID 37922010, doi:10.1007/s00134-023-07248-9) | confirmed | generic ARDS MR-pheWAS + nomogram; this project is a two-arm public-data re-analysis with no nomogram |
| ChiCTR `proj=315873` **=** `ChiCTR2600133336` | confirmed **same registration**, prospectively registered, 30 planned cases, not yet started | old checklist counted these as two competitors → merged, duplicate count removed |
| ~~ChiCTR2500115627~~ | **MISLABEL CORRECTED**: it is a cervical-spine PACU hypoxaemia prediction model, not a perioperative ALI series | removed from the competitor table |
| CAPS (*Int J Surg* 2023, PMID 37528797, doi:10.1097/JS9.0000000000000434, NCT04696172, external AUC 0.820) | confirmed | no model reproduction, no external-validation claim |
| Liu W et al., *Cureus* 2026;18:e112627 (PMID 42597971) | confirmed; 7 mouse VILI datasets, Ccr1/Mmp9/Il36g | hub numbers independently recomputed, not quoted |
| Liu et al., Research Square doi:10.21203/rs.3.rs-8751380/v1 | confirmed as **not peer reviewed** | paediatric CPB signature independently recomputed |
| **NEW → now cited** ATS/AJRCCM 2026 A103-03 `[R21]` doi:10.1093/ajrccm/aamag162.4663 + Univ. of Manitoba M.Sc. thesis (C1, handle `1993/39952`) | **human OLV BALF proteomics: ENPP2 and PSME2 upregulated in postoperative respiratory failure** (14 cases / 27 controls nested in 556) | **no priority claim permitted**; directionally concordant background at the protein layer, NOT a validation of our genetic/co-localisation results. Metadata verified live: Crossref (Europe PMC returns 0 hits) and the institutional DSpace REST API |
| PMC12256341, PMC8504726 (coloc + SuSiE methodology) | confirmed as adjacent methodology | this project is **not** a colocalisation-method invention |

**Bounded novelty statement (verbatim rule):** targeted search, not a systematic
review; no "first / first-ever / nobody has done this" claim; ENPP2/PSME2–OLV
protein-level association already has 2026 human primary data (now explicitly
cited); the multi-signal colocalisation method is established. Our claim remains
**genetic-instrument model dependence + public-resource duplication audit +
two-arm transcriptomic overlap**, hypothesis-generating and methodological.

## 4. Prohibited-phrasing scan

Scanned: manuscript body, `table_legends.md`, `figure_captions.md`. Final
post-sealing run: **12 phrase hits = 11 `RULE_OR_NEGATION_MENTION` + 1
`NEEDS_MANUAL_REVIEW`, 0 violations; 23 PASS / 0 FAIL**. No hit is an
affirmative claim. The `stale_status_claim` and reference-integrity checks are
**content** checks, not phrase-list additions.

**Manual adjudication of the single escalated hit.** Gate D is a manual gate and
the hit list exists precisely for this. The hit is
`shared-cxcl8-genetic-signals-model-dependent_v0.1.md` line 11, phrase
`pre-specified primary analysis`: it is the first item of the mandatory
prohibited-phrase list in the status block, and the word "prohibited" falls on
line 13, outside the scanner's 3-line negation window. **Adjudicated as
RULE_OR_NEGATION_MENTION, not a claim.** Neither the scanner nor the text was
changed to make this gate green: the escalation is retained verbatim in
`draft/gate_d_automated_scan.tsv` as evidence. Any future widening of the
negation window must be recorded as a scanner change, not as a passing result.

## 5. Outstanding items (Gate D cannot be signed)

1. iThenticate similarity report covering Methods, data availability and Limitations.
2. Named remote repository (research account `yyx-4113`) + version tag + Zenodo DOI, so item 6 can pass with a real URL instead of a placeholder.
3. Live verification of any journal metric or word limit **before** a target journal is named (nothing is stated from memory; target journal TBD).
4. Author signature (Yongxin Yang) on the final checklist.

**Closed this round:** the fifth item (author decision on the new OLV proteomics
competitor) is resolved by `[R21]` + C1 and the two disclosure paragraphs; see
§1 item 9 and the manuscript's §9 ledger item 8.

## 6. Scope and integrity of this round

- `draft/` artefacts are **registered in CORE**, hashed in MANIFEST, git-tracked and covered by a release tag. The A-route manuscript is **content-complete v1.0 but NOT submittable**; its status block says so, and `submission_checklist.md` enumerates the remaining external items.
- `draft/gate_d_automated_scan.tsv` is a regenerated report and is **not** in CORE, matching the existing rule for `gates/*_report.tsv`.
- Gate E was re-run after sealing; it verifies per-file hashes **and** per-file git tracking (the 2026-11-08 false-green fix remains in force). At rev.2 sealing: 200/200 rows independently re-hashed and tracked. The **current** row count is read from `MANIFEST` and `gates/gate_e_report.tsv`; no report hard-codes it.
- **Independent recomputation at sealing (content-level audit, not a format check):** `draft/config/verify_derived_numbers.R` via the ASCII junction (`W0_ROOT`, needed because `fread` cannot open the Chinese real path) → **RCHECK 8/8 PASS, 0 FAIL, stored-column mismatches = 0**; `draft/config/recompute_derived_numbers.py` re-run left all seven derived TSVs byte-identical; `config/repair_replication_bh64.py` second run reported **0 cells needing write** and preserved the 40 `CHANGED` audit rows; `draft/config/build_numeric_audit_trail.py` is idempotent (only `[A72]=200`, `[A73]=204` changed from the previous release, 77 other rows byte-identical); `config/central_config.yaml` re-parses to all 9 top-level keys under both the official byte-reader and direct `yaml::read_yaml`.
- **rev.2 bibliographic verification (live, not from memory):** Europe PMC returned **0 hits** for the ATS abstract, so `[R21]` was resolved through Crossref by DOI `10.1093/ajrccm/aamag162.4663` (AJRCCM 2026;212(Suppl 1):aamag162.4663, 8 authors, published 2026-05-01). The companion M.Sc. thesis has no DOI/PMID, so it was verified against the University of Manitoba MSpace **DSpace REST API** (title, author, 2026-08-15, handle `1993/39952`, item uuid) and is deliberately **not numbered**. `verify_references.py` re-run twice produced byte-identical `references_verified.tsv`, `references.md` and `companion_sources_verified.tsv`; **21/21 `VERIFIED`, 0 NOT_VERIFIED/ERROR, 1 companion `VERIFIED`**.
- **Metadata correction, not a conclusion change:** `fetch_crossref` had discarded the volume/issue/pages already returned by Crossref. R16 now carries its real locator `1995;57(1):289-300`. §10 was rebuilt **from the generated list**, which also removed a pre-existing divergence (§10 had abbreviated R16's journal and omitted its volume/pages while `references.md` used the full title). Gate D now asserts §10 matches the generated list line-for-line.
- Three authoritative-file corrections in the previous round remain in force: `config/decode_mr_replication.py` BUGFIX comment `41/55` → measured `40/55`; `config/central_config.yaml` gained two dated superseding keys and an ASCII-only fix; `gates/gate_d_novelty_check.md` was corrected and extended. **No MR was re-run, no estimate changed, no historical string was silently rewritten.**
- Four content-level manuscript contradictions were corrected in place (section 2); these are recorded in the manuscript's §9 ledger item 6, not absorbed silently.
- The manuscript contains no "Figure X shows…" evidence statement; figures are hashed but not yet cited as evidence.
- **Not done this round (honest disclosure):** no full-text data extraction from `[R21]` or C1 (bibliographic metadata only); no systematic review; no journal metric, word limit, APC or SCIE status was looked up or stated.

---

## 7. rev.3 (2026-11-09) — A-route completion: content v1.0, supplement, submission package

**Trigger.** The user asked to finish the A-route manuscript while they personally log in to the PhysioNet credentialing status page. That login requires the author's own credentials; this session did **not** log in, send mail, or alter the application. The manuscript chain was completed in parallel.

**What was produced (all release-hashed, all reproducible from a script).**

| Artefact | Generator / evidence |
|---|---|
| Supplementary material: 9 tables (S1–S9), Methods S1 (both post-hoc amendments verbatim), `supplement_index.tsv`, `supplementary_numeric_audit.tsv` (every statistical claim `DERIVED`; the row count is read from the TSV) | `draft/config/build_supplement.py`; 7 tables are byte-for-byte copies of `layer1/`/`layer2/` artifacts, S5 is a mechanical parse of `W0_PROBE_RESULTS` §14.1 asserted to be 5 rows; re-run byte-idempotent |
| Content v1.0 manuscript | `draft/config/build_submission_package.py`; Abstract..Limitations and §10 are **byte-identical to v0.1** (asserted in the builder and again by Gate D). v0.1 is retained as a historical snapshot |
| Journal-neutral submission package | title page, cover letter (no journal name / metric), `submission_checklist.md` (items B1–B14 with owner + acceptance criterion), `word_counts.tsv` (measured English word counts; the report does not hard-code them), content-equivalent DOCX |
| DOCX | `draft/config/build_manuscript_docx.py`; fixed ZIP timestamps → **three consecutive builds produced the same SHA-256**; 8 content-level re-read assertions PASS (26 headings, 62 table cells, 69 `[A##]` tags, 21 `[R##]` ids, 21 numbered references, author block + key numeric literals, no asserted journal metric) |

**Content-level corrections found while assembling (not formatting).** The artifacts showed that the withdrawn spurious replications are **6 nominal p-values**, not the 24 duplicate-source rows; and that the non-UKB panel has **6 `NOMINAL_REPLICATION` rows across ENPP2 and MMP9**, so quoting only ENPP2 `p = 0.949776 / NOT_replicated` would be selective reporting. The supplement now reports all 34 rows, gives the gene breakdown and derives PP.H4 range, permutation count, deviation count and package versions from the artifacts. Every statistical number in the supplement resolves to `supplementary_numeric_audit.tsv`.

**Two of our own new assertions were wrong and were fixed, not relaxed.** A `len(parts) > 200` literal threshold (a hardcoded expectation, exactly the failure mode this project documents) was replaced by source-derived heading/table-cell checks; and a naive "no journal metric words" regex misread the manuscript's own *negation* ("No impact factor, JCR/CAS quartile, CiteScore or SCIE status is stated anywhere") as an assertion. The check now targets only an asserted metric carrying a number.

**New Gate D assertions (8, all expectations derived from products):** supplement byte copies vs hashed sources; five deviation rows; all supplement numeric claims `DERIVED`; v1.0 scientific body identical to v0.1; submission-package files present; DOCX content checks all PASS; checklist B1–B14 present; no invented GitHub repository URL or Zenodo DOI. `SCAN` now reads v1.0 plus the supplement and the three journal-neutral submission documents.

**Manual adjudication (measured, not assumed).** The final rev.3 run reports **31 PASS / 0 FAIL**, 14 `RULE_OR_NEGATION_MENTION` phrase hits, 11 `INFO` and **0 `NEEDS_MANUAL_REVIEW`**; the exact counts live in `draft/gate_d_automated_scan.tsv`. All 14 phrase hits were re-read line by line in this session: each is a rule, negation or prohibition ("are prohibited", "must not be written as", "do not claim", "no ... is claimed"), and none is an affirmative claim. The rev.2 report's single `NEEDS_MANUAL_REVIEW` item does **not** recur because the v1.0 status block wraps "are prohibited" into the scanner's centred 3-line window; that is a consequence of writing a new status block, **not** a scanner change. **No gate was relaxed, no phrase list was trimmed, and no sentence was rewritten to make the gate green.** The rev.2 adjudication remains in the historical record.

**A second content-level defect was caught during the final recompute chain.** `supplement_index.tsv` originally recorded the SHA-256 of `scripts/make_manifest.sh` as the "source" of supplementary Table S9. Because CORE registration changed that script in the same round, sealing the release changed the supplement — a self-reference loop that a format-only check would never see. S9 is a verification **protocol**, not a copied artifact; it now records no source hash and no source row/column count, and its five rows are attributed to the generator's constant in `supplementary_numeric_audit.tsv`. After the fix, the supplement is byte-stable across the full recompute chain (derived numbers -> audit trail -> submission package -> DOCX -> supplement). **No gate was relaxed; the generator was corrected.**

**Verdict unchanged: NEEDS MATERIALS.** Content completeness does not substitute for iThenticate, a named remote URL + Zenodo DOI, a target journal with live-verified metrics and format, the author's signature, journal-specific restructuring (including removal of the internal §9 ledger), the 11-20 MIMIC decision and JWT renewal, or the ARDS 7-step chain. All are enumerated in `submission_checklist.md`. No analysis was re-run, no conclusion changed, no `[A##]` value changed except the derived `[A72]`/`[A73]` release counters.
