# FINAL 2026-12-01 — generate the three manuscript figures from artifacts.
# Base R graphics only (no ggplot dependency). Run from project root; if the
# path contains non-ASCII characters set W0_ROOT to an ASCII junction.
#   W0_ROOT=C:/Users/Administrator/w0_manuscript_root Rscript draft/config/draw_figures.R
#
# Two outputs per figure, same drawing code:
#   *.png  150 dpi, 1500 px wide  -- repository/README view, unchanged since 2026-11-30
#   Fig*.tif  300 dpi, 2250 px wide -- PLOS ONE upload (TIFF, 300-600 dpi, 789-2250 px)
# Refactoring the drawing code into functions must not change a single pixel of
# the PNGs: after an edit, re-run and confirm the six PNG hashes are unchanged.
suppressPackageStartupMessages(library(data.table))
ROOT <- Sys.getenv("W0_ROOT", unset = getwd())
FIG <- file.path(ROOT, "draft", "manuscript", "figures")
dir.create(FIG, recursive = TRUE, showWarnings = FALSE)
rd <- function(f) fread(file.path(ROOT, f), sep = "\t", colClasses = "character")

# ---------------------------------------------------------------- Figure 1
fig1 <- function() {
  par(mar = c(1, 1, 3, 1))
  plot(0, 0, type = "n", xlim = c(0, 10), ylim = c(0, 10), axes = FALSE,
       xlab = "", ylab = "", main = "Analysis flow and claim boundaries")
  dbox <- function(x0, y0, x1, y1, txt, fill, border = "grey30", cex = 0.72, lty = 1) {
    rect(x0, y0, x1, y1, col = fill, border = border, lwd = 1.4, lty = lty)
    text((x0 + x1) / 2, (y0 + y1) / 2, txt, cex = cex, col = "grey10")
  }
  arw <- function(x0, y0, x1, y1, col = "grey35")
    arrows(x0, y0, x1, y1, length = 0.09, col = col, lwd = 1.3)
  # inputs
  dbox(0.3, 8.5, 3.1, 9.6,
      "deCODE plasma pQTL\n19 LD-clumped cis leads\n8 MR-eligible proteins",
      "#e8f1fb")
  dbox(6.9, 8.5, 9.7, 9.6,
      "ARDS GWAS GCST90700332\n716 cases / 4,399 controls\nK = 0.139980",
      "#e8f1fb")
  # layer 1
  dbox(0.3, 6.5, 9.7, 8.0,
      paste("LAYER 1 (public summary data)  |  primary MR: 8/8 proteins null;",
            "min detectable OR 1.894674  |  9/9 ARDS coloc INDETERMINATE",
            "4 outcome-selected regions re-tested with official coloc 5.2.3 / susieR 0.14.2",
            sep = "\n"),
      "#fdf3e0")
  arw(1.7, 8.5, 1.7, 8.0); arw(8.3, 8.5, 8.3, 8.0)
  # layer 2
  dbox(0.3, 4.5, 9.7, 6.0,
      paste("LAYER 2 (public GEO transcriptomes)  |  CPB GSE143780: 5 patients, 10 paired samples",
            "OLV: 7 GSE, 6 included  |  GO-BP Jaccard 0.265928, 10,000 permutations, p <= 1e-4",
            "timepoint-matched Jaccard 0.0741325; 2 matching sensitivities NOT EXECUTABLE",
            sep = "\n"),
      "#eaf6ea")
  arw(5, 6.5, 5, 6.0)
  # layer 3
  dbox(0.3, 2.7, 9.7, 4.0,
      paste("LAYER 3 (MIMIC-IV)  |  LOCKED: credentialing declined 2026-11-17; no DUA;",
            "no MIMIC-IV data, no clinical clustering, no Berlin phenotyping, no CAPS validation.",
            sep = "\n"),
      "#f0f0f0", border = "grey55", lty = 2)
  arw(5, 4.5, 5, 4.0, col = "grey60")
  # claim boundary
  dbox(0.3, 0.6, 9.7, 2.2,
      paste("CLAIM BOUNDARY  |  Primary question reformulated POST HOC (2026-11-08).",
            "One shared credible-set pair at CXCL8-neutrophil count (PP.H4 = 0.968145);",
            "the same region also carries H3 signals; the endpoint is NOT ARDS.",
            "All findings hypothesis-generating / methodological. No confirmatory claim.",
            sep = "\n"),
      "#fbeaea", border = "#a33", cex = 0.70)
}

# ---------------------------------------------------------------- Figure 2
pairs <- rd("layer1/coloc_susie_official_all_pairs.tsv")
cx <- pairs[tag == "CXCL8"]
ci <- as.integer(cx$cs_i); cj <- as.integer(cx$cs_j)
ui <- sort(unique(ci)); uj <- sort(unique(cj))
mk <- function(val) {
  m <- matrix(NA_real_, nrow = length(ui), ncol = length(uj))
  for (k in seq_len(nrow(cx)))
    m[match(ci[k], ui), match(cj[k], uj)] <- as.numeric(val[k])
  m
}
h3 <- mk(cx$PP_H3_official); h4 <- mk(cx$PP_H4_official)
cols <- colorRampPalette(c("#ffffff", "#ffd9a0", "#e8663a", "#8b1a1a"))(64)

# label_cex is a device parameter, not content: the 150 dpi PNG keeps 0.62
# (7.4 pt at 10 in wide), while the 300 dpi TIFF, printed at 7.5 in, needs
# >= 8 pt to meet the PLOS figure text-size requirement.
fig2 <- function(label_cex = 0.62) {
  par(mfrow = c(2, 1), mar = c(3.2, 4.0, 2.4, 1.2))
  for (z in list(list(h3, "(A) Official PP.H3 by credible-set pair (CXCL8 x neutrophil count)"),
                 list(h4, "(B) Official PP.H4 by credible-set pair (18 pairs; shared pair CS1 x CS5)"))) {
    m <- z[[1]]
    image(seq_len(ncol(m)), seq_len(nrow(m)), t(m[nrow(m):1, , drop = FALSE]),
          col = cols, zlim = c(0, 1), axes = FALSE, xlab = "outcome credible set (cs_j)",
          ylab = "pQTL credible set (cs_i)", main = z[[2]])
    axis(1, at = seq_len(ncol(m)), labels = uj, cex.axis = 0.8)
    axis(2, at = seq_len(nrow(m)), labels = rev(ui), cex.axis = 0.8)
    for (r in seq_len(nrow(m))) for (c in seq_len(ncol(m))) {
      v <- m[r, c]
      if (!is.na(v)) text(c, nrow(m) - r + 1, sprintf("%.2f", v),
                          cex = label_cex, col = if (v > 0.6) "white" else "grey15")
    }
    box()
  }
}

# ---------------------------------------------------------------- Figure 3
ov <- rd("layer2/overlap_permutation.tsv")
gv <- function(a, m) as.numeric(ov[analysis == a & metric == m]$value[1])
vals <- c(Primary = gv("main", "jaccard_observed"),
          `Timepoint-matched` = gv("timepoint_matched", "jaccard"),
          `Platform-matched` = gv("platform_matched", "jaccard"),
          `Drop GSE9368` = gv("drop_GSE9368_same_study_as_GSE9314", "jaccard"))
nperm <- gv("main", "n_permutations")

fig3 <- function() {
  par(mar = c(7.2, 11.5, 3.0, 1.5))
  bp <- barplot(vals, horiz = TRUE,
                col = c("#c0392b", "#7f8c8d", "#7f8c8d", "#7f8c8d"),
                border = NA, names.arg = rep("", length(vals)),
                xlim = c(0, max(vals) * 1.45),
                xlab = "GO-BP term-set Jaccard (observed overlap)",
                main = "Two-arm transcriptomic overlap: primary estimate and executed sensitivities")
  axis(2, at = bp, labels = names(vals), las = 1, cex.axis = 0.85, lty = 0)
  text(vals, bp, labels = sprintf("%.4f", vals), pos = 4, cex = 0.85, xpd = TRUE)
  abline(v = 0, lty = 2, col = "grey25", lwd = 1.3)
  mtext(sprintf(paste("Null summary only: median 0, 95%% CI [0, 0]; %d size-matched permutations,",
                      "seed 20261107; permutation p <= 1e-4 (resolution floor)."),
                as.integer(nperm)),
        side = 1, line = 3.8, cex = 0.70, col = "grey25")
  mtext("Full null distribution NOT retained (no density drawn). Tissue/cell and species matching: NOT EXECUTABLE.",
        side = 1, line = 4.8, cex = 0.70, col = "grey25")
}

# ---------------------------------------------------------------- render
SPEC <- list(
  list(k = 1, fn = fig1, w = 1050 / 1500, tif = function() fig1()),
  list(k = 2, fn = fig2, w = 900 / 1500, tif = function() fig2(label_cex = 0.67)),
  list(k = 3, fn = fig3, w = 950 / 1500, tif = function() fig3())
)
for (s in SPEC) {
  png(file.path(FIG, sprintf("figure%d_%s.png", s$k,
                             c("flow_and_claim_boundaries", "cxcl8_credible_set_pairs",
                               "jaccard_and_sensitivities")[s$k])),
      width = 1500, height = round(1500 * s$w), res = 150)
  s$fn()
  dev.off()
}

# PLOS ONE upload copies: TIFF, 300 dpi, 2250 px wide (the journal's maximum),
# named to match the Fig labels used in the citations and captions.
for (s in SPEC) {
  tiff(file.path(FIG, sprintf("Fig%d.tif", s$k)),
       width = 2250, height = round(2250 * s$w), units = "px", res = 300,
       compression = "lzw", type = "cairo")
  s$tif()
  dev.off()
}

for (k in seq_len(3)) {
  src <- dir(FIG, pattern = sprintf("^figure%d_.*\\.png$", k), full.names = TRUE)[1]
  dst <- file.path(FIG, sprintf("Fig%d.png", k))
  file.copy(src, dst, overwrite = TRUE)
}

cat("Figures written:\n")
for (f in list.files(FIG, pattern = "\\.(png|tif)$", full.names = TRUE))
  cat(sprintf("  %s  (%d bytes)\n", basename(f), file.size(f)))
