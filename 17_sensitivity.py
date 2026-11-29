#!/usr/bin/env python3
"""Sensitivity runs for the RQ2 fate shares (decisions W1-4, W1-6, W1-8). Counts only.

Usage: python 17_sensitivity.py --derived data/derived
Reads fates.parquet. Writes sensitivity_summary.md, sensitivity_monthly.csv, sensitivity_under_rated.png.

Variants (main window = notes created 2024-12-13 to 2026-09-06):
  baseline        main population (in notes table, misleading class)
  locked only     excludes notes that are not locked (5.75% of notes overall)
  strict          Under-rated means fewer than 10 ratings (not 5) for notes created from 2025-03-27, when Helpful began to need about 10
  S2              every status-history note (deleted included, no class filter)
  Jul-Sep 2024    extended series, year 2024, with and without the Jul to Sep 2024 cohorts (late locks); the main window is unaffected
"""
import argparse, csv, os
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FATES = ["Published", "Published-then-removed", "Rated not helpful", "Near miss", "Unresolved", "Under-rated"]
MISLEADING = "MISINFORMED_OR_POTENTIALLY_MISLEADING"
STRICT_FROM = 1743033600000   # 2025-03-27
JUL, OCT = 1719792000000, 1727740800000   # 2024-07-01, 2024-10-01
SEP1, SEP7, FROM_MS = 1788220800000, 1788739200000, 1735689600000

def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derived", default="data/derived")
    a = ap.parse_args()
    con = duckdb.connect()
    F = os.path.join(a.derived, "fates.parquet")
    con.execute(f"""CREATE TABLE f AS
      SELECT *, (NOT deleted_like AND classification = '{MISLEADING}') AS main_pop,
        CASE WHEN fate IN ('Unresolved', 'Under-rated') AND created >= {STRICT_FROM}
             THEN CASE WHEN n_upto_lock < 10 THEN 'Under-rated' ELSE 'Unresolved' END ELSE fate END AS fate_strict
      FROM read_parquet('{F}')""")

    def shares(where, col="fate"):
        rows = dict(con.execute(f"SELECT {col}, count(*) FROM f WHERE {where} GROUP BY 1").fetchall())
        n = sum(rows.values())
        return n, [100 * rows.get(x, 0) / n if n else 0 for x in FATES]

    base = "in_main_window AND main_pop"
    variants = [
        ("Baseline (main population)", base, "fate"),
        ("Locked notes only", base + " AND locked", "fate"),
        ("Strict Under-rated (<10 ratings from 2025-03-27)", base, "fate_strict"),
        ("S2: all status-history notes", "in_main_window", "fate"),
    ]
    rows = []
    for name, where, col in variants:
        n, sh = shares(where, col)
        rows.append([name, f"{n:,}"] + [f"{v:.1f}" for v in sh])
    L = ["# Sensitivity summary", "", "Shares in %, main window (created 2024-12-13 to 2026-09-06). Counts only.", "",
         "## A. Fate shares under each variant", md_table(["variant", "notes"] + FATES, rows), ""]

    ext = "in_extended AND main_pop AND created >= 1704067200000 AND created < 1735689600000"
    n1, s1 = shares(ext); n2, s2 = shares(ext + f" AND NOT (created >= {JUL} AND created < {OCT})")
    L += ["## B. Extended series, notes created in 2024: with and without the Jul to Sep 2024 cohorts",
          md_table(["variant", "notes"] + FATES, [["All of 2024", f"{n1:,}"] + [f"{v:.1f}" for v in s1],
                                                  ["Excluding Jul to Sep 2024", f"{n2:,}"] + [f"{v:.1f}" for v in s2]]), ""]

    q = f"""SELECT CASE WHEN created < {SEP1} THEN strftime(epoch_ms(created), '%Y-%m') WHEN created < {SEP7} THEN '2026-09-a' ELSE '2026-09-b' END AS pk,
                   count(*), count(*) FILTER (WHERE fate = 'Under-rated'), count(*) FILTER (WHERE fate_strict = 'Under-rated')
            FROM f WHERE in_extended AND main_pop AND created >= {FROM_MS} GROUP BY 1 ORDER BY 1"""
    data = con.execute(q).fetchall()
    with open(os.path.join(a.derived, "sensitivity_monthly.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["period", "notes", "under_rated_pct", "under_rated_strict_pct"])
        for pk, n, u, us in data:
            w.writerow([pk, n, round(100 * u / n, 2), round(100 * us / n, 2)])
    keys = [d[0] for d in data]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(range(len(keys)), [100 * d[2] / d[1] for d in data], color="#264653", lw=2, label="Under-rated: fewer than 5 ratings (baseline)")
    ax.plot(range(len(keys)), [100 * d[3] / d[1] for d in data], color="#e76f51", lw=2, label="Under-rated, strict: fewer than 10 ratings from 2025-03-27")
    if "2025-03" in keys:
        ax.axvline(keys.index("2025-03") + 0.85, color="grey", ls="--", lw=0.8)
    ax.set_xticks(range(len(keys))); ax.set_xticklabels([{"2026-09-a": "2026-09 (1-6)", "2026-09-b": "09-07 to 10-11"}.get(k, k) for k in keys], rotation=90, fontsize=8)
    ax.set_ylabel("% of notes (main population)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
    ax.set_title("Under-rated share under the baseline and strict definitions")
    fig.tight_layout(); fig.savefig(os.path.join(a.derived, "sensitivity_under_rated.png"), dpi=150); plt.close(fig)

    sel = [d for d in data if d[0] in ("2025-02", "2025-03", "2025-04", "2025-12", "2026-03", "2026-04", "2026-08")]
    L += ["## C. Under-rated, baseline vs. strict, selected months",
          md_table(["period", "notes", "baseline %", "strict %"], [[d[0], f"{d[1]:,}", f"{100*d[2]/d[1]:.1f}", f"{100*d[3]/d[1]:.1f}"] for d in sel]), "",
          "Monthly values for every period are in sensitivity_monthly.csv."]
    open(os.path.join(a.derived, "sensitivity_summary.md"), "w").write("\n".join(L))
    print("wrote sensitivity_summary.md, sensitivity_monthly.csv, sensitivity_under_rated.png in", a.derived)

if __name__ == "__main__":
    main()