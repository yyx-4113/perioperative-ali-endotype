# config/coloc_official_combine.R
# ---------------------------------------------------------------------------
# VERBATIM extraction of three internal functions from the OFFICIAL coloc
# source, used ONLY for independent verification of our hand-written Python
# `combine_abf` in config/decode_susie_coloc.py.
#
# Source: chr1swallace/coloc tag v5.2.3, file R/claudia.R
#   https://raw.githubusercontent.com/chr1swallace/coloc/v5.2.3/R/claudia.R
#   sha256 (full file) = cf6af3620cef7d2599757a2b04f7677ca8a4a5211de9367cab8e9961db72c0ee
#   downloaded 2026-11-06
# Extracted functions: logsum (L33-37), logdiff (L48-52), combine.abf (L116-134).
# Function bodies below are copied character-for-character; only the roxygen
# comment blocks between them were omitted.
#
# WHY: coloc / susieR cannot be installed in this sandbox (CRAN index
# unreachable, no Rtools). Sourcing the official function bodies lets
# config/decode_susie_verify.R check our Python implementation against the
# REAL coloc math rather than against another copy of our own code.
#
# NOTE (scope of the verification): this validates the combine.abf step only.
# It does NOT make our SuSiE implementation equivalent to susieR/coloc.susie;
# see W0_PROBE_RESULTS section 14 for the explicit deviations (null_weight,
# fixed tau2 instead of EM, no trim_by_posterior, no null-column rescaling).
# ---------------------------------------------------------------------------

logsum <- function(x) {
    my.max <- max(x)                              ##take out the maximum value in log form
    my.res <- my.max + log(sum(exp(x - my.max )))
    return(my.res)
}

logdiff <- function(x,y) {
    my.max <- max(x,y)                              ##take out the maximum value in log form
    my.res <- my.max + log(exp(x - my.max ) - exp(y-my.max))
    return(my.res)
}

combine.abf <- function(l1, l2, p1, p2, p12, quiet=FALSE) {
    stopifnot(length(l1)==length(l2))
    lsum <- l1 + l2
    lH0.abf <- 0
    lH1.abf <- log(p1) + logsum(l1)
    lH2.abf <- log(p2) + logsum(l2)
    lH3.abf <- log(p1) + log(p2) + logdiff(logsum(l1) + logsum(l2), logsum(lsum))
    lH4.abf <- log(p12) + logsum(lsum)

    all.abf <- c(lH0.abf, lH1.abf, lH2.abf, lH3.abf, lH4.abf)
    my.denom.log.abf <- logsum(all.abf)
    pp.abf <- exp(all.abf - my.denom.log.abf)
    names(pp.abf) <- paste("PP.H", (1:length(pp.abf)) - 1, ".abf", sep = "")
    if(!quiet) {
        print(signif(pp.abf,3))
        print(paste("PP abf for shared variant: ", signif(pp.abf["PP.H4.abf"],3)*100 , '%', sep=''))
    }
    return(pp.abf)
}
