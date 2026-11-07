#!/usr/bin/env Rscript
# Batch OFFICIAL coloc.susie verification for ALL 4 SuSiE regions.
#
# The single-region script config/verify_official_coloc_susie.R hard-codes
# CXCL8 (prefix, four output filenames, style filter, "2 / 9" reference).
# This script is the genuinely parameterised counterpart: it reads one
# exported LD + summary-statistic pair per region and runs the REAL CRAN
# coloc 5.2.3 / susieR 0.14.2 implementation on each.
#
#   CXCL8 x Neutrophil_count is retained as a POSITIVE CONTROL: its official
#   max PP.H4 must reproduce the value in layer1/coloc_susie_official_cxcl8.tsv
#   (the 2026-11-07 single-region run, W0_PROBE_RESULTS section 14.1.1).
#
# Outputs (all under layer1/):
#   coloc_susie_official_all_regions.tsv   one row per region, wide comparison
#   coloc_susie_official_all_pairs.tsv    every official CS pair + style join
#   coloc_susie_official_all_cs.tsv       every official credible set
#   coloc_susie_official_all_gate.tsv     explicit assertions
#
# Usage:
#   Rscript config/verify_official_coloc_susie_all.R \
#       C:/Users/Administrator/pa C:/Users/Administrator/w0_rlib

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: verify_official_coloc_susie_all.R <root> [env-dir]")
root <- args[1]
envdir <- if (length(args) >= 2) args[2] else "C:/Users/Administrator/w0_rlib"
.libPaths(c(file.path(envdir, "lib"), .libPaths()))
suppressPackageStartupMessages({ library(coloc); library(susieR); library(data.table) })
L1 <- file.path(root, "layer1")
cat("[all] coloc ", as.character(packageVersion("coloc")),
    " / susieR ", as.character(packageVersion("susieR")), "\n", sep = "")

runsusie <- get("runsusie", asNamespace("coloc"))
style <- fread(file.path(L1, "decode_susie_summary.tsv"))
pp <- fread(file.path(L1, "decode_susie_coloc.tsv"))
lddiag <- fread(file.path(L1, "official_susie_ld_diagnostics.tsv"))
# Named lookups (NOT data.table[i] NSE): inside one_region(), `tag` is also a
# column name, so data.table would resolve it to the column vector.
LDMIN <- setNames(as.list(as.character(lddiag$min_eigenvalue)), lddiag$tag)
LDNEG <- setNames(as.list(as.character(lddiag$n_negative_eigenvalues)), lddiag$tag)

REG <- data.table(
  tag = c("CXCL8", "ENPP2_CRP", "ENPP2_Platelet_count", "CD163_Monocyte_count"),
  gene = c("CXCL8", "ENPP2", "ENPP2", "CD163"),
  outcome_label = c("Neutrophil_count", "CRP", "Platelet_count", "Monocyte_count"),
  prefix = c("official_susie_CXCL8", "official_susie_ENPP2_CRP",
             "official_susie_ENPP2_Platelet_count",
             "official_susie_CD163_Monocyte_count"))

conv <- function(s) {
  if (is.null(s)) return("NO_OBJECT")
  if (!is.null(s[["converged"]])) return(as.character(s[["converged"]][1]))
  if (!is.null(s[["fit"]]) && !is.null(s[["fit"]][["converged"]]))
    return(as.character(s$fit$converged[1]))
  "NOT_REPORTED"
}

norm_snp <- function(x, snps) {
  s <- as.character(x)
  ii <- suppressWarnings(as.integer(s))
  if (!anyNA(ii) && all(ii >= 1L) && all(ii <= length(snps))) snps[ii] else s
}

one_region <- function(tag, g, lab, prefix) {
  cat("\n[all] === ", tag, " ===\n", sep = "")
  fp <- file.path(L1, prefix)
  d <- fread(paste0(fp, "_data.tsv"))
  p <- nrow(d)
  raw <- readBin(paste0(fp, "_LD.bin"), what = "double", n = p * p)
  if (length(raw) != p * p) stop(tag, ": LD.bin truncated")
  LD <- matrix(raw, nrow = p, byrow = TRUE)
  dimnames(LD) <- list(d$snp, d$snp)
  ldkey <- if (identical(tag, "CXCL8")) "CXCL8_Neutrophil_count" else tag
  ld_min <- unname(unlist(LDMIN[ldkey]))
  ld_neg <- unname(unlist(LDNEG[ldkey]))
  if (is.null(ld_min)) stop(tag, ": missing LD diagnostics row for ", ldkey)
  cat("[all] p=", p, " N1=", d$n1[1], " N2=", d$n2[1],
      " minEig=", ld_min, "\n", sep = "")

  mk <- function(b, v, N) list(beta = b, varbeta = v, LD = LD, snp = d$snp,
                              N = N, type = "quant", sdY = 1)
  sargs <- list(L = 10, coverage = 0.95, max_iter = 100)
  err <- character(0)
  s1 <- tryCatch(do.call(runsusie, c(list(d = mk(d$beta1, d$varbeta1, d$n1[1]),
                                          suffix = 1), sargs)),
                 error = function(e) { err <<- c(err, paste0("pQTL:", conditionMessage(e))); NULL })
  s2 <- tryCatch(do.call(runsusie, c(list(d = mk(d$beta2, d$varbeta2, d$n2[1]),
                                          suffix = 2), sargs)),
                 error = function(e) { err <<- c(err, paste0("outcome:", conditionMessage(e))); NULL })
  ncs1 <- if (is.null(s1)) 0L else length(s1$sets$cs)
  ncs2 <- if (is.null(s2)) 0L else length(s2$sets$cs)
  c1 <- if (is.null(s1)) "NO_OBJECT" else conv(s1)
  c2 <- if (is.null(s2)) "NO_OBJECT" else conv(s2)
  cat("[all] official CS: pQTL=", ncs1, " outcome=", ncs2,
      " converged=", c1, "/", c2, "\n", sep = "")

  # ---- export official credible sets (also when one side has none) ----
  cs1 <- if (ncs1) lapply(s1$sets$cs, norm_snp, snps = d$snp) else list()
  cs2 <- if (ncs2) lapply(s2$sets$cs, norm_snp, snps = d$snp) else list()
  csidx1 <- if (ncs1) s1$sets$cs_index else integer(0)
  csidx2 <- if (ncs2) s2$sets$cs_index else integer(0)
  csdump <- rbindlist(c(
    lapply(seq_along(cs1), function(i) data.table(
      tag = tag, trait = "pQTL", cs_index = csidx1[i], size = length(cs1[[i]]),
      snps = paste(cs1[[i]], collapse = ","))),
    lapply(seq_along(cs2), function(i) data.table(
      tag = tag, trait = "outcome", cs_index = csidx2[i], size = length(cs2[[i]]),
      snps = paste(cs2[[i]], collapse = ",")))))

  sm <- NULL
  if (ncs1 > 0L && ncs2 > 0L) {
    sm <- tryCatch(as.data.table(coloc::coloc.susie(
      s1, s2, p1 = 1e-4, p2 = 1e-4, p12 = 5e-6)$summary),
      error = function(e) { err <<- c(err, paste0("coloc.susie:", conditionMessage(e))); NULL })
  }
  if (!is.null(sm) && !("PP.H4.abf" %in% names(sm)))
    err <- c(err, "coloc.susie summary missing PP.H4.abf")

  # ---- style reference (exclude prior-sensitivity rows) ----
  sty <- style[gene == g & outcome_label == lab & verdict != "PRIOR_SENSITIVITY"]
  if (nrow(sty) == 0) sty <- style[gene == g & outcome_label == lab][1]
  sty_h4 <- suppressWarnings(as.numeric(sty[1]$PP_H4_susie_max))
  sty_h3 <- suppressWarnings(as.numeric(sty[1]$PP_H3_susie_max))
  sty_verdict <- as.character(sty[1]$verdict)

  # ---- per-CS-pair comparison ----
  pairdiff <- NULL
  if (!is.null(sm) && nrow(sm) > 0 && "PP.H4.abf" %in% names(sm)) {
    off <- sm[, .(tag = tag, idx1, idx2, hit1, hit2,
                  PP_H3_official = PP.H3.abf, PP_H4_official = PP.H4.abf)]
    off[, `:=`(cs_i = idx1 - 1L, cs_j = idx2 - 1L)]
    styall <- pp[gene == g & outcome_label == lab,
                 .(cs_i, cs_j, PP_H3_style = PP_H3, PP_H4_style = PP_H4,
                   hit1_s = hit1, hit2_s = hit2)]
    pairdiff <- merge(off, styall, by = c("cs_i", "cs_j"), all.x = TRUE)
    pairdiff[, `:=`(diff_H4 = PP_H4_official - PP_H4_style,
                    hit1_match = !is.na(hit1_s) & hit1 == hit1_s,
                    hit2_match = !is.na(hit2_s) & hit2 == hit2_s)]
    setorder(pairdiff, -PP_H4_official)
  }

  h4o <- if (!is.null(pairdiff) && nrow(pairdiff)) max(pairdiff$PP_H4_official) else NA_real_
  h3o <- if (!is.null(pairdiff) && nrow(pairdiff)) max(pairdiff$PP_H3_official) else NA_real_
  npair <- if (!is.null(pairdiff)) nrow(pairdiff) else 0L
  naligned <- if (!is.null(pairdiff)) sum(!is.na(pairdiff$PP_H4_style)) else 0L
  maxpairdiff <- if (naligned) max(abs(pairdiff$diff_H4[!is.na(pairdiff$diff_H4)])) else NA_real_
  hitmatch <- if (naligned) all(pairdiff$hit1_match[!is.na(pairdiff$PP_H4_style)]) &&
    all(pairdiff$hit2_match[!is.na(pairdiff$PP_H4_style)]) else NA

  best_h1 <- best_h2 <- shared <- "NONE"
  nshared <- 0L
  if (!is.null(pairdiff) && nrow(pairdiff)) {
    b <- pairdiff[1]
    best_h1 <- as.character(b$hit1); best_h2 <- as.character(b$hit2)
    bi <- which(csidx1 == b$idx1); bj <- which(csidx2 == b$idx2)
    if (length(bi) == 1 && length(bj) == 1) {
      shared <- intersect(cs1[[bi]], cs2[[bj]])
      nshared <- length(shared)
    }
  }

  if (ncs1 == 0L || ncs2 == 0L) verdict <- "INDETERMINATE_no_credible_set_official"
  else if (is.na(h4o)) verdict <- "OFFICIAL_RUN_FAILED"
  else if (h4o >= 0.5 && !is.na(sty_h4) && sty_h4 >= 0.5) verdict <- "H4_CONFIRMED_by_official"
  else if (h4o >= 0.5 && (is.na(sty_h4) || sty_h4 < 0.5)) verdict <- "H4_NEWLY_SUPPORTED_REVISION_REQUIRED"
  else if (h4o < 0.5 && !is.na(sty_h4) && sty_h4 >= 0.5) verdict <- "H4_NOT_CONFIRMED_REVISION_REQUIRED"
  else if (h4o < 0.5 && h3o >= 0.5 && !is.na(sty_h3) && sty_h3 >= 0.5)
    verdict <- "H3_CONFIRMED_by_official_no_H4"
  else verdict <- "NO_H4_IN_EITHER_official_and_style"

  cat("[all] official max PP.H4=", format(h4o, digits = 8),
      " | style max PP.H4=", format(sty_h4, digits = 8),
      " | pairs=", npair, " aligned=", naligned, "\n", sep = "")
  cat("[all] best hit1=", best_h1, " hit2=", best_h2,
      " shared=", if (nshared) paste(shared, collapse = ",") else "NONE", "\n", sep = "")
  cat("[all] verdict=", verdict, " (style: ", sty_verdict, ")\n", sep = "")

  row <- data.table(
    tag = tag, gene = g, outcome_label = lab, p_snp = p,
    n1 = d$n1[1], n2 = d$n2[1],
    official_n_CS_pQTL = ncs1, official_n_CS_outcome = ncs2,
    converged_pQTL = c1, converged_outcome = c2,
    official_n_pairs = npair,
    official_max_PP_H3 = h3o, official_max_PP_H4 = h4o,
    official_best_hit1 = best_h1, official_best_hit2 = best_h2,
    official_best_pair_shared_snps = if (nshared) paste(shared, collapse = ",") else "NONE",
    official_best_pair_intersection_size = nshared,
    style_n_CS_pQTL = suppressWarnings(as.integer(sty[1]$n_cs_pQTL)),
    style_n_CS_outcome = suppressWarnings(as.integer(sty[1]$n_cs_outcome)),
    style_max_PP_H4 = sty_h4, style_max_PP_H3 = sty_h3,
    style_verdict = sty_verdict,
    abs_diff_max_PP_H4 = if (!is.na(h4o) && !is.na(sty_h4)) abs(h4o - sty_h4) else NA_real_,
    n_aligned_pairs = naligned,
    max_abs_diff_H4_pair = maxpairdiff,
    # NOTE: this compares hit LABELS under the naive (idx-1) index alignment.
    # It is NOT a statement that the CS are different signals: the official
    # and re-implemented runs number/lead-label their CS differently. Set-level
    # equivalence is proved independently by config/verify_official_cs_overlap.py.
    hit_labels_match_by_index = if (is.na(hitmatch)) "NA" else as.character(hitmatch),
    ld_min_eigenvalue = ld_min,
    ld_negative_eigenvalues = ld_neg,
    errors = if (length(err)) paste(err, collapse = " | ") else "",
    verdict = verdict)
  list(row = row, pairs = pairdiff, cs = csdump)
}

res <- lapply(seq_len(nrow(REG)), function(i)
  one_region(REG$tag[i], REG$gene[i], REG$outcome_label[i], REG$prefix[i]))
regions <- rbindlist(lapply(res, `[[`, "row"))
pairs <- rbindlist(lapply(res, `[[`, "pairs"), fill = TRUE)
cs <- rbindlist(lapply(res, `[[`, "cs"), fill = TRUE)
fwrite(regions, file.path(L1, "coloc_susie_official_all_regions.tsv"), sep = "\t")
fwrite(pairs, file.path(L1, "coloc_susie_official_all_pairs.tsv"), sep = "\t")
fwrite(cs, file.path(L1, "coloc_susie_official_all_cs.tsv"), sep = "\t")

###############################################################################
# Explicit assertions (do NOT silently pass a failed control)
###############################################################################
old <- fread(file.path(L1, "coloc_susie_official_cxcl8.tsv"))
old_h4 <- max(as.numeric(old[["PP.H4.abf"]]))
cx <- regions[tag == "CXCL8"]
maxpair <- max(regions$max_abs_diff_H4_pair, na.rm = TRUE)
gate <- data.table(
  check = c("official_coloc_version", "official_susieR_version",
            "n_regions_run", "positive_control_CXCL8_H4_reproduced",
            "positive_control_abs_diff", "positive_control_hit_labels_match",
            "max_pair_H4_diff_all_regions", "no_H4_verdict_reversal",
            "all_regions_have_rows", "no_official_run_errors"),
  value = c(as.character(packageVersion("coloc")),
            as.character(packageVersion("susieR")),
            as.character(nrow(regions)),
            as.character(abs(cx$official_max_PP_H4 - old_h4) < 1e-9),
            format(abs(cx$official_max_PP_H4 - old_h4), digits = 6),
            as.character(cx$hit_labels_match_by_index),
            format(maxpair, digits = 6),
            as.character(!any(grepl("REVISION_REQUIRED", regions$verdict))),
            as.character(nrow(regions) == 4L),
            as.character(all(regions$errors == ""))),
  expected = c("5.2.3", "0.14.2", "4", "TRUE", "<1e-9", "TRUE",
               "<0.01", "TRUE", "TRUE", "TRUE"))
gate[, pass := mapply(function(v, e) {
  if (e == "5.2.3" || e == "0.14.2" || e == "4") return(v == e)
  if (e == "<1e-9") return(as.numeric(v) < 1e-9)
  if (e == "<0.01") return(as.numeric(v) < 0.01)
  v == e
}, value, expected)]
fwrite(gate, file.path(L1, "coloc_susie_official_all_gate.tsv"), sep = "\t")
cat("\n[all] === GATE ===\n")
print(gate)
if (!all(gate$pass)) stop("[all] GATE FAILED")
cat("[all] GATE PASS; DONE\n")
