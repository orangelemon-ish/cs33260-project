Small, counts-only outputs that let anyone redraw the paper's figures without the raw data.
Copy these from `data/derived/` before committing:

- monthly_fates_main.csv, monthly_fates_s2.csv
- sensitivity_monthly.csv
- rq2_author_monthly.csv
- rq1_curves.csv
- fates_by_request_level.csv
- the summary .md files (rq1_results.md, monthly_summary.md, rq2_author_summary.md, sensitivity_summary.md, fates_by_request_level.md, ai_ratings_gap.md)

To redraw the figures: copy the CSVs into `data/derived/` and run `python scripts/18_paper_figures.py --derived data/derived`.
Do not commit `fates.parquet`: it is note-level (hashed note and author IDs) and large.
