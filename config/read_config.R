# config/read_config.R
# UTF-8-safe reader for config/central_config.yaml (Windows-safe).
#
# Why this exists: yaml::read_yaml() calls readLines() using the process locale.
# On Windows R-4.4.3 with a non-UTF-8 locale this emits
#   "invalid input found on input connection" / "incomplete final line"
# and returns a partial config, which SILENTLY breaks Gate A / Gate B and every
# layer script (thresholds become NA). Reading raw bytes and declaring UTF-8
# removes the locale dependency entirely.
#
# Usage (run scripts from the repository root):
#   source("config/read_config.R")
#   cfg <- read_project_config()

read_project_config <- function(path = "config/central_config.yaml") {
  if (!file.exists(path)) stop("Config not found: ", path)
  if (!requireNamespace("yaml", quietly = TRUE)) {
    stop("R package 'yaml' is required to read ", path)
  }
  n <- file.info(path)$size
  txt <- rawToChar(readBin(path, what = "raw", n = n))
  Encoding(txt) <- "UTF-8"
  cfg <- yaml::yaml.load(txt)
  if (is.null(cfg) || !is.list(cfg) || is.null(cfg$gate_a)) {
    stop("Config parsed empty or incomplete: ", path)
  }
  cfg
}
