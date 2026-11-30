# Why Community Notes fail: analysis pipeline

Code behind the paper **"More Notes, Fewer Ratings: Why Community Notes Fail as AI Writers Scale"** (Luke Smith, Avni Gupta, Lawrence Li). It turns X's public Community Notes data into the paper's tables and figures.

**What is not included:** the raw data and the Parquet files made from them (both are large; the data are public, see step 0). Every script writes counts and shares only, never note text.

## Requirements

Python 3.10 or newer and `pip install -r requirements.txt` (DuckDB, matplotlib, NumPy, statsmodels). To build the paper you also need LaTeX with the `acmart` class (Overleaf works).

## Folder layout the scripts expect

Run every command from the project root:

```
data/raw/<snapshot date>/     downloaded files (not included)
data/parquet/                 Parquet tables; ratings are a folder of parts (not included)
data/derived/                 fate table, summaries, CSVs and figures (created by the scripts)
scripts/                      this folder's scripts
paper/                        main.tex, references.bib, figures/
```

## Run order

Our snapshot is dated **2026-10-28** (data through 2026-10-26). The order below respects the dependencies between scripts: step 10 needs the CSVs written in steps 6 to 8.

| Step | Script | What it does | Command |
|---|---|---|---|
| 0 | (external) | Download the dump with the downloader [heruberuto/community-notes](https://github.com/heruberuto/community-notes) at commit `e44e4b4`, passing `--out`. The request file (`batSignals`) was downloaded by hand from X's Download Data page. | |
| 1 | `01_to_parquet.py` | Convert notes, status history, enrollment and requests to Parquet | `python scripts/01_to_parquet.py --raw data/raw/2026-10-28 --out data/parquet --only notes noteStatusHistory userEnrollment requests` |
| 2 | `01b_ratings_to_parquet.py` | Convert the ratings one part at a time, with a memory cap (resumable) | `python scripts/01b_ratings_to_parquet.py --raw data/raw/2026-10-28 --out data/parquet` |
| 3 | `02_schema_report.py` | Describe every table (columns, rows, ranges) | `python scripts/02_schema_report.py --parquet data/parquet --out schema_report.md` |
| 4 | `03` to `09` | Data checks: notes and status history, request file, request window, lock rule, unlocked notes, ratings, deleted notes | `python scripts/0X_<name>.py --parquet data/parquet --out <name>.md` (see each script's header) |
| 5 | `10_build_fate_table.py` | Build the note-level fate table `data/derived/fates.parquet` (add `--sample-mod 100` for a quick 1% check) | `python scripts/10_build_fate_table.py --parquet data/parquet --out-dir data/derived` |
| 6 | `11_monthly_fates.py` | Monthly fate shares with intervals (Figure 1 data) | `python scripts/11_monthly_fates.py --derived data/derived` |
| 7 | `12_rq1_sample.py`, `15_rq1_curves.py` | RQ1 sample, then cumulative first-note curves (Figure 4 data) | `python scripts/15_rq1_curves.py --parquet data/parquet --out-dir data/derived` |
| 8 | `16_rq2_author_figures.py`, `17_sensitivity.py` | Author-type series (Figure 3 data) and sensitivity runs (Figure 2 data, Appendix C) | `python scripts/16_rq2_author_figures.py --derived data/derived` and `python scripts/17_sensitivity.py --derived data/derived` |
| 9 | `13_aug2024_step.py`, `14_ai_ratings_gap.py`, `19_fates_by_request_level.py` | The July 2024 break, the AI ratings gap (Appendix B), and fates by request level (Table 4) | see each script's header |
| 10 | `18_paper_figures.py` | Redraw Figures 1 to 4 at print size from the CSVs above | `python scripts/18_paper_figures.py --derived data/derived` |

## Regenerating the paper's figures

Steps 5 to 8 and then 10 produce everything. Copy `data/derived/paper_figures/*` into `paper/figures/` and compile `paper/main.tex` (pdfLaTeX, then BibTeX, then pdfLaTeX twice).

## Things to know

- **Dates are fixed for our snapshot.** The main window (2024-12-13 to 2026-09-06), the request window (first eligible 2026-08-13 to 2026-10-12) and other cut-offs are written into the scripts. The request file keeps only about the last 75 days, so a later snapshot changes RQ1.
- **Definitions** (fates, windows, the two Under-rated rules, S2) are in `docs/decisions.md`, with the glossary.
- **Scoring documentation** was read from `twitter/communitynotes` at commit `93647eb` (2026-09-30).
- **Columns are read as text** and cast in SQL, so identifiers and millisecond timestamps are never mangled.
- **License:** not chosen yet; add one before publishing.

## What goes on GitHub

- **Commit:** `scripts/`, `paper/` (source, references and the figure files), `docs/`, `results/` (the small aggregate CSVs and summaries, see `results/README.md`), `requirements.txt`, `.gitignore` and this README.
- **Do not commit:** `data/` (raw TSVs, Parquet and `fates.parquet`; they are large, the raw data are public and available from X, and the note-level file holds hashed note and author IDs) or `pipeline.zip` (a convenience copy of this folder that goes stale).