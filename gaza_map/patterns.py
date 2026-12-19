"""Patterns beyond basic rates (the numbers behind the LinkedIn article and the paper).

Two modes, same questions:

  monthly  (always works)  reads gaza_map/site/data/data.json, which is in the repo.
                           Reproduces every number published in docs/article/article.md.
  weekly   (needs raw)     reads data/clean/ewars_weekly.csv (+ ewars_reporting_sites.csv), which
                           only exist on Ahmed's laptop (raw EWARS data is git-ignored).
                           This is the check the paper needs before any claim is final.

Run:
  python3 -I gaza_map/patterns.py             # monthly, from data.json
  python3 -I gaza_map/patterns.py --weekly    # weekly, from data/clean/ (laptop only)

Patterns:
  P1  seasons: ARI winter / AWD summer; does the 2025 monthly (or weekly) shape repeat in 2026?
  P2  lag: scabies/lice (ectoparasitic) at time t vs impetigo at t+k. Monthly result: r = 0.96 at k = 3.
  P3  consultation share by governorate (where people sought care), Jul-Dec 2025.
  P4  reporting bias: in 2024, fewer reporting sites <-> higher rates.

Rules (same as trends.py): sum cases and consultations first, then divide; a week with no
consultations is missing, not zero; consultations are counted once per governorate-week.
Correlation is not cause. Report n with every r.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "gaza_map/site/data/data.json"
CLEAN = ROOT / "data/clean"
GOVS = ["gaza", "north_gaza", "deir_al_balah", "khan_yunis", "rafah"]


def pearson(a: list[float], b: list[float]) -> float | None:
    n = len(a)
    if n < 3 or n != len(b):
        return None
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def lag_table(x: dict, y: dict, keys: list, max_lag: int) -> list[tuple[int, float | None, int]]:
    """r(x[t], y[t+k]) for k = 0..max_lag over consecutive keys where both exist."""
    out = []
    for k in range(max_lag + 1):
        pairs = [(x[keys[i]], y[keys[i + k]]) for i in range(len(keys) - k)
                 if keys[i] in x and keys[i + k] in y]
        a, b = [p[0] for p in pairs], [p[1] for p in pairs]
        out.append((k, pearson(a, b), len(pairs)))
    return out


def fmt(r: float | None) -> str:
    return "n/a" if r is None else f"{r:+.2f}"


# ---------------------------------------------------------------- monthly (data.json)

def monthly_series(d: dict, disease: str, loc: str) -> dict[str, float]:
    months = d["months"]
    return {months[x[0]]: x[3] for x in d["monthly"][disease][loc]}


def monthly_consultations(d: dict, loc: str) -> dict[str, int]:
    months = d["months"]
    return {months[x[0]]: x[2] for x in d["monthly"]["ari"][loc]}


def run_monthly() -> None:
    d = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    M = d["months"]
    print(f"MONTHLY mode, data.json built {d['meta']['generated']}, to week {d['meta']['last_week']} of "
          f"{d['meta']['last_year']}\n")

    print("P1 seasons (strip, Jan-Oct): 2025 shape vs 2026 shape")
    for dis in ("ari", "awd"):
        s = monthly_series(d, dis, "strip")
        a = [s[f"2025-{m:02d}"] for m in range(1, 11)]
        b = [s[f"2026-{m:02d}"] for m in range(1, 11)]
        hi = max((v, m) for m, v in s.items() if m >= "2025-01")
        print(f"  {dis}: r = {fmt(pearson(a, b))} (n = 10 months); highest month since 2025: {hi[1]} = {hi[0]}")

    print("\nP2 scabies/lice(t) vs impetigo(t+k), strip, Jan-Nov 2026")
    sc, im = monthly_series(d, "ectoparasitic", "strip"), monthly_series(d, "impetigo", "strip")
    keys = [m for m in M if "2026-01" <= m <= "2026-11"]
    for k, r, n in lag_table(sc, im, keys, 4):
        print(f"  k = {k} month(s): r = {fmt(r)}  n = {n}")
    print("  per governorate, best lag 0-4 months:")
    for g in GOVS:
        t = lag_table(monthly_series(d, "ectoparasitic", g), monthly_series(d, "impetigo", g), keys, 4)
        best = max((x for x in t if x[1] is not None), key=lambda x: x[1], default=None)
        print(f"    {g:14s} " + (f"k = {best[0]}, r = {fmt(best[1])}, n = {best[2]}" if best else "n/a"))

    print("\nP3 share of consultations (%), Jul 2025 - Feb 2026")
    cons = {g: monthly_consultations(d, g) for g in GOVS}
    for m in [x for x in M if "2025-07" <= x <= "2026-02"]:
        tot = sum(cons[g].get(m, 0) for g in GOVS)
        sh = {g: 100 * cons[g].get(m, 0) / tot for g in GOVS}
        print(f"  {m}: gaza {sh['gaza']:.0f}  dab+ky {sh['deir_al_balah'] + sh['khan_yunis']:.0f}  "
              f"north {sh['north_gaza']:.0f}  rafah {sh['rafah']:.0f}  (total {tot:,})")

    print("\nP4 2024: monthly mean reporting sites vs rate (strip)")
    sites = dict(zip(M, d["sites_month"]))
    ms = [m for m in M if m < "2025-01"]
    for dis in ("ari", "awd"):
        s = monthly_series(d, dis, "strip")
        print(f"  {dis}: r = {fmt(pearson([sites[m] for m in ms], [s[m] for m in ms]))} (n = {len(ms)} months)")


# ---------------------------------------------------------------- weekly (data/clean, laptop only)

def diff_lag_table(
    x: list[float], y: list[float], max_lag: int
) -> list[tuple[int, float | None, int]]:
    """Lag table on week-to-week changes. Differencing removes slow shared trends, which make
    two unrelated series correlate strongly at some lag (spurious correlation of trends)."""
    dx = [b - a for a, b in zip(x, x[1:], strict=False)]
    dy = [b - a for a, b in zip(y, y[1:], strict=False)]
    out = []
    for k in range(max_lag + 1):
        a, b = dx[:len(dx) - k], dy[k:]
        out.append((k, pearson(a, b), len(a)))
    return out


def best_lag_r(x: list[float], y: list[float], max_lag: int) -> float:
    rs = [pearson(x[:len(x) - k], y[k:]) for k in range(max_lag + 1)]
    return max((r for r in rs if r is not None), default=-1.0)


def shift_test(x: list[float], y: list[float], max_lag: int) -> tuple[float, int, int]:
    """Circular-shift test. Rotate y by s weeks (keeps y's own shape and autocorrelation, breaks
    its timing against x) and count how often the best-lag r over k = 0..max_lag is at least the
    observed one. Returns (observed best r, hits, valid shifts); hits / valid is an approximate
    p-value.

    Only s in [max_lag + 1, n - 1 - max_lag] are valid: any other rotation, combined with some k in
    the search window, re-creates the original alignment (s + k = true lag, or true lag + n) and is
    not a null. With n = 45 weeks and max_lag = 20 that leaves 4 shifts: too few to test anything,
    which is itself the finding (one season cannot test a 3-month lag)."""
    obs = best_lag_r(x, y, max_lag)
    n = len(y)
    valid = range(max_lag + 1, n - max_lag)
    hits = sum(best_lag_r(x, y[s:] + y[:s], max_lag) >= obs for s in valid)
    return obs, hits, len(valid)


def load_weekly_strip(weekly: Path | None = None) -> tuple[int, dict, dict, dict, list]:
    """Strip totals per (year, week, disease): sum cases, consultations once per governorate-week.
    Returns (row count, cases[(wk, disease)], cons[wk], gov_cons[wk][gov], sorted weeks)."""
    weekly = weekly or CLEAN / "ewars_weekly.csv"
    if not weekly.exists():
        sys.exit(f"Missing {weekly}. Weekly mode needs the raw EWARS export cleaned on the laptop "
                 "(python3 -I gaza_map/clean_ewars.py). Use monthly mode here.")
    sys.path.insert(0, str(ROOT))
    from gaza_map.trends import drop_untracked, load_weekly  # noqa: E402

    rows, _ = drop_untracked(load_weekly(weekly))
    cases: dict = defaultdict(int)
    cons: dict = defaultdict(int)
    seen: set = set()
    gov_cons: dict = defaultdict(lambda: defaultdict(int))
    for r in rows:
        wk = (r["year"], r["epi_week"])
        cases[(wk, r["disease"])] += r["cases"]
        if (r["governorate"], wk) not in seen:
            seen.add((r["governorate"], wk))
            cons[wk] += r["consultations"]
            gov_cons[wk][r["governorate"]] += r["consultations"]
    return len(rows), cases, cons, gov_cons, sorted(cons)


def run_weekly() -> None:
    n_rows, cases, cons, gov_cons, weeks = load_weekly_strip()
    from gaza_map.trends import low_site_weeks  # noqa: E402
    low = low_site_weeks()

    def rate_series(dis: str) -> dict:
        return {wk: cases[(wk, dis)] * 1000 / cons[wk] for wk in weeks if (wk, dis) in cases and cons[wk] > 0}

    print(f"WEEKLY mode, {n_rows:,} rows, weeks {weeks[0]} .. {weeks[-1]}\n")

    print("P1 seasons: 2025 vs 2026 weekly shape (same epi weeks)")
    for dis in ("ari", "awd"):
        s = rate_series(dis)
        common = [w for (y, w) in weeks if y == 2025 and (2026, w) in s and (2025, w) in s]
        r = pearson([s[(2025, w)] for w in common], [s[(2026, w)] for w in common])
        print(f"  {dis}: r = {fmt(r)} (n = {len(common)} weeks)")

    print("\nP2 scabies/lice(t) vs impetigo(t+k), strip, 2026, k in weeks")
    sc, im = rate_series("ectoparasitic"), rate_series("impetigo")
    keys = [wk for wk in weeks if wk[0] == 2026]
    t = lag_table(sc, im, keys, 20)
    for k, r, n in t:
        if k % 2 == 0 or k in (13,):
            print(f"  k = {k:2d} weeks: r = {fmt(r)}  n = {n}")
    best = max((x for x in t if x[1] is not None), key=lambda x: x[1])
    print(f"  best: k = {best[0]} weeks, r = {fmt(best[1])}, n = {best[2]}  (monthly said ~3 months = ~13 weeks)")

    print("\nP2 robustness (the paper needs these, not just the r above)")
    both = [wk for wk in keys if wk in sc and wk in im]
    if len(both) != len(keys):
        print(f"  note: {len(keys) - len(both)} week(s) missing; "
              "differences assume consecutive weeks")
    x, y = [sc[w] for w in both], [im[w] for w in both]
    print("  first differences (week-to-week change):")
    for k, r, n in diff_lag_table(x, y, 20):  # every k: no picking the nice ones
        print(f"    k = {k:2d} weeks: r = {fmt(r)}  n = {n}")
    obs, hits, shifts = shift_test(x, y, 20)
    print(f"  circular-shift test on levels, k = 0..20: observed best r = {fmt(obs)}; "
          f"{hits} of {shifts} valid shifts reach it")
    if shifts < 19:
        print(f"  -> only {shifts} valid shifts: the smallest possible p is 1/{shifts + 1}. "
              "One season of data cannot test this lag; "
              "treat it as a prediction for the next scabies season.")

    print("\nP3 share of consultations by governorate, weeks 27-52 of 2025 (%)")
    for wk in [w for w in weeks if w[0] == 2025 and w[1] >= 27]:
        tot = sum(gov_cons[wk].values())
        parts = "  ".join(f"{g}: {100 * v / tot:.0f}" for g, v in sorted(gov_cons[wk].items()))
        print(f"  {wk}: {parts}")

    print("\nP4 2024 weekly: reporting sites vs rate")
    sites_csv = CLEAN / "ewars_reporting_sites.csv"
    if sites_csv.exists():
        import csv
        with sites_csv.open(newline="", encoding="utf-8") as f:
            sites = {(int(r["year"]), int(r["epi_week"])): int(r["reporting_locations"]) for r in csv.DictReader(f)}
        for dis in ("ari", "awd"):
            s = rate_series(dis)
            ks = [wk for wk in weeks if wk[0] == 2024 and wk in sites and wk in s]
            print(f"  {dis}: r = {fmt(pearson([sites[k] for k in ks], [s[k] for k in ks]))} (n = {len(ks)} weeks)")
    else:
        print("  ewars_reporting_sites.csv missing: run clean_overview.py first")
    print(f"\n({len(low)} weeks have < 20 reporting sites; P1-P3 above use 2025-2026, where none are low.)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--weekly", action="store_true", help="use data/clean weekly tables (laptop only)")
    run_weekly() if p.parse_args().weekly else run_monthly()


if __name__ == "__main__":
    main()
