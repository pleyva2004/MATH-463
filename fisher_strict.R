#!/usr/bin/env Rscript
# fisher_strict.R
# ============================================================================
# Strict Fisher's exact test (Monte Carlo) for r x c contingency tables.
# Fills the gap left by scipy.stats.fisher_exact, which only supports 2x2.
#
# Called from Python via subprocess by analysis.py.
#
# Usage:
#   Rscript fisher_strict.R <input_csv> <output_csv> [B]
#
# Args:
#   input_csv   path to contingency table CSV; first column = row labels
#   output_csv  path to write results CSV
#   B           Monte Carlo replicates (default: 10000)
# ============================================================================

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) {
  stop("Usage: Rscript fisher_strict.R <input_csv> <output_csv> [B]")
}

input_path  <- args[1]
output_path <- args[2]
B           <- if (length(args) >= 3) as.integer(args[3]) else 10000L

# Read contingency table (first column = row labels)
df    <- read.csv(input_path, row.names = 1, check.names = FALSE)
tab   <- as.matrix(df)

# Drop all-zero rows/cols (defensive)
tab <- tab[rowSums(tab) > 0, , drop = FALSE]
tab <- tab[, colSums(tab) > 0, drop = FALSE]

# Strict Fisher's exact via Monte Carlo simulation (Freeman-Halton)
set.seed(42)  # reproducibility
fisher_res <- fisher.test(tab, simulate.p.value = TRUE, B = B)

# Companion chi-square for side-by-side comparison in the paper
chi_res <- suppressWarnings(chisq.test(tab))

# Compute Cramer's V as an effect size
n      <- sum(tab)
chisq  <- as.numeric(chi_res$statistic)
k_min  <- min(nrow(tab), ncol(tab)) - 1
cramer_v <- if (k_min > 0) sqrt(chisq / (n * k_min)) else NA_real_

out <- data.frame(
  method        = c("Fisher's exact (Monte Carlo)", "Chi-square"),
  p_value       = c(fisher_res$p.value, chi_res$p.value),
  statistic     = c(NA, chisq),
  cramer_v      = c(cramer_v, cramer_v),
  n_replicates  = c(B, NA),
  table_rows    = nrow(tab),
  table_cols    = ncol(tab),
  total_n       = n
)

write.csv(out, output_path, row.names = FALSE)
cat(sprintf("Fisher MC p = %.4f   |   chi-square p = %.4f   |   Cramer's V = %.3f   (B = %d, n = %d)\n",
            fisher_res$p.value, chi_res$p.value, cramer_v, B, n))
