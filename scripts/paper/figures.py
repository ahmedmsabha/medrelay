"""Draw the three paper figures from the weekly EWARS tables (laptop only: raw data is git-ignored).

    python3 -I scripts/paper/figures.py      # writes docs/paper/figures/fig{1,2,3}.pdf (+ .png)

Every number drawn comes from gaza_map/patterns.py, so the figures and the text cannot disagree.
Sized for one column of a two-column paper (3.4 in wide).
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from gaza_map import patterns as P  # noqa: E402

OUT = ROOT / "docs/paper/figures"
W = 3.4  # inches, one column
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.bbox": "tight", "savefig.dpi": 300, "font.family": "serif"})
INK, BLUE, ORANGE, GREY = "#222222", "#2b6cb0", "#c05621", "#9e9e9e"


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}")
    plt.close(fig)
    print(f"wrote {OUT.relative_to(ROOT)}/{name}.pdf")


def main() -> None:
    _, cases, cons, gov_cons, weeks = P.load_weekly_strip()

    def rate(dis: str, wk) -> float | None:
        return cases[(wk, dis)] * 1000 / cons[wk] if (wk, dis) in cases and cons[wk] > 0 else None

    # Fig 1: reporting sites vs ARI rate, 2024 (P4)
    with (P.CLEAN / "ewars_reporting_sites.csv").open(newline="", encoding="utf-8") as f:
        sites = {(int(r["year"]), int(r["epi_week"])): int(r["reporting_locations"])
                 for r in csv.DictReader(f)}
    w24 = [w for w in weeks if w[0] == 2024 and w in sites and rate("ari", w) is not None]
    fig, ax = plt.subplots(figsize=(W, 2.0))
    ax.bar([w[1] for w in w24], [sites[w] for w in w24], color=GREY, width=0.8,
           label="Reporting sites")
    ax.set_xlabel("Epidemiological week, 2024")
    ax.set_ylabel("Reporting sites")
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot([w[1] for w in w24], [rate("ari", w) for w in w24], color=BLUE, lw=1.2,
             label="ARI rate")
    ax2.set_ylabel("ARI per 1,000 consultations", color=BLUE)
    r = P.pearson([sites[w] for w in w24], [rate("ari", w) for w in w24])
    ax.set_title(f"Fewer reporting sites, higher rates (r = {r:+.2f}, n = {len(w24)} weeks)",
                 fontsize=8)
    save(fig, "fig1_sites_vs_rate_2024")

    # Fig 2: scabies/lice and impetigo, 2026 (P2): (a) series, (b) r against lag, levels and changes
    w26 = [w for w in weeks if w[0] == 2026]
    x = [rate("ectoparasitic", w) for w in w26]
    y = [rate("impetigo", w) for w in w26]
    fig, (a, b) = plt.subplots(1, 2, figsize=(W * 2, 2.1))
    wk = [w[1] for w in w26]
    a.plot(wk, x, color=ORANGE, lw=1.2, label="Scabies/lice")
    a.plot(wk, y, color=BLUE, lw=1.2, label="Impetigo")
    a.set_xlabel("Epidemiological week, 2026")
    a.set_ylabel("Per 1,000 consultations")
    a.set_ylim(5, 58)  # head room so the legend does not cover the scabies peak
    a.legend(frameon=False, loc="upper right", ncol=2)
    a.set_title("(a) Weekly rates, Gaza Strip", fontsize=8, loc="left")
    levels = P.lag_table(dict(zip(w26, x, strict=True)), dict(zip(w26, y, strict=True)), w26, 20)
    diffs = P.diff_lag_table(x, y, 20)
    b.axhline(0, color=GREY, lw=0.6)
    b.plot([k for k, _, _ in levels], [r for _, r, _ in levels], color=INK, marker="o", ms=2.5,
           lw=1, label="Levels")
    b.plot([k for k, _, _ in diffs], [r for _, r, _ in diffs], color=INK, marker="s", ms=2.5,
           lw=1, ls="--", label="Week-to-week changes")
    b.set_xlabel("Lag k (weeks), impetigo behind scabies/lice")
    b.set_ylabel("Pearson r")
    b.set_ylim(-1, 1)
    b.legend(frameon=False, loc="lower right")
    b.set_title("(b) Correlation by lag", fontsize=8, loc="left")
    save(fig, "fig2_scabies_impetigo_lag")

    # Fig 3: share of consultations by governorate, weeks 27 of 2025 to 8 of 2026 (P3)
    w3 = [w for w in weeks if (2025, 27) <= w <= (2026, 8)]
    govs = ["Gaza", "North Gaza", "Deir Al-Balah", "Khan Yunis", "Rafah"]
    totals = {w: sum(gov_cons[w].values()) for w in w3}
    shares = {g: [100 * gov_cons[w].get(g, 0) / totals[w] for w in w3] for g in govs}
    fig, ax = plt.subplots(figsize=(W, 2.1))
    idx = list(range(len(w3)))
    ax.stackplot(idx, *[shares[g] for g in govs], labels=govs,
                 colors=[BLUE, "#90cdf4", ORANGE, "#fbd38d", GREY])
    tick_weeks = ((2025, 27), (2025, 35), (2025, 43), (2026, 1))
    ticks = [i for i, w in enumerate(w3) if w in tick_weeks]
    ax.set_xticks(ticks, [f"{w[1]}/{str(w[0])[2:]}" for w in (w3[i] for i in ticks)])
    ax.set_xlabel("Epidemiological week / year")
    ax.set_ylabel("Share of consultations (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(0, len(w3) - 1)
    ax.legend(frameon=False, fontsize=6, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.32))
    save(fig, "fig3_consultation_share")


if __name__ == "__main__":
    main()
