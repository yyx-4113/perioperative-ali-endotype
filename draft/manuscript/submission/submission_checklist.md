# Submission checklist — A-route manuscript v1.0 (2026-11-09)

**Status: content-complete, NOT submittable.** This is an honest boundary, not a formality. Everything below in section B requires the author, an external service or a live verification step; none can be invented by an assistant.

## A. Closed in this release (verifiable from artifacts)

| # | Item | Evidence |
|---|---|---|
| 1 | Full IMRaD text, 21/21 verified references + companion source C1 | `..._v1.0.md`, `references_verified.tsv`, `companion_sources_verified.tsv` |
| 2 | Five main tables, three figures, all hashed into MANIFEST | `draft/manuscript/tables/`, `figures/`, `MANIFEST`, Gate E |
| 3 | Supplementary material: 9 tables + Methods S1 + a numeric audit trail (row count read from the TSV) | `draft/manuscript/supplement/`, `supplement_index.tsv` |
| 4 | Journal-neutral submission package | `draft/manuscript/submission/` (title page, cover letter, this checklist, measured word counts) |
| 5 | Every number traceable; two post-hoc disclosures in Methods and Limitations | `numeric_audit_trail.tsv`, `PROTOCOL.md` v1.2 |
| 6 | Gates A/B/C/E and the automatable part of Gate D | `gates/*_report.tsv`, `draft/gate_d_automated_report.md` |
| 7 | Release frozen: MANIFEST hashes, per-file git tracking, annotated tag | `MANIFEST`, `git describe --tags` |

## B. OPEN — blocks submission

| # | Item | Owner | Acceptance criterion |
|---|---|---|---|
| B1 | Named remote repository URL + release tag + MANIFEST checksums | author (GitHub `yyx-4113`) | real URL resolves; do not write "available on request" |
| B2 | Zenodo DOI + archived release | author | DOI resolves and matches the tagged release |
| B3 | `CITATION.cff` `repository-code` from `planned` to the real URL | author | field matches B1 |
| B4 | Target journal selection | author | journal exists and its current SCIE/JIF/partition status is verified live, with source and year recorded; no metric may come from memory |
| B5 | Journal-specific format | author | abstract structure, word limit, reference style, section order, table/figure policy and supplementary file format checked against the current author instructions |
| B6 | Remove internal section 9 (drafting-round corrections ledger) and the drafting status block from the submitted file | author | submitted file contains only journal-facing content |
| B7 | Add figure citations after B5 | author | no "Figure X shows..." claim until captions are final and the figure policy is checked |
| B8 | Data-availability statement | author | real URL + tag + checksums (B1–B2); placeholder removed |
| B9 | iThenticate / similarity report | author | report obtained and reviewed |
| B10 | Author signature on cover letter and declarations | author | signed; funding and conflict-of-interest statements confirmed |
| B11 | 2026-11-20 decision point | author | MIMIC credentialing decision and G2 status; if approved and G2 met, hold the A-route submission and merge into a three-layer paper; otherwise execute the §5.5 downgrade and submit as-is |
| B12 | OpenGWAS JWT renewal before 2026-11-20 expiry | author | new token verified against `/profile/`; never store it in the repository |
| B13 | ARDS 7-step trigger chain | author | remains PENDING until a larger ARDS GWAS with public full summary statistics appears; `config/new_ards_outcome.yaml` stays PENDING |
| B14 | Human-participants / ethics checklist if the journal requires one | author | public de-identified data only, no institutional IRB; disclose transparently |

## C. Explicitly NOT done

Systematic review or PROSPERO-registered search; full-database Embase / Scopus / Web of Science competitor search; full-text data extraction from the 2026 OLV proteomics competitor `[R21]` / C1 (only bibliographic metadata was verified); any journal metric lookup; any analysis re-run; any change to a scientific conclusion or `[A##]` value in this round.
