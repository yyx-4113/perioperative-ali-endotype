# Figure captions — FINAL v1.0 (2026-11-30) for PLOS ONE

These are the captions inserted into the manuscript at v1.4, immediately after
the paragraph in which each figure is first cited. Figure files are uploaded
separately. Labels (`Fig 1`, `Fig 2`, `Fig 3`) match the uploaded filenames
(`Fig1.png`, `Fig2.png`, `Fig3.png`), which are byte-identical copies of the
descriptive artefact-named PNGs in this directory. Every PNG is hashed into
`MANIFEST`. All numeric values below are resolved by
`draft/manuscript/numeric_audit_trail.tsv`; no caption introduces a new
statistic or strengthens a claim beyond the Results text.

PLOS ONE waives figure-format requirements until provisional acceptance
(`journals.plos.org/plosone/s/figures`, verified live 2026-11-30). Before
publication the three PNGs must be rendered as 300–600 dpi TIFF or EPS,
789–2250 px wide, under 10 MB, named `Fig1.tif`–`Fig3.tif`, and checked with
PLOS NAAS. This is a production step after acceptance, not a submission
blocker. Captions must not be embedded in the figure files themselves.

---

**Fig 1. Analysis flow and claim boundaries.** The diagram traces the two
public inputs — deCODE plasma pQTL summary statistics (19 LD-clumped cis leads,
8 MR-eligible proteins) and the Guillen-Guio 2025 ARDS GWAS (GCST90700332;
716 cases, 4,399 controls) — into Layer 1 (MR and regional/official
colocalisation), Layer 2 (paired public CPB and OLV transcriptomes) and the
dashed, locked Layer 3 (MIMIC-IV). The red claim-boundary box records that the
primary question was re-registered post hoc on 2026-11-08 and that no
confirmatory or ARDS-causal inference is made. Layer 3 is locked because
credentialing was refused on 2026-11-17 and the pre-specified G2 = No-Go branch
applies; no MIMIC-IV data or result appear in this paper. Abbreviations: CPB,
cardiopulmonary bypass; OLV, one-lung ventilation; MR, Mendelian
randomisation; MIMIC-IV, Medical Information Mart for Intensive Care IV.

**Fig 2. Official PP.H3 and PP.H4 by credible-set pair at CXCL8.** (A) Official
PP.H3 and (B) official PP.H4 for the 18 CXCL8 × neutrophil-count credible-set
pairs in `layer1/coloc_susie_official_all_pairs.tsv`. Axes show the 0-based
credible-set indices as stored (`cs_i` ∈ {0, 1}; `cs_j` ∈ {0, 1, 2, 3, 5, 6, 7,
8, 9}); blank cells are pairs absent from the artefact. One pair (`cs_i = 1`,
`cs_j = 5`, shared variant rs72652916) reaches PP.H4 = 0.968144991843966,
whereas the other evaluable pairs are H3-dominant. This is a single shared
credible-set pair for neutrophil count, not a region-wide H4 verdict and not an
ARDS finding. Abbreviations: PP.H3 / PP.H4, coloc posterior probability of
distinct / shared causal variants.

**Fig 3. Primary GO-BP overlap and executed sensitivities.** Observed GO-BP
term-set Jaccard for the primary CPB-versus-OLV comparison
(0.265927977839335) and the three executed sensitivities — timepoint-matched
(0.0741324921135647), platform-matched (0.265182186234818) and exclusion of
GSE9368 (0.264270613107822) — from `layer2/overlap_permutation.tsv`. No null
density is drawn: the 10,000-permutation null distribution was not retained,
so p ≤ 1e-4 is reported as the resolution floor 1/(10,000 + 1), not an exact
p. Tissue/cell and species matching were `NOT_EXECUTABLE` and are not plotted.
The ≈3.6-fold lower timepoint-matched estimate is why the overlap is
hypothesis-generating, not confirmatory. Abbreviation: GO-BP, Gene Ontology
biological process.
