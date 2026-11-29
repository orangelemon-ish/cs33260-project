#!/usr/bin/env python3
"""Redraw the four paper figures at their final printed size (readable fonts, no wasted space).

Usage: python 18_paper_figures.py --derived data/derived
Reads the CSVs the earlier scripts wrote: monthly_fates_main.csv, sensitivity_monthly.csv,
rq2_author_monthly.csv, rq1_curves.csv. Writes <derived>/paper_figures/ fig1..fig4 as PDF (vector) and PNG.
Upload the files to the Overleaf figures/ folder; LaTeX picks the PDF automatically.
Sizes: column width 3.3 in, full width 7.0 in; text 6 to 7 pt.
"""
import argparse, csv, datetime as dt, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6, "ytick.labelsize": 6, "legend.fontsize": 6,
                     "axes.titlesize": 7, "axes.linewidth": 0.6, "lines.linewidth": 1.3, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.grid": False})
FATES = ["Published", "Published-then-removed", "Rated not helpful", "Near miss", "Unresolved", "Under-rated"]
COLORS = ["#2a9d8f", "#8ab17d", "#e76f51", "#e9c46a", "#7f8fa9", "#264653"]
CHANGES = ["2024-07-25", "2024-08-12", "2024-10-07", "2024-12-12", "2025-03-27", "2025-04-08", "2025-05-28", "2025-06-30",
           "2025-11-10", "2026-06-30", "2026-07-28", "2026-08-03", "2026-09-21"]
AI_LAUNCH = "2025-09-02"

def read(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))

def label(k):
    return {"2026-09-a": "09 (1-6)", "2026-09-b": "09-07 to 10-11"}.get(k, k)

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def xpos(date, keys):
    d = dt.date.fromisoformat(date)
    if d >= dt.date(2026, 9, 7): return keys.index("2026-09-b") if "2026-09-b" in keys else None
    if d >= dt.date(2026, 9, 1): return keys.index("2026-09-a") if "2026-09-a" in keys else None
    m = d.strftime("%Y-%m")
    if m not in keys: return None
    nxt = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return keys.index(m) + (d.day - 1) / (nxt - d.replace(day=1)).days

def save(fig, outdir, name):
    fig.savefig(os.path.join(outdir, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(outdir, name + ".png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

def ticks(ax, keys, step=3, rot=90):
    idx = list(range(0, len(keys), step))
    for last in (len(keys) - 2, len(keys) - 1):
        if last >= 0 and last not in idx: idx.append(last)
    ax.set_xticks(idx); ax.set_xticklabels([label(keys[i]) for i in idx], rotation=rot, fontsize=5.5)

def fig1(rows, outdir):
    keys = [r["period"] for r in rows]; x = list(range(len(keys)))
    fig, ax = plt.subplots(figsize=(7.0, 2.35))
    bottom = [0.0] * len(keys)
    for f, c in zip(FATES, COLORS):
        vals = [float(r[f + " %"]) for r in rows]
        bars = ax.bar(x, vals, bottom=bottom, color=c, width=0.88, label=f, linewidth=0)
        for i, k in enumerate(keys):
            if k in ("2026-09-a", "2026-09-b"): bars[i].set_hatch("////"); bars[i].set_edgecolor("white")
        bottom = [b + v for b, v in zip(bottom, vals)]
    if "2024-12" in keys:
        ax.axvspan(-0.5, keys.index("2024-12") - 0.5, color="grey", alpha=0.13, zorder=0)
        ax.text(keys.index("2024-12") / 2, 104, "extended series (before main window)", ha="center", fontsize=6, color="dimgrey")
    for i, d in enumerate(CHANGES, 1):
        p = xpos(d, keys)
        if p is not None:
            ax.axvline(p, color="black", ls="--", lw=0.5)
            ax.text(p, 101 + (i % 4) * 3.0, str(i), ha="center", fontsize=5.5)
    p = xpos(AI_LAUNCH, keys)
    if p is not None:
        ax.axvline(p, color="purple", ls=":", lw=1.0); ax.text(p, 114, "AI", ha="center", fontsize=6, color="purple")
    ticks(ax, keys, step=2)
    ax.set_ylim(0, 118); ax.set_xlim(-0.8, len(keys) - 0.2); ax.set_ylabel("% of notes created that month")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=6, frameon=False, handlelength=1.0, columnspacing=1.2)
    save(fig, outdir, "fig1_monthly_fates")

def fig2(rows, outdir):
    keys = [r["period"] for r in rows]; x = list(range(len(keys)))
    fig, ax = plt.subplots(figsize=(3.3, 1.9))
    ax.plot(x, [float(r["under_rated_pct"]) for r in rows], color="#264653", label="fewer than 5 ratings (baseline)")
    ax.plot(x, [float(r["under_rated_strict_pct"]) for r in rows], color="#e76f51", label="fewer than 10 from 2025-03-27 (strict)")
    if "2025-03" in keys: ax.axvline(keys.index("2025-03") + 0.85, color="grey", ls="--", lw=0.6)
    ticks(ax, keys, step=3); ax.set_ylabel("% of notes Under-rated"); ax.grid(alpha=0.25, lw=0.4)
    ax.legend(loc="upper left", frameon=False)
    save(fig, outdir, "fig2_underrated_strict")

def fig3(rows, outdir, min_notes=1000):
    keys = sorted({r["period"] for r in rows}); x = list(range(len(keys)))
    d = {(r["period"], r["author_type"], r["population"]): (int(r["notes"]), float(r["under_rated_pct"]), float(r["median_ratings"] or "nan")) for r in rows}
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.2))
    col = {"other": "#2a9d8f", "AI": "#8338ec"}; nm = {"other": "human", "AI": "AI"}
    for t in ("other", "AI"):
        pts = [(i, d[(k, t, "main")]) for i, k in enumerate(keys) if (k, t, "main") in d and d[(k, t, "main")][0] >= min_notes]
        xs = [i for i, _ in pts]
        ys = [v[1] for _, v in pts]
        lo = [100 * wilson(round(v[1] * v[0] / 100), v[0])[0] for _, v in pts]; hi = [100 * wilson(round(v[1] * v[0] / 100), v[0])[1] for _, v in pts]
        axes[0].plot(xs, ys, color=col[t], label=nm[t] + " (main)"); axes[0].fill_between(xs, lo, hi, color=col[t], alpha=0.25, lw=0)
        p2 = [(i, d[(k, t, "S2")]) for i, k in enumerate(keys) if (k, t, "S2") in d and d[(k, t, "S2")][0] >= min_notes]
        axes[0].plot([i for i, _ in p2], [v[1] for _, v in p2], color=col[t], ls=":", lw=1.0, label=nm[t] + " (S2)")
        axes[1].plot(xs, [v[2] for _, v in pts], color=col[t], marker="o", ms=1.8, label=nm[t])
    share = []
    for k in keys:
        na = d.get((k, "AI", "main"), (0, 0, 0))[0]; nh = d.get((k, "other", "main"), (0, 0, 0))[0]
        share.append(100 * na / (na + nh) if na + nh else 0)
    bars = axes[2].bar(x, share, color="#8338ec", alpha=0.75, width=0.85)
    for i, k in enumerate(keys):
        if k in ("2026-09-a", "2026-09-b"): bars[i].set_hatch("////"); bars[i].set_edgecolor("white")
    titles = ["(a) Under-rated, % of notes", "(b) median ratings per note", "(c) AI share of notes, %"]
    for ax, ttl in zip(axes, titles):
        ax.set_title(ttl, loc="left"); ticks(ax, keys, step=3)
        if "2025-09" in keys: ax.axvline(keys.index("2025-09") - 0.5, color="black", ls="--", lw=0.5)
        ax.grid(alpha=0.2, lw=0.4)
    axes[0].legend(frameon=False, loc="upper left", ncol=2, handlelength=1.4, columnspacing=0.8); axes[1].legend(frameon=False, loc="upper right")
    fig.tight_layout(w_pad=0.8)
    save(fig, outdir, "fig3_author_type")

def fig4(rows, outdir):
    grid = {}
    for r in rows: grid.setdefault((r["analysis"], r["group"]), []).append(r)
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3))
    colors = {"XL only": "#7f8fa9", "Large": "#e9c46a", "Small / in-app": "#2a9d8f"}
    for g in ("XL only", "Large", "Small / in-app"):
        rr = grid.get(("RQ1a", g))
        if rr: axes[0].plot([float(r["hours"]) for r in rr], [float(r["share_pct"]) for r in rr], marker="o", ms=2.5, color=colors[g], label=f"{g} (n = {int(rr[0]['at_risk']):,})")
    rr = grid.get(("RQ1b", "Small / in-app"))
    if rr:
        h = [float(r["hours"]) for r in rr]
        axes[1].plot(h, [float(r["share_pct"]) for r in rr], marker="o", ms=2.5, color="black", label="any first note")
        axes[1].plot(h, [float(r["ai_first_pct"]) for r in rr], marker="s", ms=2.5, color="#8338ec", label="first note by an AI writer")
        axes[1].plot(h, [float(r["other_first_pct"]) for r in rr], marker="^", ms=2.5, color="#e76f51", label="first note by someone else")
    for ax, ttl, xl in zip(axes, ["(a) clock starts at first eligibility", f"(b) clock starts at in-app eligibility (n = {int(rr[0]['at_risk']):,})" if rr else "(b)"],
                           ["time since first eligibility", "time since in-app eligibility"]):
        ax.set_xscale("log"); ax.set_xticks([1/12, 0.25, 1, 3, 12, 72]); ax.set_xticklabels(["5 min", "15 min", "1 h", "3 h", "12 h", "72 h"])
        ax.minorticks_off(); ax.set_xlabel(xl + " (log scale)"); ax.set_ylabel("% of at-risk posts with a first note"); ax.set_title(ttl, loc="left")
        ax.grid(alpha=0.25, lw=0.4); ax.legend(frameon=False, loc="upper left")
    fig.tight_layout(w_pad=1.0)
    save(fig, outdir, "fig4_rq1")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derived", default="data/derived")
    a = ap.parse_args()
    out = os.path.join(a.derived, "paper_figures"); os.makedirs(out, exist_ok=True)
    fig1(read(os.path.join(a.derived, "monthly_fates_main.csv")), out)
    fig2(read(os.path.join(a.derived, "sensitivity_monthly.csv")), out)
    fig3(read(os.path.join(a.derived, "rq2_author_monthly.csv")), out)
    fig4(read(os.path.join(a.derived, "rq1_curves.csv")), out)
    print("wrote fig1 to fig4 (PDF and PNG) in", out)

if __name__ == "__main__":
    main()