# Gate D — automated portion + live competitor re-check (2026-11-09)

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
are verified; draft artefacts are registered. Five external/manual items remain
outstanding (section 5).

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
| 8 | Re-verify competitor status **and** journal metrics live before submission | **COMPETITORS: DONE 2026-11-09. JOURNAL METRICS: PENDING** | Seven competitor entries re-checked live (section 3); no IF/JCR/CAS/CiteScore/SCIE/APC/word-limit value is stated anywhere, target journal TBD |
| 9 | **NEW 2026-11-09** — cite the newly found human OLV BALF proteomics report on ENPP2/PSME2 and disclaim priority | **PENDING — author decision** | Recorded in `gates/gate_d_novelty_check.md` and manuscript §9 ledger item 7; needs one verified 21st reference and a Discussion sentence |

## 2. What the automated scan actually checks (2026-11-09 revision)

`draft/config/gate_d_automated_scan.py` was revised this round. Three changes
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

The `stale_status_claim` checks were added because this round found four real
internal contradictions in the manuscript, all corrected in place:

| Stale claim (removed) | Contradicted by |
|---|---|
| "Abstract, Introduction, Discussion, reference list have **not** been written" | §0 status table, §10 references, §8 Declarations |
| "Figures are not hashed into MANIFEST" | the 2026-11-09 CORE registration |
| "no word count, similarity report or **verified reference list exists**" | 20/20 `VERIFIED` in `references_verified.tsv` |
| §4.3 hardcoded `168 / 172 / 4` while §5.5 said "no literal count is hard-coded here" | §5.5 itself; §4.3 now cites `[A72]`–`[A74]` only |

Scan categories: prohibited phrasing (3-line negation window), `[A##]`
resolution, bare long decimals, mandatory Gate D text, MANIFEST hash/tracking,
draft CORE registration, stale status claims, working-tree INFO.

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
| **NEW** ATS/AJRCCM 2026 A103-03 + Univ. of Manitoba MSc thesis (Chernet/Kidane 2026) | **human OLV BALF proteomics: ENPP2 and PSME2 upregulated in postoperative respiratory failure** (14 cases / 27 controls nested in 556) | **no priority claim permitted**; this is directionally concordant background at the protein layer, NOT a validation of our genetic/co-localisation results |
| PMC12256341, PMC8504726 (coloc + SuSiE methodology) | confirmed as adjacent methodology | this project is **not** a colocalisation-method invention |

**Bounded novelty statement (verbatim rule):** targeted search, not a systematic
review; no "first / first-ever / nobody has done this" claim; ENPP2/PSME2–OLV
protein-level association already has 2026 human primary data; the multi-signal
colocalisation method is established. Our claim remains **genetic-instrument
model dependence + public-resource duplication audit + two-arm transcriptomic
overlap**, hypothesis-generating and methodological.

## 4. Prohibited-phrasing scan

Scanned: manuscript body, `table_legends.md`, `figure_captions.md`. Final
post-sealing run: **12 phrase hits = 11 `RULE_OR_NEGATION_MENTION` + 1
`NEEDS_MANUAL_REVIEW`, 0 violations; 16 PASS / 0 FAIL**. No hit is an
affirmative claim. The new `stale_status_claim` checks are **content** checks,
not phrase-list additions.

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
5. **Author decision on the new OLV proteomics competitor**: add one verified 21st reference and a Discussion sentence explicitly disclaiming priority (manuscript §9 ledger item 7).

## 6. Scope and integrity of this round

- `draft/` artefacts are now **registered in CORE**, hashed in MANIFEST, git-tracked and covered by a release tag. The manuscript is still a **DRAFT, not a submission document**; its status block says so.
- `draft/gate_d_automated_scan.tsv` is a regenerated report and is **not** in CORE, matching the existing rule for `gates/*_report.tsv`.
- Gate E was re-run after sealing; it verifies per-file hashes **and** per-file git tracking (the 2026-11-08 false-green fix remains in force). Final: 199/199 rows independently re-hashed and tracked.
- **Independent recomputation at sealing (content-level audit, not a format check):** `draft/config/verify_derived_numbers.R` via the ASCII junction (`W0_ROOT`, needed because `fread` cannot open the Chinese real path) → **RCHECK 8/8 PASS, 0 FAIL, stored-column mismatches = 0**; `draft/config/recompute_derived_numbers.py` re-run left all seven derived TSVs byte-identical; `config/repair_replication_bh64.py` second run reported **0 cells needing write** and preserved the 40 `CHANGED` audit rows; `draft/config/build_numeric_audit_trail.py` is idempotent (only `[A72]=199`, `[A73]=203`, `[A74]=5` changed from the previous version, 76 other rows byte-identical); `config/central_config.yaml` re-parses to all 9 top-level keys under both the official byte-reader and direct `yaml::read_yaml`.
- Three authoritative-file corrections this round: `config/decode_mr_replication.py` BUGFIX comment `41/55` → measured `40/55`; `config/central_config.yaml` gained two dated superseding keys (`12_errata_20261109`, `13_gate_d_live_recheck_20261109`) that explicitly override the stale `0.208` / "all 40 DISEASE null" values in the preserved historical string, plus an ASCII-only fix to a comment that broke direct `yaml::read_yaml` under a non-UTF-8 locale; `gates/gate_d_novelty_check.md` was corrected and extended. **No MR was re-run, no estimate changed, no historical string was silently rewritten.**
- Four content-level manuscript contradictions were corrected in place (section 2); these are recorded in the manuscript's §9 ledger item 6, not absorbed silently.
- The manuscript contains no "Figure X shows…" evidence statement; figures are hashed but not yet cited as evidence.
