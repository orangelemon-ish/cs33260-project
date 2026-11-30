#!/usr/bin/env python3
"""Fate shares for notes on requested posts: one table that ties RQ1 (requests) to RQ2 (why notes fail). Counts only.

Usage: python 19_fates_by_request_level.py --parquet data/parquet --derived data/derived
Needs data/derived/fates.parquet, notes.parquet, requests.parquet. Writes <derived>/fates_by_request_level.md and .csv.

Notes: main population (in notes table, misleading class) created 2026-08-13 to 2026-09-06, the days when the request file is complete
and the main window has not ended. 'Level' = the highest request feed the note's post reached by the data cutoff (XL only, Large,
Small / in-app) or 'No request in file'. Descriptive: posts with more requests are also more visible, and a level reached after the
note was written is not a cause of the note's fate.
"""
import argparse, csv, os
import duckdb

FATES = ["Published", "Published-then-removed", "Rated not helpful", "Near miss", "Unresolved", "Under-rated"]
START, END = 1786579200000, 1788739200000   # 2026-08-13 00:00 UTC, 2026-09-07 00:00 UTC (exclusive)
ORDER = ["No request in file", "XL only", "Large", "Small / in-app"]

def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", default="data/parquet")
    ap.add_argument("--derived", default="data/derived")
    ap.add_argument("--memory-limit", default="3GB")
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{a.memory_limit}'"); con.execute(f"SET threads={a.threads}")
    P = lambda n: os.path.join(a.parquet, n)
    con.execute(f"""CREATE TABLE lv AS
      WITH q AS (SELECT tweetId, TRY_CAST(apiXlFeedEligibleAtMillis AS BIGINT) AS xl, TRY_CAST(apiLargeFeedEligibleAtMillis AS BIGINT) AS lg,
                        TRY_CAST(apiSmallFeedEligibleAtMillis AS BIGINT) AS sm, TRY_CAST(noteRequestFeedEligibleAtMillis AS BIGINT) AS ia
                 FROM read_parquet('{P('requests.parquet')}'))
      SELECT tweetId, CASE WHEN ia > 0 OR sm > 0 THEN 'Small / in-app' WHEN lg > 0 THEN 'Large' ELSE 'XL only' END AS level FROM q""")
    con.execute(f"""CREATE TABLE d AS
      SELECT f.noteId, f.fate, f.author_type, f.n_upto_lock, COALESCE(lv.level, 'No request in file') AS level
      FROM read_parquet('{os.path.join(a.derived, 'fates.parquet')}') f
      JOIN read_parquet('{P('notes.parquet')}') n USING (noteId)
      LEFT JOIN lv ON n.tweetId = lv.tweetId
      WHERE NOT f.deleted_like AND f.classification = 'MISINFORMED_OR_POTENTIALLY_MISLEADING' AND f.created >= {START} AND f.created < {END}""")
    rows, csv_rows = [], []
    for lvl in ORDER:
        n = con.execute("SELECT count(*) FROM d WHERE level = ?", [lvl]).fetchone()[0]
        if n == 0: continue
        cnt = dict(con.execute("SELECT fate, count(*) FROM d WHERE level = ? GROUP BY 1", [lvl]).fetchall())
        ai = con.execute("SELECT 100.0*count(*) FILTER (WHERE author_type = 'AI')/count(*) FROM d WHERE level = ?", [lvl]).fetchone()[0]
        med = con.execute("SELECT median(n_upto_lock) FROM d WHERE level = ?", [lvl]).fetchone()[0]
        sh = [100 * cnt.get(f, 0) / n for f in FATES]
        rows.append([lvl, f"{n:,}", f"{ai:.0f}%"] + [f"{v:.1f}" for v in sh] + [f"{med:.0f}"])
        csv_rows.append([lvl, n, round(ai, 1)] + [round(v, 2) for v in sh] + [med])
    tot = con.execute("SELECT count(*) FROM d").fetchone()[0]
    L = ["# Fate shares by the request level of the note's post", "",
         "Main population, notes created 2026-08-13 to 2026-09-06. Shares in %. Level = highest request feed the post reached by the data cutoff.", "",
         md_table(["level", "notes", "AI share"] + FATES + ["median ratings"], rows), "", f"Total notes: {tot:,}.", ""]
    ai_rows = []
    for lvl in ORDER:
        for t in ("AI", "other"):
            n = con.execute("SELECT count(*) FROM d WHERE level = ? AND author_type = ?", [lvl, t]).fetchone()[0]
            if n == 0: continue
            pub = con.execute("SELECT 100.0*count(*) FILTER (WHERE fate = 'Published')/count(*) FROM d WHERE level = ? AND author_type = ?", [lvl, t]).fetchone()[0]
            und = con.execute("SELECT 100.0*count(*) FILTER (WHERE fate = 'Under-rated')/count(*) FROM d WHERE level = ? AND author_type = ?", [lvl, t]).fetchone()[0]
            ai_rows.append([lvl, "AI" if t == "AI" else "human", f"{n:,}", f"{pub:.1f}", f"{und:.1f}"])
    L += ["## Published and Under-rated by author type", md_table(["level", "author", "notes", "Published %", "Under-rated %"], ai_rows), ""]
    open(os.path.join(a.derived, "fates_by_request_level.md"), "w").write("\n".join(L))
    with open(os.path.join(a.derived, "fates_by_request_level.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["level", "notes", "ai_share_pct"] + FATES + ["median_ratings"]); w.writerows(csv_rows)
    print("wrote fates_by_request_level.md and .csv in", a.derived)

if __name__ == "__main__":
    main()