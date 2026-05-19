# Project files

Final deliverables for the Immigrant Health Curriculum Summit pre/post analysis.

## Files

```
.
├── Pre-and_Post_Surveys_Summit.xlsx   # your data file
├── analysis.py                        # Python data cleaning + scipy chi-square
├── analysis_hybrid.py                 # Python analysis that calls R for strict Fisher
├── fisher_strict.R                    # R companion: Fisher's exact via Monte Carlo
├── paper.qmd                          # Quarto manuscript (Python + R)
├── references.bib                     # bibliography
└── output/                            # results (created automatically)
    ├── advocacy_distribution.csv
    ├── topic_results.csv
    ├── advocacy_by_role.csv
    ├── advocacy_by_org.csv
    ├── fig1_advocacy_distribution.png
    ├── fig2_topic_results.png
    └── tables/
        └── advocacy_overall.csv       # used by Quarto R chunks
```

## Setup (one-time)

```bash
# Python deps (use a venv — Homebrew Python blocks system-wide pip)
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scipy matplotlib openpyxl tabulate

# R: reticulate is required for Python chunks in paper.qmd
Rscript -e 'install.packages("reticulate", repos="https://cloud.r-project.org")'

# R base (no other packages needed for fisher_strict.R)
brew install r           # macOS
# or: sudo apt install r-base  (Linux)

# Quarto (if not installed)
brew install --cask quarto
```

Place `Pre-and_Post_Surveys_Summit.xlsx` in the project root before rendering.

## Render the paper

```bash
# PDF (requires LaTeX -- install via TinyTeX if needed)
quarto install tinytex      # one-time
quarto render paper.qmd --to pdf

# HTML (no LaTeX needed)
quarto render paper.qmd --to html
```

Output: `paper.pdf` or `paper.html` in the current directory.

## Run the analysis standalone (without rendering the paper)

```bash
# Python-only analysis (scipy chi-square)
python analysis.py

# Hybrid analysis (scipy + R strict Fisher)
python analysis_hybrid.py
```

## Deliverable summary for the professor

1. **`paper.qmd`** (rendered to PDF) -- the case study explaining test selection
2. **`analysis.py`** and **`analysis_hybrid.py`** -- the working code
3. **Output CSVs and figures** -- supporting results
4. **`fisher_strict.R`** -- the strict Fisher's exact companion
