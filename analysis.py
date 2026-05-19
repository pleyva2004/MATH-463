"""
Immigrant Health Curriculum Summit: Pre/Post Survey Analysis
============================================================
Statistical methods: Chi-square test of independence, Fisher's exact test

Analysis goals:
  1. Detect change in distribution patterns between pre- and post-survey responses
  2. Stratify by organization and role
  3. Demonstrate why hypothesis testing on means is inappropriate for this data

Sections (designed to be run as one script or block by block):
  1. Load & clean data
  2. The "wrong" approach: hypothesis test on means (for the case study paper)
  3. The right approach: Chi-square / Fisher on the advocacy question
  4. Topic questions (binary collapse to bridge frequency<->comfort scales)
  5. Stratified analyses (by role, by organization)
  6. Plots for slides

Run: python analysis.py
"""

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

warnings.filterwarnings("ignore", category=FutureWarning)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# =====================================================================
# CONFIGURATION
# =====================================================================
_PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = _PROJECT_DIR / "Pre-and_Post_Surveys_Summit.xlsx"
OUTPUT_DIR = _PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# Numeric coding (ordered Likert -> integer)
# Pre frequency scale (4 levels)
PRE_FREQ_MAP = {"Never": 0, "Sometimes": 1, "Often": 2, "Always": 3}
# Post comfort scale (5 levels -- includes "Slightly" that was missing from the Google Doc)
POST_COMFORT_MAP = {
    "Not at all": 0, "Slightly": 1, "Somewhat": 2, "Very": 3, "Extremely": 4,
}

# Binary collapse for pre-vs-post comparison on topic questions
# (pre uses frequency, post uses comfort -- binary collapse normalizes them)
PRE_FREQ_BINARY = {"Never": 0, "Sometimes": 0, "Often": 1, "Always": 1}
POST_COMFORT_BINARY = {
    "Not at all": 0, "Slightly": 0, "Somewhat": 0, "Very": 1, "Extremely": 1,
}

TOPICS = [
    "Food Access", "Housing", "Household Income",
    "Access to Education/ Enrollment in School",
    "Legal Status", "Immigration Journey",
    "Mental Health as it relates to immigration",
    "Language Difficulty", "N/A",
]

ADVOCACY_CATS = ["Not at all", "Slightly", "Somewhat", "Very", "Extremely"]


# =====================================================================
# UTILITIES
# =====================================================================
def find_col(df, *terms):
    """Find column whose name contains all given substrings (case-insensitive)."""
    for col in df.columns:
        if all(t.lower() in col.lower() for t in terms):
            return col
    raise KeyError(f"No column matching: {terms}")


def recode_org(value):
    """Collapse free-text organization to 4 categories per the Subdivided scheme."""
    if not isinstance(value, str):
        return np.nan
    v = value.strip().lower()
    if "joseph" in v:
        return "St. Joseph's Hospital"
    if "another" in v and ("hospital" in v or "nj" in v):
        return "Another Hospital"
    if any(k in v for k in [
        "local/state", "community", "school", "advocacy", "non profit",
        "social services", "spann", "span", "acf", "advocare",
        "global medical", "preparedness", "center for family",
    ]):
        return "Community Partner"
    return "Other organization"


def recode_role(value):
    """Collapse free-text role to 4 categories per the Subdivided scheme."""
    if not isinstance(value, str):
        return np.nan
    v = value.strip().lower()
    if any(k in v for k in ["pgy", "resident", "future resident"]):
        return "Resident"
    if "attending" in v:
        return "Attending Physician"
    if "community partner" in v:
        return "Community Partner"
    return "Other medical professional"


def contingency_test(table):
    """
    Chi-square if all expected counts >= 5, else Fisher's exact (2x2 only in scipy).
    For >2x2 sparse tables, scipy lacks Freeman-Halton -- falls back to chi-square
    with a flag. Use R::fisher.test(simulate.p.value=TRUE) via rpy2 for strict Fisher.
    """
    table = np.asarray(table, dtype=float)
    if table.shape[0] < 2 or table.shape[1] < 2:
        return {"test": "insufficient", "statistic": np.nan, "p_value": np.nan,
                "min_expected": np.nan, "n": int(table.sum())}

    # Drop empty rows/cols
    keep_rows = table.sum(axis=1) > 0
    keep_cols = table.sum(axis=0) > 0
    table = table[keep_rows][:, keep_cols]
    if table.shape[0] < 2 or table.shape[1] < 2:
        return {"test": "empty after pruning", "statistic": np.nan, "p_value": np.nan,
                "min_expected": np.nan, "n": int(table.sum())}

    chi2, p_chi, dof, expected = stats.chi2_contingency(table)
    min_exp = float(expected.min())

    if min_exp >= 5:
        return {"test": "chi-square", "statistic": float(chi2), "p_value": float(p_chi),
                "min_expected": min_exp, "n": int(table.sum()), "dof": int(dof)}

    if table.shape == (2, 2):
        odds, p_fish = stats.fisher_exact(table)
        return {"test": "fisher_exact (2x2)", "statistic": float(odds),
                "p_value": float(p_fish), "min_expected": min_exp, "n": int(table.sum())}

    # >2x2 with sparse cells: scipy doesn't support Freeman-Halton.
    # Flagging the sparsity issue; for strict Fisher use rpy2 + R fisher.test.
    return {"test": "chi-square (sparse - prefer R::fisher.test)",
            "statistic": float(chi2), "p_value": float(p_chi),
            "min_expected": min_exp, "n": int(table.sum()), "dof": int(dof)}


def bh_fdr(pvals):
    """Benjamini-Hochberg FDR adjustment."""
    p = np.asarray(pvals, dtype=float)
    valid = ~np.isnan(p)
    out = np.full_like(p, np.nan)
    if valid.sum() == 0:
        return out
    pv = p[valid]
    n = len(pv)
    order = np.argsort(pv)
    ranks = np.empty_like(order)
    ranks[order] = np.arange(1, n + 1)
    adj = pv * n / ranks
    # enforce monotonicity from the largest p downward
    sorted_idx = order[::-1]
    cummin = 1.0
    for i in sorted_idx:
        cummin = min(cummin, adj[i])
        adj[i] = cummin
    out[valid] = adj
    return out


# =====================================================================
# 1. LOAD AND CLEAN
# =====================================================================
def load_and_clean():
    pre = pd.read_excel(DATA_PATH, sheet_name="Pre")
    post = pd.read_excel(DATA_PATH, sheet_name="Post")

    # Drop sentinel "Subdivided" rows at the bottom of each sheet
    for df in (pre, post):
        first_col = df.columns[0]
        mask = df[first_col].astype(str).str.contains("Subdivided", na=False)
        df.drop(df[mask].index, inplace=True)

    pre["org"] = pre["I am from:"].apply(recode_org)
    pre["role"] = pre["Which best describes you?"].apply(recode_role)
    post["org"] = post["I am from:"].apply(recode_org)
    post["role"] = post["Which best describes you?"].apply(recode_role)

    return pre.reset_index(drop=True), post.reset_index(drop=True)


# =====================================================================
# 2. THE "WRONG" APPROACH: HYPOTHESIS TEST ON MEANS
#    For the paper's "what if we treated this as continuous" section.
# =====================================================================
def hypothesis_test_means(pre, post):
    pre_col = find_col(pre, "How comfortable", "advocating")
    post_col = find_col(post, "After the Summit", "advocating")

    pre_num = pre[pre_col].map(POST_COMFORT_MAP).dropna()
    post_num = post[post_col].map(POST_COMFORT_MAP).dropna()

    t_stat, p_val = stats.ttest_ind(post_num, pre_num, equal_var=False)

    return {
        "pre_n": len(pre_num),
        "pre_mean": float(pre_num.mean()),
        "pre_std": float(pre_num.std()),
        "post_n": len(post_num),
        "post_mean": float(post_num.mean()),
        "post_std": float(post_num.std()),
        "welch_t": float(t_stat),
        "welch_p": float(p_val),
    }


# =====================================================================
# 3. CHI-SQUARE / FISHER ON ADVOCACY QUESTION
#    Same 5-point comfort scale on both surveys -- the cleanest comparison.
# =====================================================================
def advocacy_chi_square(pre, post):
    pre_col = find_col(pre, "How comfortable", "advocating")
    post_col = find_col(post, "After the Summit", "advocating")

    pre_counts = pre[pre_col].value_counts().reindex(ADVOCACY_CATS, fill_value=0)
    post_counts = post[post_col].value_counts().reindex(ADVOCACY_CATS, fill_value=0)

    table = np.array([pre_counts.values, post_counts.values])
    result = contingency_test(table)
    result["pre_n"] = int(pre_counts.sum())
    result["post_n"] = int(post_counts.sum())
    for cat in ADVOCACY_CATS:
        result[f"pre_{cat}"] = int(pre_counts.loc[cat])
        result[f"post_{cat}"] = int(post_counts.loc[cat])
    return result


# =====================================================================
# 4. TOPIC QUESTIONS (BINARY COLLAPSED)
#    Pre frequency (Often/Always vs rest) vs Post comfort (Very/Extremely vs rest).
#    Binary collapse normalizes the frequency-vs-comfort scale mismatch.
# =====================================================================
def topic_questions_binary(pre, post):
    results = []
    for topic in TOPICS:
        try:
            pre_col = find_col(pre, "how often do you discuss", f"[{topic}]")
            post_col = find_col(post, "After the Summit", "comfortable", f"[{topic}]")
        except KeyError:
            continue

        pre_bin = pre[pre_col].map(PRE_FREQ_BINARY).dropna()
        post_bin = post[post_col].map(POST_COMFORT_BINARY).dropna()

        pre_high = int(pre_bin.sum())
        pre_low = int(len(pre_bin) - pre_high)
        post_high = int(post_bin.sum())
        post_low = int(len(post_bin) - post_high)

        table = np.array([[pre_low, pre_high], [post_low, post_high]])
        r = contingency_test(table)
        r.update({
            "topic": topic.strip(),
            "pre_low": pre_low, "pre_high": pre_high,
            "post_low": post_low, "post_high": post_high,
            "pre_pct_high": pre_high / max(pre_high + pre_low, 1) * 100,
            "post_pct_high": post_high / max(post_high + post_low, 1) * 100,
        })
        results.append(r)

    df = pd.DataFrame(results)
    df["p_fdr_bh"] = bh_fdr(df["p_value"].values)
    return df


# =====================================================================
# 5. STRATIFIED ANALYSIS
# =====================================================================
def stratified_advocacy(pre, post, strat_col):
    levels = sorted(set(pre[strat_col].dropna()) | set(post[strat_col].dropna()))
    results = []
    for level in levels:
        pre_sub = pre[pre[strat_col] == level]
        post_sub = post[post[strat_col] == level]
        if len(pre_sub) < 3 or len(post_sub) < 3:
            results.append({
                strat_col: level, "pre_n": len(pre_sub), "post_n": len(post_sub),
                "test": "skipped (n<3)", "statistic": np.nan, "p_value": np.nan,
                "min_expected": np.nan,
            })
            continue
        r = advocacy_chi_square(pre_sub, post_sub)
        results.append({
            strat_col: level, "pre_n": r["pre_n"], "post_n": r["post_n"],
            "test": r["test"], "statistic": r["statistic"],
            "p_value": r["p_value"], "min_expected": r["min_expected"],
        })
    return pd.DataFrame(results)


# =====================================================================
# 6. PLOTS FOR SLIDES
# =====================================================================
def plot_advocacy_distribution(advocacy_result, save_path):
    """Side-by-side bar chart of pre vs post distribution on the advocacy question."""
    pre_pcts = [advocacy_result[f"pre_{c}"] / advocacy_result["pre_n"] * 100 for c in ADVOCACY_CATS]
    post_pcts = [advocacy_result[f"post_{c}"] / advocacy_result["post_n"] * 100 for c in ADVOCACY_CATS]

    x = np.arange(len(ADVOCACY_CATS))
    width = 0.38
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x - width / 2, pre_pcts, width, label=f"Pre (n={advocacy_result['pre_n']})", color="#6b9bd1")
    ax.bar(x + width / 2, post_pcts, width, label=f"Post (n={advocacy_result['post_n']})", color="#e07b5b")
    ax.set_xticks(x)
    ax.set_xticklabels(ADVOCACY_CATS)
    ax.set_ylabel("Percent of respondents (%)")
    ax.set_title("Comfort Advocating on Community Level: Pre vs Post Summit")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()


def plot_topic_results(topic_df, save_path):
    """Pre vs post % 'high response' across the 9 topic questions."""
    df = topic_df.sort_values("post_pct_high", ascending=True)
    y = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(y - 0.2, df["pre_pct_high"], 0.4, label="Pre: % Often/Always", color="#6b9bd1")
    ax.barh(y + 0.2, df["post_pct_high"], 0.4, label="Post: % Very/Extremely", color="#e07b5b")
    ax.set_yticks(y)
    ax.set_yticklabels(df["topic"])
    ax.set_xlabel("Percent (%)")
    ax.set_title("Topic Discussions: Pre Frequency vs Post Comfort (binary collapsed)")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()


# =====================================================================
# MAIN
# =====================================================================
if __name__ == "__main__":
    print("=" * 70)
    print("IMMIGRANT HEALTH CURRICULUM SUMMIT: PRE/POST SURVEY ANALYSIS")
    print("=" * 70)

    pre, post = load_and_clean()
    print(f"\nPre-survey:  n = {len(pre)}")
    print(f"Post-survey: n = {len(post)}")

    print("\nOrganization breakdown:")
    print(pd.concat([
        pre["org"].value_counts().rename("Pre"),
        post["org"].value_counts().rename("Post"),
    ], axis=1).fillna(0).astype(int))

    print("\nRole breakdown:")
    print(pd.concat([
        pre["role"].value_counts().rename("Pre"),
        post["role"].value_counts().rename("Post"),
    ], axis=1).fillna(0).astype(int))

    # ------ Section 1: The "wrong" approach (for paper) ------
    print("\n" + "=" * 70)
    print("1. HYPOTHESIS TEST ON MEANS (the 'wrong' approach)")
    print("   For the paper's 'what if we treated this as continuous' section")
    print("=" * 70)
    h = hypothesis_test_means(pre, post)
    print(f"Advocacy comfort, coded 0-4 (Not at all=0, Extremely=4):")
    print(f"  Pre  (n={h['pre_n']:>3}): mean = {h['pre_mean']:.3f}, std = {h['pre_std']:.3f}")
    print(f"  Post (n={h['post_n']:>3}): mean = {h['post_mean']:.3f}, std = {h['post_std']:.3f}")
    print(f"  Welch's t = {h['welch_t']:.3f}, p = {h['welch_p']:.4f}")
    print("  -> A two-sample t-test on means assumes continuous data and is sensitive")
    print("     only to mean shifts. It loses distribution shape -- the very thing we")
    print("     want to detect (e.g., a shift from 'Somewhat' to 'Very/Extremely').")

    # ------ Section 2: Advocacy chi-square (overall) ------
    print("\n" + "=" * 70)
    print("2. CHI-SQUARE / FISHER ON ADVOCACY QUESTION (overall)")
    print("   Same 5-point comfort scale on both surveys -- direct comparison")
    print("=" * 70)
    a = advocacy_chi_square(pre, post)
    print(f"  Test: {a['test']}")
    print(f"  Statistic: {a['statistic']:.3f}, p-value: {a['p_value']:.4f}")
    print(f"  Min expected cell count: {a['min_expected']:.2f}")

    advocacy_df = pd.DataFrame([{
        "category": cat,
        "pre_count": a[f"pre_{cat}"],
        "post_count": a[f"post_{cat}"],
        "pre_pct": round(a[f"pre_{cat}"] / a["pre_n"] * 100, 1),
        "post_pct": round(a[f"post_{cat}"] / a["post_n"] * 100, 1),
    } for cat in ADVOCACY_CATS])
    print("\nDistribution comparison:")
    print(advocacy_df.to_string(index=False))
    advocacy_df.to_csv(OUTPUT_DIR / "advocacy_distribution.csv", index=False)

    # ------ Section 3: Topic questions (binary) ------
    print("\n" + "=" * 70)
    print("3. TOPIC QUESTIONS: BINARY COLLAPSED CHI-SQUARE / FISHER")
    print("   Pre: Often/Always vs rest  |  Post: Very/Extremely vs rest")
    print("=" * 70)
    topic_df = topic_questions_binary(pre, post)
    display_cols = ["topic", "pre_pct_high", "post_pct_high",
                    "test", "statistic", "p_value", "p_fdr_bh"]
    print(topic_df[display_cols].to_string(index=False))
    topic_df.to_csv(OUTPUT_DIR / "topic_results.csv", index=False)

    # ------ Section 4: Stratified by role ------
    print("\n" + "=" * 70)
    print("4. ADVOCACY QUESTION STRATIFIED BY ROLE")
    print("=" * 70)
    role_df = stratified_advocacy(pre, post, "role")
    print(role_df.to_string(index=False))
    role_df.to_csv(OUTPUT_DIR / "advocacy_by_role.csv", index=False)

    # ------ Section 5: Stratified by org ------
    print("\n" + "=" * 70)
    print("5. ADVOCACY QUESTION STRATIFIED BY ORGANIZATION")
    print("=" * 70)
    org_df = stratified_advocacy(pre, post, "org")
    print(org_df.to_string(index=False))
    org_df.to_csv(OUTPUT_DIR / "advocacy_by_org.csv", index=False)

    # ------ Section 6: Plots ------
    print("\n" + "=" * 70)
    print("6. PLOTS FOR SLIDES")
    print("=" * 70)
    plot_advocacy_distribution(a, OUTPUT_DIR / "fig1_advocacy_distribution.png")
    plot_topic_results(topic_df, OUTPUT_DIR / "fig2_topic_results.png")
    print(f"  Saved: {OUTPUT_DIR / 'fig1_advocacy_distribution.png'}")
    print(f"  Saved: {OUTPUT_DIR / 'fig2_topic_results.png'}")

    print("\n" + "=" * 70)
    print(f"All results saved to: {OUTPUT_DIR.resolve()}")
    print("=" * 70)
