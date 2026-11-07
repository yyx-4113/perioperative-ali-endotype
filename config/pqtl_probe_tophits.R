# config/pqtl_probe_tophits.R
# W0 real per-protein cis instrument probe (OpenGWAS prot-a / Sun 2018 fallback).
#
# WHY: the old protocol claimed pQTL = many instruments. We MEASURE it for the
# candidate H1 anchor proteins that actually exist in the OpenGWAS prot-a panel,
# using ieugwasr::tophits (the v4 replacement for extract_instruments). No counts
# are invented; proteins absent from the panel are recorded as 0 / NOT_IN_PANEL.
#
# OUTPUTS:
#   config/pqtl_instrument_counts.tsv  - per-gene: n_sig_raw, n_cis_raw, n_indep, n_cis_indep
#   layer1/iv_count_probe.tsv          - cis independent instruments harmonised to the ARDS outcome
#                                        (columns required by layer1/02_power_probe.R)
#
# USAGE:
#   OPENGWAS_JWT="$(cat /d/Desktop/JWT.txt)" Rscript config/pqtl_probe_tophits.R
#
# DISCIPLINE: OPENGWAS_JWT is read ONLY from the environment. Never printed/stored.

suppressPackageStartupMessages({
  library(ieugwasr)
  library(data.table)
})

jwt <- Sys.getenv("OPENGWAS_JWT")
if (nchar(jwt) == 0) stop("OPENGWAS_JWT not set in environment.")
cat(sprintf("JWT present: %s\n", nchar(jwt) > 0))

# Relative paths are used (not getwd()-joined) because R on this Windows host
# mangles the UTF-8 Chinese project-directory path when it is interpolated into
# an absolute path string; relative paths resolve against the CWD correctly.
bed_path  <- "config/protein_gene_tss_grch37.bed"
out_path  <- "data/outcome/GCST90700332.h.tsv.gz"
counts_path <- "config/pqtl_instrument_counts.tsv"
probe_path  <- "layer1/iv_count_probe.tsv"

WINDOW <- 1e6  # central_config thresholds.pqtl_cis_window_bp

# ---- candidate H1 anchor genes -> prot-a ID (only those present in the panel) ----
covered <- list(
  CXCL8 = "prot-a-749",    # Interleukin-8
  TLR2  = "prot-a-2989",   # Toll-like receptor 2
  IL6   = "prot-a-1539",   # Interleukin-6
  MMP9  = "prot-a-1921",   # Matrix metalloproteinase-9
  IL10  = "prot-a-1464",   # Interleukin-10
  IL1B  = "prot-a-1495",   # Interleukin-1 beta
  IL36G = "prot-a-1528",   # Interleukin-36 gamma
  ANXA1 = "prot-a-107"     # Annexin A1
)
not_in_panel <- c("TXNDC5", "CTSL", "NPC2", "CD163", "PPARG", "CCL2",
                  "EGR1", "HMOX1", "CCR1", "ENPP2", "PSME2")

# ---- gene TSS BED (GRCh37) ----
bed <- fread(bed_path, col.names = c("chrom", "start", "end", "gene"))
bed[, chrom_num := as.integer(gsub("chr", "", chrom))]
bed[, tss := as.integer((start + end) / 2)]
setkey(bed, gene)

# ---- probe each covered gene ----
count_rows <- list()
probe_rows <- list()

for (g in names(covered)) {
  pid <- covered[[g]]
  gb  <- bed[g, .(chrom_num, tss)]
  if (nrow(gb) == 0) { warning(g, " not in BED"); next }
  gchr <- gb$chrom_num; gtss <- gb$tss

  raw <- tryCatch(tophits(id = pid, pval = 5e-8, clump = 0),
                  error = function(e) { warning(g, " raw: ", conditionMessage(e)); NULL })
  ind <- tryCatch(tophits(id = pid, pval = 5e-8, clump = 1),
                  error = function(e) { warning(g, " indep: ", conditionMessage(e)); NULL })
  if (!is.null(raw)) raw <- as.data.table(raw)
  if (!is.null(ind)) ind <- as.data.table(ind)

  n_sig_raw <- if (is.null(raw)) 0L else nrow(raw)
  n_indep   <- if (is.null(ind)) 0L else nrow(ind)

  cis_raw <- 0L; cis_indep <- 0L
  if (!is.null(raw) && n_sig_raw > 0) {
    raw[, cnum := as.integer(chr)]
    cis_raw <- raw[cnum == gchr & abs(position - gtss) <= WINDOW, .N]
  }
  if (!is.null(ind) && n_indep > 0) {
    ind[, cnum := as.integer(chr)]
    ind_cis <- ind[cnum == gchr & abs(position - gtss) <= WINDOW]
    cis_indep <- nrow(ind_cis)
    if (cis_indep > 0) {
      ind_cis[, gene := g]
      probe_rows[[g]] <- ind_cis
    }
  }
  count_rows[[g]] <- data.table(
    gene = g, prot_a_id = pid, n_sig_raw = n_sig_raw, n_cis_raw = cis_raw,
    n_indep = n_indep, n_cis_indep = cis_indep,
    source = "OpenGWAS prot-a (Sun 2018)", in_panel = "YES",
    note = if (cis_indep == 0) "no cis instrument within 1 Mb of TSS at p<5e-8" else "")
  cat(sprintf("  %-6s %-12s sig_raw=%d cis_raw=%d indep=%d cis_indep=%d\n",
              g, pid, n_sig_raw, cis_raw, n_indep, cis_indep))
}

# ---- record the genes absent from the prot-a panel ----
for (g in not_in_panel) {
  count_rows[[g]] <- data.table(
    gene = g, prot_a_id = "NONE", n_sig_raw = 0L, n_cis_raw = 0L,
    n_indep = 0L, n_cis_indep = 0L,
    source = "OpenGWAS prot-a (Sun 2018)", in_panel = "NO",
    note = "gene not present in the Sun 2018 prot-a protein panel (no prot-a-ID)")
}

counts <- rbindlist(count_rows, use.names = TRUE)
fwrite(counts, counts_path, sep = "\t")
cat(sprintf("Instrument counts -> %s (%d genes)\n", counts_path, nrow(counts)))

# ---- harmonise cis independent instruments to the ARDS outcome ----
if (length(probe_rows) == 0) {
  cat("W0 PROBE: INCOMPLETE - 0 candidate proteins have a cis instrument in prot-a.\n")
  cat("  layer1/iv_count_probe.tsv NOT written. 02_power_probe.R will STOP (by design).\n")
  cat("  This is a REAL finding: prot-a is insufficient for cis-MR on these anchors.\n")
  quit(status = 0)
}

iv <- rbindlist(probe_rows, use.names = TRUE)
cat(sprintf("Total cis independent instruments collected: %d across %d proteins\n",
            nrow(iv), length(probe_rows)))

if (!file.exists(out_path)) {
  stop("Outcome file missing: ", out_path,
       " Download the GWAS Catalog harmonised summary stats first.")
}
out <- fread(out_path, select = c("rsid", "beta", "standard_error", "n"))
setnames(out, c("beta", "standard_error", "n"),
         c("beta_outcome", "se_outcome", "n_outcome"))
setkey(out, rsid)

# rename exposure instrument columns BEFORE the join to avoid name collisions
setnames(iv, c("beta", "se", "eaf", "n"),
         c("beta_exposure", "se_exposure", "eaf_exposure", "n_exposure"))

matched <- out[iv, on = "rsid", nomatch = 0]
probe <- matched[, .(protein = gene, snp = rsid, beta_exposure = beta_exposure,
                     se_exposure = se_exposure, eaf = eaf_exposure, n_exposure = n_exposure,
                     beta_outcome = beta_outcome, se_outcome = se_outcome)]
fwrite(probe, probe_path, sep = "\t")
cat(sprintf("Harmonised probe -> %s (%d instrument rows, %d proteins)\n",
            probe_path, nrow(probe), length(unique(probe$protein))))
cat("Next: Rscript layer1/02_power_probe.R\n")
