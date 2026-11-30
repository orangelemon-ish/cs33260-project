#!/usr/bin/env python3
"""RQ1 results: cumulative share of at-risk posts that get a first note, by hours since eligibility (decisions W1-9, W1-10, W3-1).

Usage: python 15_rq1_curves.py --parquet data/parquet --out-dir data/derived
Needs requests.parquet, notes.parquet, userEnrollment.parquet; matplotlib.
Writes rq1_curves.csv, rq1a_curves.png, rq1b_curves.png, rq1_results.md (counts only, no text).

Sample: posts first eligible 2026-08-13 to 2026-10-12 (every post has at least 13 days of follow-up, so no censoring inside 72 hours).
t0 = first eligibility (about the first request). In-app time = in-app (or Small) eligibility time.
At risk = no note before t. 'First note' = earliest note in the notes table (deleted notes are not there, W2-4).
Variant 'ignoring media notes' treats media notes as if they did not exist (W1-7).
"""
import argparse, csv, math, os
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = 3600000
START, END = 1786579200000, 1791849600000   # 2026-08-13 00:00 UTC, 2026-10-13 00:00 UTC (exclusive)
GRID = [1/12, 0.25, 0.5, 1, 2, 3, 6, 12, 24, 48, 72]
LEVELS = ["XL only", "Large", "Small / in-app"]
COLORS = {"XL only": "#7f8fa9", "Large": "#e9c46a", "Small / in-app": "#2a9d8f"}

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join("" if v is None else (f"{v:,}" if isinstance(v, int) else str(v)) for v in r) + " |")
    return "\n".join(out)

def counts(con, where, t_expr, note, ai):
    ms = [int(round(h * H)) for h in GRID]
    sel = ", ".join(f"count(*) FILTER (WHERE note >= t AND note < t + {m}) AS c{i}, "
                    f"count(*) FILTER (WHERE note >= t AND note < t + {m} AND ai) AS a{i}" for i, m in enumerate(ms))
    q = (f"WITH g AS (SELECT level, {t_expr} AS t, {note} AS note, {ai} AS ai FROM s WHERE {where}) "
         f"SELECT level, count(*) AS posts, count(*) FILTER (WHERE note < t) AS noted_before, "
         f"count(*) FILTER (WHERE note IS NULL OR note >= t) AS at_risk, {sel} FROM g GROUP BY level")
    out = {}
    for row in con.execute(q).fetchall():
        lv, posts, nb, ar = row[:4]
        out[lv] = dict(posts=posts, noted_before=nb, at_risk=ar, c=list(row[4::2]), a=list(row[5::2]))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", default="data/parquet")
    ap.add_argument("--out-dir", default="data/derived")
    ap.add_argument("--memory-limit", default="3GB")
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{a.memory_limit}'"); con.execute(f"SET threads={a.threads}")
    P = lambda n: os.path.join(a.parquet, n)
    con.execute(f"""CREATE TABLE posts AS
      WITH r AS (SELECT tweetId,
          NULLIF(GREATEST(TRY_CAST(apiXlFeedEligibleAtMillis AS BIGINT), 0), 0) AS xl,
          NULLIF(GREATEST(TRY_CAST(apiLargeFeedEligibleAtMillis AS BIGINT), 0), 0) AS lg,
          NULLIF(GREATEST(TRY_CAST(apiSmallFeedEligibleAtMillis AS BIGINT), 0), 0) AS sm,
          NULLIF(GREATEST(TRY_CAST(noteRequestFeedEligibleAtMillis AS BIGINT), 0), 0) AS ia
        FROM read_parquet('{P('requests.parquet')}'))
      SELECT tweetId, LEAST(xl, lg, sm, ia) AS t0, COALESCE(ia, sm) AS tia,
             CASE WHEN ia IS NOT NULL OR sm IS NOT NULL THEN 'Small / in-app' WHEN lg IS NOT NULL THEN 'Large' ELSE 'XL only' END AS level
      FROM r WHERE LEAST(xl, lg, sm, ia) >= {START} AND LEAST(xl, lg, sm, ia) < {END}""")
    con.execute(f"""CREATE TABLE fn AS
      SELECT tweetId,
             min(TRY_CAST(createdAtMillis AS BIGINT)) AS first_note,
             arg_min(noteAuthorParticipantId, TRY_CAST(createdAtMillis AS BIGINT)) AS first_author,
             min(TRY_CAST(createdAtMillis AS BIGINT)) FILTER (WHERE COALESCE(TRY_CAST(isMediaNote AS INTEGER), 0) = 0) AS first_nm,
             arg_min(noteAuthorParticipantId, TRY_CAST(createdAtMillis AS BIGINT)) FILTER (WHERE COALESCE(TRY_CAST(isMediaNote AS INTEGER), 0) = 0) AS author_nm
      FROM read_parquet('{P('notes.parquet')}') GROUP BY 1""")
    con.execute(f"CREATE TABLE ue AS SELECT participantId, enrollmentState FROM read_parquet('{P('userEnrollment.parquet')}')")
    con.execute("""CREATE TABLE s AS
      SELECT p.*, fn.first_note, fn.first_nm, COALESCE(u1.enrollmentState = 'apiEarnedIn', false) AS ai1,
             COALESCE(u2.enrollmentState = 'apiEarnedIn', false) AS ai_nm
      FROM posts p LEFT JOIN fn USING (tweetId)
      LEFT JOIN ue u1 ON fn.first_author = u1.participantId LEFT JOIN ue u2 ON fn.author_nm = u2.participantId""")

    rq1a = counts(con, "true", "t0", "first_note", "ai1")
    rq1b = counts(con, "level = 'Small / in-app'", "tia", "first_note", "ai1")
    rq1a_nm = counts(con, "true", "t0", "first_nm", "ai_nm")
    rq1b_nm = counts(con, "level = 'Small / in-app'", "tia", "first_nm", "ai_nm")

    with open(os.path.join(a.out_dir, "rq1_curves.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["analysis", "group", "hours", "at_risk", "noted", "share_pct", "ai_first_pct", "other_first_pct"])
        for name, d in (("RQ1a", rq1a), ("RQ1b", rq1b)):
            for lv, r in d.items():
                for i, h in enumerate(GRID):
                    w.writerow([name, lv, round(h, 4), r["at_risk"], r["c"][i], round(100 * r["c"][i] / r["at_risk"], 2),
                                round(100 * r["a"][i] / r["at_risk"], 2), round(100 * (r["c"][i] - r["a"][i]) / r["at_risk"], 2)])

    fig, ax = plt.subplots(figsize=(8, 5))
    for lv in LEVELS:
        if lv in rq1a:
            r = rq1a[lv]; ax.plot(GRID, [100 * c / r["at_risk"] for c in r["c"]], marker="o", color=COLORS[lv], label=f"{lv} (n = {r['at_risk']:,})")
    ax.set_xscale("log"); ax.set_xticks([1/12, 0.25, 1, 3, 12, 72]); ax.set_xticklabels(["5 min", "15 min", "1 h", "3 h", "12 h", "72 h"])
    ax.set_xlabel("time since first eligibility (about the first request), log scale"); ax.set_ylabel("% of at-risk posts with a first note")
    ax.set_title("RQ1a: first note after the first request, by highest feed reached"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(a.out_dir, "rq1a_curves.png"), dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    if "Small / in-app" in rq1b:
        r = rq1b["Small / in-app"]; n = r["at_risk"]
        ax.plot(GRID, [100 * c / n for c in r["c"]], marker="o", color="black", label="any first note")
        ax.plot(GRID, [100 * x / n for x in r["a"]], marker="s", color="#8338ec", label="first note by an AI writer")
        ax.plot(GRID, [100 * (c - x) / n for c, x in zip(r["c"], r["a"])], marker="^", color="#e76f51", label="first note by someone else")
        ax.set_title(f"RQ1b: posts with no note when in-app display began (n = {n:,})")
    ax.set_xscale("log"); ax.set_xticks([1/12, 0.25, 1, 3, 12, 72]); ax.set_xticklabels(["5 min", "15 min", "1 h", "3 h", "12 h", "72 h"])
    ax.set_xlabel("time since in-app eligibility, log scale"); ax.set_ylabel("% of at-risk posts"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(a.out_dir, "rq1b_curves.png"), dpi=150); plt.close(fig)

    idx = {h: i for i, h in enumerate(GRID)}
    def rows(d, d2):
        out = []
        for lv in LEVELS:
            if lv not in d: continue
            r, r2 = d[lv], d2[lv]
            cells = [lv, f"{r['posts']:,}", f"{r['noted_before']:,}", f"{r['at_risk']:,}"]
            for h in (6, 24, 72):
                k = r["c"][idx[h]]; lo, hi = wilson(k, r["at_risk"])
                cells.append(f"{100*k/r['at_risk']:.1f}% ({100*lo:.1f} to {100*hi:.1f})")
            cells.append(f"{100*r['a'][idx[24]]/max(r['c'][idx[24]], 1):.1f}%")
            cells.append(f"{100*r2['c'][idx[24]]/r2['at_risk']:.1f}%")
            out.append(cells)
        return out
    cols = ["group", "posts", "noted before t", "at risk", "within 6h (95% CI)", "within 24h", "within 72h", "AI share of 24h first notes", "within 24h, ignoring media notes"]
    L = ["# RQ1 results", "", "Window: first eligible 2026-08-13 to 2026-10-12. Counts only.", "",
         "## RQ1a: clock = first eligibility; by highest feed reached", md_table(cols, rows(rq1a, rq1a_nm)), "",
         "## RQ1b: clock = in-app eligibility; in-app group", md_table(cols, rows(rq1b, rq1b_nm)), "",
         "Curve values at every time point are in rq1_curves.csv."]
    open(os.path.join(a.out_dir, "rq1_results.md"), "w").write("\n".join(L))
    print("wrote rq1_curves.csv, rq1a_curves.png, rq1b_curves.png, rq1_results.md in", a.out_dir)

if __name__ == "__main__":
    main()