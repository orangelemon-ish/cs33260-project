#!/usr/bin/env python3
"""RQ2b/c figure: Under-rated share, median ratings per note, and AI share of notes by month, human vs. AI.
Also a shift-share split of the change in Under-rated between two months (how much is within author type vs. composition).

Usage: python 16_rq2_author_figures.py --derived data/derived [--from-month 2026-03 --to-month 2026-08]
Reads fates.parquet. Writes rq2_author_monthly.csv, rq2_author_type.png, rq2_author_summary.md. Needs matplotlib.
Main population = in notes table, misleading class. S2 (dotted) = every status-history note.
Periods follow W1-30: full months to 2026-08, then 2026-09-01..06, then the later cohort 2026-09-07..10-11 (hatched, labeled).
"""
import argparse, csv, math, os
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MISLEADING = "MISINFORMED_OR_POTENTIALLY_MISLEADING"
SEP1, SEP7, FROM_MS = 1788220800000, 1788739200000, 1735689600000   # 2026-09-01, 2026-09-07, 2025-01-01
AI_LAUNCH = "2025-09"

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def label(k):
    return {"2026-09-a": "2026-09 (1-6)", "2026-09-b": "09-07 to 10-11 (later)"}.get(k, k)

def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derived", default="data/derived")
    ap.add_argument("--from-month", default="2026-03")
    ap.add_argument("--to-month", default="2026-08")
    ap.add_argument("--min-notes", type=int, default=1000, help="hide a line point when a month has fewer notes of that type")
    a = ap.parse_args()
    con = duckdb.connect()
    F = os.path.join(a.derived, "fates.parquet")
    def fetch(pop):
        q = f"""SELECT CASE WHEN created < {SEP1} THEN strftime(epoch_ms(created), '%Y-%m') WHEN created < {SEP7} THEN '2026-09-a' ELSE '2026-09-b' END AS pk,
                       author_type, count(*) AS n, count(*) FILTER (WHERE fate = 'Under-rated') AS u, median(n_upto_lock) AS med
                FROM read_parquet('{F}') WHERE in_extended AND created >= {FROM_MS} AND {pop} GROUP BY 1, 2"""
        d = {}
        for pk, t, n, u, med in con.execute(q).fetchall():
            d[(pk, t)] = (n, u, med)
        return d
    main_d = fetch(f"NOT deleted_like AND classification = '{MISLEADING}'")
    s2_d = fetch("true")
    keys = sorted({k[0] for k in main_d})

    with open(os.path.join(a.derived, "rq2_author_monthly.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["period", "author_type", "population", "notes", "under_rated_pct", "median_ratings"])
        for name, d in (("main", main_d), ("S2", s2_d)):
            for (pk, t), (n, u, med) in sorted(d.items()):
                w.writerow([pk, t, name, n, round(100 * u / n, 2), med])

    x = list(range(len(keys)))
    fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
    col = {"other": "#2a9d8f", "AI": "#8338ec"}
    nm = {"other": "human (other) authors", "AI": "AI-writer authors"}
    def series(d, t, fn):
        out = []
        for k in keys:
            n, u, med = d.get((k, t), (0, 0, None))
            out.append(fn(n, u, med) if n >= a.min_notes else None)
        return out
    for t in ("other", "AI"):
        ys = series(main_d, t, lambda n, u, m: 100 * u / n)
        lo = series(main_d, t, lambda n, u, m: 100 * wilson(u, n)[0]); hi = series(main_d, t, lambda n, u, m: 100 * wilson(u, n)[1])
        ax = axes[0]
        ax.plot([i for i, v in zip(x, ys) if v is not None], [v for v in ys if v is not None], color=col[t], lw=2, label=nm[t] + " (main)")
        ax.fill_between([i for i, v in zip(x, lo) if v is not None], [v for v in lo if v is not None], [v for v in hi if v is not None], color=col[t], alpha=0.25)
        ys2 = series(s2_d, t, lambda n, u, m: 100 * u / n)
        ax.plot([i for i, v in zip(x, ys2) if v is not None], [v for v in ys2 if v is not None], color=col[t], lw=1.5, ls=":", label=nm[t] + " (S2: deleted included)")
        ym = series(main_d, t, lambda n, u, m: m)
        axes[1].plot([i for i, v in zip(x, ym) if v is not None], [v for v in ym if v is not None], color=col[t], lw=2, marker="o", ms=3, label=nm[t])
    axes[0].set_ylabel("% of notes Under-rated (fewer than 5 ratings)"); axes[0].legend(fontsize=8, ncol=2)
    axes[1].set_ylabel("median ratings per note (to lock)"); axes[1].legend(fontsize=8)
    share = []
    for k in keys:
        na = main_d.get((k, "AI"), (0, 0, None))[0]; nh = main_d.get((k, "other"), (0, 0, None))[0]
        share.append(100 * na / (na + nh) if na + nh else 0)
    bars = axes[2].bar(x, share, color="#8338ec", alpha=0.7)
    for i, k in enumerate(keys):
        if k in ("2026-09-a", "2026-09-b"):
            bars[i].set_hatch("//")
    axes[2].set_ylabel("AI share of notes (%)")
    if AI_LAUNCH in keys:
        for ax in axes:
            ax.axvline(keys.index(AI_LAUNCH) - 0.5, color="black", ls="--", lw=0.8)
        axes[0].text(keys.index(AI_LAUNCH) - 0.4, axes[0].get_ylim()[1] * 0.97, "AI writers admitted (2025-09-02)", fontsize=8, va="top")
    axes[2].set_xticks(x); axes[2].set_xticklabels([label(k) for k in keys], rotation=90, fontsize=8)
    axes[0].set_title("Under-rated notes, ratings per note, and AI share, by creation month (main population)")
    fig.tight_layout(); fig.savefig(os.path.join(a.derived, "rq2_author_type.png"), dpi=150); plt.close(fig)

    # shift-share between two months (main population)
    f, t_ = a.from_month, a.to_month
    L = ["# RQ2 by author type", "", "Main population unless stated. Counts only.", ""]
    rows = []
    for k in keys:
        if k < "2025-09": continue
        cells = [label(k)]
        for t in ("other", "AI"):
            n, u, med = main_d.get((k, t), (0, 0, None))
            cells += [f"{n:,}", f"{100*u/n:.1f}" if n else "", f"{med:.0f}" if med is not None else ""]
        rows.append(cells)
    L += ["## Monthly (from Sep 2025)", md_table(["period", "human notes", "human Under-rated %", "human median ratings", "AI notes", "AI Under-rated %", "AI median ratings"], rows), ""]
    try:
        n1 = {t: main_d[(f, t)][0] for t in ("other", "AI")}; n2 = {t: main_d[(t_, t)][0] for t in ("other", "AI")}
        r1 = {t: main_d[(f, t)][1] / main_d[(f, t)][0] for t in n1}; r2 = {t: main_d[(t_, t)][1] / main_d[(t_, t)][0] for t in n2}
        w1 = {t: n1[t] / sum(n1.values()) for t in n1}; w2 = {t: n2[t] / sum(n2.values()) for t in n2}
        tot1 = sum(w1[t] * r1[t] for t in n1); tot2 = sum(w2[t] * r2[t] for t in n2)
        within = sum((w1[t] + w2[t]) / 2 * (r2[t] - r1[t]) for t in n1)
        comp = sum((r1[t] + r2[t]) / 2 * (w2[t] - w1[t]) for t in n1)
        L += [f"## Shift-share of the change in Under-rated, {f} to {t_}",
              md_table(["quantity", "value"], [
                  [f"overall Under-rated, {f}", f"{100*tot1:.1f}%"], [f"overall Under-rated, {t_}", f"{100*tot2:.1f}%"],
                  ["total change (points)", f"{100*(tot2-tot1):.1f}"],
                  ["within author type (points)", f"{100*within:.1f}"], ["composition: AI share change (points)", f"{100*comp:.1f}"],
                  [f"AI share of notes, {f} to {t_}", f"{100*w1['AI']:.1f}% to {100*w2['AI']:.1f}%"]]), ""]
    except KeyError:
        L += ["(shift-share skipped: a chosen month is missing)", ""]
    open(os.path.join(a.derived, "rq2_author_summary.md"), "w").write("\n".join(L))
    print("wrote rq2_author_monthly.csv, rq2_author_type.png, rq2_author_summary.md in", a.derived)

if __name__ == "__main__":
    main()