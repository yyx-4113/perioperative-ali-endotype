-- layer3/01_mimic_extract.sql   (TEMPLATE - render before execution)
-- Purpose : Extract a CPB/cardiac-surgery subcohort and a THORACIC LUNG-RESECTION
--           subcohort from MIMIC-IV v3.1, plus a P/F-based hypoxaemia phenotype.
-- Protocol: PROTOCOL.md sections 6.2 / 6.3 (v1.1, post-review M3/M4/M5)
-- Status  : PRE-WRITTEN. RUN ONLY AFTER MIMIC-IV DUA IS SIGNED. NOT YET DRY-RUN.
--
-- COMPLIANCE: zero retention. Execute only inside BigQuery / local PostgreSQL.
-- Never export raw rows to any cloud LLM. Derivative set: MIMIC-IV-Ext-PeriopALI.
--
-- TEMPLATE PLACEHOLDERS (resolved by layer3/render_sql.py - NEVER hardcode):
--   {{PHYSIONET_PROJECT}} : official shared project, verified 2026-11-06 as
--                           `physionet-data` (mimic.mit.edu/docs/gettingstarted/cloud/bigquery.html)
--   {{BILLING_PROJECT}}   : YOUR OWN GCP project that pays for query compute.
--   {{EXT_DATASET}}       : YOUR OWN dataset for derived tables; suffix "Ext".
--   {{PO2_ITEMIDS}} / {{FIO2_ITEMIDS}} : comma-separated itemids resolved from
--                           d_labitems / d_items -> config/mimic_itemid_map.tsv.
--   Render refuses to emit SQL while any placeholder is UNRESOLVED.
--
-- SCHEMA NOTES (review M3, verified 2026-11-06 against MIMIC-IV official docs):
--   * MIMIC-IV uses stay_id; icustay_id was REPLACED (MIMIC-III field).
--   * BigQuery tables are FULLY QUALIFIED with a hyphenated project name and
--     MUST be backtick-quoted: `physionet-data.mimiciv_hosp.procedures_icd`.
--     The old unqualified form `mimiciv_hosp.procedures_icd` fails a dry run.
--   * ICD codes are stored WITHOUT decimal points. '36.1%' / '32.4%' match NOTHING.
--   * ICD-9 and ICD-10-PCS share the icd_code column; ALWAYS branch on icd_version.
--   * EVERY code list below is a CANDIDATE. After access, verify against
--     d_icd_procedures.long_title / d_icd_diagnoses.long_title and record the
--     final list + counts as artifacts before any analysis.
--
-- KNOWN LIMITS (review M4/M5) - these are NOT fixable by SQL:
--   * Lung resection is a SURGICAL TYPE, not one-lung ventilation (OLV). OLV is
--     an anaesthetic technique with no ICD code; MIMIC-IV cannot verify it.
--     This subcohort is therefore called the "thoracic lung-resection subcohort".
--   * Cardiopulmonary-bypass DURATION is not a routine MIMIC-IV field
--     (MPOG anaesthesia concept). procedureevents is NOT mandatory: absence does
--     NOT mean the procedure was not performed (non-random missingness).
--   * Berlin ARDS requires bilateral chest-radiograph infiltrates, which live in
--     free-text/radiology notes; this protocol forbids free-text and Note-module
--     data. Therefore the endpoint is a P/F-BASED HYPOXAEMIA PHENOTYPE, NOT Berlin ARDS.

-- ===========================================================================
-- 0. Resolve itemids from the DICTIONARIES (never hardcode remembered itemids)
--    Run this first inside BigQuery; write the resolved IDs into
--    config/mimic_itemid_map.tsv and commit that artifact. Any concept not
--    present in the dictionary is reported as MISSING, never invented.
-- ===========================================================================
-- SELECT itemid, label, fluid, category FROM `{{PHYSIONET_PROJECT}}.mimiciv_hosp.d_labitems`
--  WHERE LOWER(label) LIKE '%po2%' OR LOWER(label) LIKE '%oxygen%'
--     OR LOWER(label) LIKE '%fio2%' OR LOWER(label) LIKE '%inspired%';
-- SELECT itemid, label, linksto FROM `{{PHYSIONET_PROJECT}}.mimiciv_icu.d_items`
--  WHERE LOWER(label) LIKE '%peep%' OR LOWER(label) LIKE '%fio2%'
--     OR LOWER(label) LIKE '%inspired oxygen%' OR LOWER(label) LIKE '%tidal volume%';

-- ===========================================================================
-- 1. CPB / cardiac-surgery subcohort
-- ===========================================================================
CREATE OR REPLACE TABLE `{{BILLING_PROJECT}}.{{EXT_DATASET}}.cpb_cohort` AS
SELECT DISTINCT
    i.subject_id, i.hadm_id, i.stay_id,
    i.intime, i.outtime, i.los,
    p.icd_version, p.icd_code,
    adm.anchor_age, adm.hospital_expire_flag
FROM `{{PHYSIONET_PROJECT}}.mimiciv_icu.icustays` i
JOIN `{{PHYSIONET_PROJECT}}.mimiciv_hosp.admissions` adm ON i.hadm_id = adm.hadm_id
JOIN `{{PHYSIONET_PROJECT}}.mimiciv_hosp.procedures_icd` p ON i.hadm_id = p.hadm_id
WHERE adm.anchor_age >= 18
  AND (
    -- ICD-9-CM: decimal points removed. 36.1x = CABG (3610..3619);
    -- 35.x = operations on valves/septa; 39.61 = extracorporeal circulation
    -- auxiliary to open-heart surgery (3961).
    (p.icd_version = 9 AND (
        p.icd_code BETWEEN '3610' AND '3619'
        OR p.icd_code IN ('3961')
        OR (LENGTH(p.icd_code) >= 3 AND SUBSTR(p.icd_code, 1, 2) = '35')
        OR (LENGTH(p.icd_code) >= 3 AND SUBSTR(p.icd_code, 1, 3) IN ('360','362','363','364','365','366','367','368','369'))
     ))
    OR
    -- ICD-10-PCS: heart/great-vessel bypass and valve procedures. These PREFIXES
    -- are CANDIDATES ONLY: after access, verify each against
    -- d_icd_procedures.long_title and record the final list.
    (p.icd_version = 10 AND (
        STARTS_WITH(p.icd_code, '0210')   -- coronary artery bypass
        OR STARTS_WITH(p.icd_code, '02Q') -- repair, heart/great vessels
        OR STARTS_WITH(p.icd_code, '02R') -- replacement, heart/great vessels
        OR STARTS_WITH(p.icd_code, '5A1') -- extracorporeal assistance (candidate)
     ))
  );

-- ===========================================================================
-- 2. Thoracic LUNG-RESECTION subcohort (NOT an OLV-verified cohort)
-- ===========================================================================
CREATE OR REPLACE TABLE `{{BILLING_PROJECT}}.{{EXT_DATASET}}.thoracic_resection_cohort` AS
SELECT DISTINCT
    i.subject_id, i.hadm_id, i.stay_id,
    i.intime, i.outtime, i.los,
    p.icd_version, p.icd_code,
    adm.anchor_age, adm.hospital_expire_flag
FROM `{{PHYSIONET_PROJECT}}.mimiciv_icu.icustays` i
JOIN `{{PHYSIONET_PROJECT}}.mimiciv_hosp.admissions` adm ON i.hadm_id = adm.hadm_id
JOIN `{{PHYSIONET_PROJECT}}.mimiciv_hosp.procedures_icd` p ON i.hadm_id = p.hadm_id
WHERE adm.anchor_age >= 18
  AND (
    (p.icd_version = 9 AND (
        SUBSTR(p.icd_code, 1, 3) IN ('323','324','325','321','322')
     ))
    OR
    (p.icd_version = 10 AND STARTS_WITH(p.icd_code, '0BT'))
  );

-- ===========================================================================
-- 3. Endpoint: P/F-BASED HYPOXAEMIA PHENOTYPE (NOT "Berlin ARDS")
--    Kept COMMENTED until itemids are resolved from the dictionaries, because a
--    dry run on the unresolved placeholder would fail. render_sql.py enables it
--    only when config/mimic_itemid_map.tsv has RESOLVED PO2/FIO2 rows.
--    Pairing rule (pre-registered): for each arterial PO2 measurement, take the
--    FiO2 recorded in the SAME blood-gas record; if absent, the nearest FiO2
--    within +/- 60 minutes. FiO2 stored as 0-1 is converted to percent.
--    PEEP >= 5 cmH2O is recorded as a separate flag when available.
--    Missingness is REPORTED, not imputed. No radiograph criterion is applied.
-- ===========================================================================
-- @@BEGIN_PF@@
-- CREATE OR REPLACE TABLE `{{BILLING_PROJECT}}.{{EXT_DATASET}}.pf_phenotype` AS
-- WITH po2 AS (
--   SELECT le.hadm_id, le.charttime, le.valuenum AS pao2
--   FROM `{{PHYSIONET_PROJECT}}.mimiciv_hosp.labevents` le
--   WHERE le.itemid IN ({{PO2_ITEMIDS}})
--     AND le.valuenum IS NOT NULL AND le.valuenum BETWEEN 20 AND 700
-- ), fio2 AS (
--   SELECT ce.hadm_id, ce.charttime,
--          CASE WHEN ce.valuenum <= 1 THEN ce.valuenum * 100 ELSE ce.valuenum END AS fio2_pct
--   FROM `{{PHYSIONET_PROJECT}}.mimiciv_icu.chartevents` ce
--   WHERE ce.itemid IN ({{FIO2_ITEMIDS}})
--     AND ce.valuenum IS NOT NULL AND ce.valuenum > 20
-- ), paired AS (
--   SELECT p.hadm_id, p.charttime, p.pao2, f.fio2_pct,
--          p.pao2 / (f.fio2_pct / 100.0) AS pf_ratio,
--          ABS(TIMESTAMP_DIFF(p.charttime, f.charttime, MINUTE)) AS gap_min
--   FROM po2 p LEFT JOIN fio2 f
--     ON p.hadm_id = f.hadm_id
--    AND ABS(TIMESTAMP_DIFF(p.charttime, f.charttime, MINUTE)) <= 60
-- ), best AS (
--   SELECT * EXCEPT(rn) FROM (
--     SELECT *, ROW_NUMBER() OVER (PARTITION BY hadm_id, charttime ORDER BY gap_min) AS rn
--     FROM paired) WHERE rn = 1
-- )
-- SELECT *, CASE WHEN pf_ratio <= 100 THEN 'severe'
--                WHEN pf_ratio <= 200 THEN 'moderate'
--                WHEN pf_ratio <= 300 THEN 'mild'
--                ELSE 'none' END AS hypoxaemia_grade
-- FROM best;
-- @@END_PF@@
--
-- ICD sensitivity ONLY (low sensitivity, never the primary endpoint):
--   ICD-9 '51882'; ICD-10 'J80' - branch on icd_version in diagnoses_icd.
--
-- Coverage report (mandatory before clustering): number of admissions with any
-- usable P/F in each subcohort. If either cell is too small for clustering,
-- invoke the Go/No-Go rule in PROTOCOL section 5.5 - do NOT silently proceed.

-- ===========================================================================
-- 4. Feature-matrix caveats (implemented in layer3/02_endotype_cluster.R)
--    * NO "CPB duration" feature. Use a MISSINGNESS INDICATOR for any
--      extracorporeal-circulation documentation plus obtainable proxies
--      (transfusion volume, lactate, ventilation parameters).
--    * Do not treat a missing procedureevents row as "no CPB".
-- ===========================================================================

-- ===========================================================================
-- 5. Disjointness + cohort calibration queries (AGGREGATE ONLY; zero retention)
--    These are run by layer3/bq_dry_run.py --counts. They return counts, not rows.
-- ===========================================================================
-- @@BEGIN_COUNTS@@
-- SELECT 'cpb' AS cohort, COUNT(DISTINCT hadm_id) AS n_admissions,
--        COUNT(DISTINCT subject_id) AS n_patients
--   FROM `{{BILLING_PROJECT}}.{{EXT_DATASET}}.cpb_cohort`;
-- SELECT 'thoracic' AS cohort, COUNT(DISTINCT hadm_id) AS n_admissions,
--        COUNT(DISTINCT subject_id) AS n_patients
--   FROM `{{BILLING_PROJECT}}.{{EXT_DATASET}}.thoracic_resection_cohort`;
-- SELECT COUNT(DISTINCT hadm_id) AS overlapping_hadm
--   FROM (SELECT hadm_id FROM `{{BILLING_PROJECT}}.{{EXT_DATASET}}.cpb_cohort`
--         INTERSECT DISTINCT SELECT hadm_id FROM `{{BILLING_PROJECT}}.{{EXT_DATASET}}.thoracic_resection_cohort`);
-- @@END_COUNTS@@
