"""
analysis_hybrid.py
==============================================================================
Hybrid Python + R analysis pipeline for the Immigrant Health Curriculum Summit.

Python handles: data loading, cleaning, Likert coding, scipy chi-square, plots.
R handles:      strict Fisher's exact (Monte Carlo) on r x c tables where
                scipy.stats.fisher_exact (2x2 only) cannot be used.

Setup (macOS):
    brew install r              # if you don't already have R
    # No R packages needed -- uses stats::fisher.test from base R.

Run:
    python analysis_hybrid.py

This script reuses the cleaning + coding from analysis.py (imported as module).
For each contingency table where the minimum expected cell count is < 5, it
also runs strict Fisher via R and reports both p-values side by side.
==============================================================================
"""

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Reuse all the data prep + scipy logic from the original script
from analysis import (
    load_and_clean,
    advocacy_chi_square,
    stratified_advocacy,
    topic_questions_binary,
    hypothesis_test_means,
    bh_fdr,
    ADVOCACY_CATS,
    OUTPUT_DIR,
)

R_SCRIPT = Path(__file__).parent / "fisher_strict.R"
TMP_DIR  = OUTPUT_DIR / "_r_tmp"
TMP_DIR.mkdir(exist_ok=True)


# =====================================================================
# R BRIDGE: STRICT FISHER VIA SUBPROCESS
# =====================================================================
def r_available() -> bool:
    """Check whether Rscript is on PATH."""
    return shutil.which("Rscript") is not None


def fisher_strict_r(table: np.ndarray, label: str,
                    row_labels=None, col_labels=None, B: int = 10000) -> dict:
    """
    Run strict Fisher's exact (Monte Carlo) via R for an r x c contingency table.

    Returns dict with: fisher_p, chi_p, cramer_v, n_replicates, total_n.
    On failure (R missing or non-zero exit), returns NaN values + error message.
    """
    if not r_available():
        return {"fisher_p": np.nan, "chi_p": np.nan, "cramer_v": np.nan,
                "error": "Rscript not on PATH -- install R (brew install r)"}

    table = np.asarray(table)
    row_labels = row_labels or [f"row_{i}" for i in range(table.shape[0])]
    col_labels = col_labels or [f"col_{i}" for i in range(table.shape[1])]

    df = pd.DataFrame(table, index=row_labels, columns=col_labels)
    input_path  = TMP_DIR / f"{label}_input.csv"
    output_path = TMP_DIR / f"{label}_result.csv"
    df.to_csv(input_path)

    try:
        proc = subprocess.run(
            ["Rscript", str(R_SCRIPT), str(input_path), str(output_path), str(B)],
            check=True, capture_output=True, text=True,
        )
    except subprocess.CalledProcessError as e:
        return {"fisher_p": np.nan, "chi_p": np.nan, "cramer_v": np.nan,
                "error": f"R exit {e.returncode}: {e.stderr.strip()}"}

    results = pd.read_csv(output_path)
    fisher_row = results[results["method"].str.contains("Fisher")].iloc[0]
    chi_row    = results[results["method"].str.contains("Chi")].iloc[0]
    return {
        "fisher_p":     float(fisher_row["p_value"]),
        "chi_p":        float(chi_row["p_value"]),
        "cramer_v":     float(fisher_row["cramer_v"]),
        "n_replicates": int(fisher_row["n_replicates"]),
        "total_n":      int(fisher_row["total_n"]),
        "stdout":       proc.stdout.strip(),
    }


# =====================================================================
# HYBRID ANALYSIS: SCIPY + R FOR THE KEY TABLES
# =====================================================================
def advocacy_with_r(pre, post, label="overall"):
    """Run scipy chi-square AND strict Fisher (via R) on the advocacy 2x5 table."""
    scipy_result = advocacy_chi_square(pre, post)

    # Reconstruct the 2x5 table for R
    table = np.array([
        [scipy_result[f"pre_{c}"]  for c in ADVOCACY_CATS],
        [scipy_result[f"post_{c}"] for c in ADVOCACY_CATS],
    ])
    r_result = fisher_strict_r(
        table, label=f"advocacy_{label}",
        row_labels=["Pre", "Post"], col_labels=ADVOCACY_CATS,
    )

    return {
        "stratum":     label,
        "pre_n":       scipy_result["pre_n"],
        "post_n":      scipy_result["post_n"],
        "scipy_test":  scipy_result["test"],
        "scipy_p":     scipy_result["p_value"],
        "fisher_p_R":  r_result["fisher_p"],
        "chi_p_R":     r_result["chi_p"],
        "cramer_v":    r_result["cramer_v"],
        "min_expected": scipy_result["min_expected"],
        "r_error":     r_result.get("error"),
    }


def stratified_with_r(pre, post, strat_col):
    levels = sorted(set(pre[strat_col].dropna()) | set(post[strat_col].dropna()))
    rows = []
    for level in levels:
        pre_sub  = pre[pre[strat_col] == level]
        post_sub = post[post[strat_col] == level]
        if len(pre_sub) < 3 or len(post_sub) < 3:
            rows.append({strat_col: level, "pre_n": len(pre_sub), "post_n": len(post_sub),
                         "scipy_p": np.nan, "fisher_p_R": np.nan, "note": "skipped (n<3)"})
            continue
        r = advocacy_with_r(pre_sub, post_sub, label=f"{strat_col}_{level}")
        rows.append({strat_col: level, **{k: r[k] for k in
                     ["pre_n", "post_n", "scipy_p", "fisher_p_R", "chi_p_R",
                      "cramer_v", "min_expected"]}})
    return pd.DataFrame(rows)


# =====================================================================
# MAIN
# =====================================================================
if __name__ == "__main__":
    if not r_available():
        print("WARNING: Rscript not found on PATH. Install R first:")
        print("  macOS:  brew install r")
        print("  Linux:  sudo apt install r-base")
        print("The script will run but the *_R columns will be NaN.\n")

    pre, post = load_and_clean()
    print(f"Pre n = {len(pre)},  Post n = {len(post)}\n")

    # 1. The "wrong" approach for the paper
    print("=" * 70)
    print("1. HYPOTHESIS TEST ON MEANS (the 'wrong' approach for the paper)")
    print("=" * 70)
    h = hypothesis_test_means(pre, post)
    print(f"  Pre  (n={h['pre_n']:>3}): mean = {h['pre_mean']:.3f}, std = {h['pre_std']:.3f}")
    print(f"  Post (n={h['post_n']:>3}): mean = {h['post_mean']:.3f}, std = {h['post_std']:.3f}")
    print(f"  Welch's t = {h['welch_t']:.3f}, p = {h['welch_p']:.4f}")

    # 2. Advocacy overall: scipy + R side-by-side
    print("\n" + "=" * 70)
    print("2. ADVOCACY OVERALL: scipy chi-square + R strict Fisher")
    print("=" * 70)
    a = advocacy_with_r(pre, post, label="overall")
    print(f"  scipy chi-square p   = {a['scipy_p']:.4f}")
    print(f"  R Fisher MC p        = {a['fisher_p_R']:.4f}" if not np.isnan(a['fisher_p_R']) else f"  R Fisher MC p        = (R unavailable: {a['r_error']})")
    print(f"  R chi-square p       = {a['chi_p_R']:.4f}" if not np.isnan(a['chi_p_R']) else "")
    print(f"  Cramer's V           = {a['cramer_v']:.3f}" if not np.isnan(a['cramer_v']) else "")
    pd.DataFrame([a]).to_csv(OUTPUT_DIR / "advocacy_hybrid.csv", index=False)

    # 3. Topic questions: scipy already handles these (binary 2x2 -> Fisher in scipy works)
    print("\n" + "=" * 70)
    print("3. TOPIC QUESTIONS: binary 2x2 tables")
    print("   (scipy.fisher_exact handles these natively -- no R needed)")
    print("=" * 70)
    topic_df = topic_questions_binary(pre, post)
    print(topic_df[["topic", "pre_pct_high", "post_pct_high",
                    "test", "p_value", "p_fdr_bh"]].to_string(index=False))
    topic_df.to_csv(OUTPUT_DIR / "topic_results.csv", index=False)

    # 4. Stratified advocacy: scipy + R
    print("\n" + "=" * 70)
    print("4. ADVOCACY STRATIFIED BY ROLE (with R Fisher MC)")
    print("=" * 70)
    role_df = stratified_with_r(pre, post, "role")
    print(role_df.to_string(index=False))
    role_df.to_csv(OUTPUT_DIR / "advocacy_by_role_hybrid.csv", index=False)

    print("\n" + "=" * 70)
    print("5. ADVOCACY STRATIFIED BY ORGANIZATION (with R Fisher MC)")
    print("=" * 70)
    org_df = stratified_with_r(pre, post, "org")
    print(org_df.to_string(index=False))
    org_df.to_csv(OUTPUT_DIR / "advocacy_by_org_hybrid.csv", index=False)

    print(f"\nResults saved to: {OUTPUT_DIR.resolve()}")
