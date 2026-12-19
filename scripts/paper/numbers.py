"""Print every number the paper's key-facts table and appendices use, from the site's data.json.

    python3 -I scripts/paper/numbers.py

Runs anywhere (data.json is in the repo). The key facts are computed exactly as the site's
findingsHtml() in gaza_map/site/app.js computes them, so paper and site cannot disagree.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / "gaza_map/site/data/data.json").read_text(encoding="utf-8"))
Y = str(D["meta"]["last_year"])
GOVS = ["gaza", "north_gaza", "deir_al_balah", "khan_yunis", "rafah"]


def strip(dis: str, year: str) -> dict | None:
    return D["yearly"].get(dis, {}).get("strip", {}).get(year)


def key_facts() -> None:
    print(f"KEY FACTS ({Y}, data to week {D['meta']['last_week']})")
    ari = strip("ari", Y)
    print(f"  F1 ARI {ari['per_1000']} per 1,000, {ari['cases']:,} suspected cases")
    skin = [strip(k, Y) for k in ("ectoparasitic", "impetigo", "chickenpox")]
    awd = strip("awd", Y)
    skin_rate = round(sum(s["cases"] for s in skin) * 100000 / awd["consultations"]) / 100
    print(f"  F2 skin (scabies/lice + impetigo + chickenpox) {skin_rate} per 1,000 vs AWD {awd['per_1000']}")
    g = sorted(((D["yearly"]["awd"][k][Y]["per_1000"], k) for k in GOVS
                if Y in D["yearly"]["awd"].get(k, {})), reverse=True)
    print(f"  F3 highest AWD governorate: {g[0][1]} {g[0][0]} (lowest {g[-1][1]} {g[-1][0]})")
    hs = D["herams"]["hsdu"]
    print(f"  F4 HeRAMS HSDUs at least partially functioning: {sum(v[1] for v in hs.values())} of "
          f"{sum(v[0] for v in hs.values())} (June 2025); by governorate {hs}")
    p = [r["pct"] for r in D["supply"]]
    print(f"  F5 essential medicines at zero stock: {min(p)}-{max(p)}% across "
          f"{len(p)} source-dates; latest {D['supply'][-1]['pct']}% ({D['supply'][-1]['as_of']})")
    o = D["overview"]
    print(f"  F6 mean reporting delay {o['2024']['mean_delay_days']} -> {o[Y]['mean_delay_days']} days; "
          f"completeness {round(o['2024']['mean_completeness'] * 100)}% -> "
          f"{round(o[Y]['mean_completeness'] * 100)}%")


def disease_table() -> None:
    print("\nAPPENDIX A: strip rate per 1,000 by year (yearly totals in data.json; * = not comparable)")
    for dis in D["yearly"]:
        cells = []
        for y in ("2024", "2025", "2026"):
            v = strip(dis, y)
            cells.append("-" if v is None else f"{v['per_1000']}{'' if v['comparable'] else '*'}")
        tot = strip(dis, Y)
        print(f"  {dis:22s} {'  '.join(f'{c:>8s}' for c in cells)}   cases {Y}: "
              f"{tot['cases'] if tot else '-'}")


def under5() -> None:
    print("\nAPPENDIX B: under-5 share of AWD cases (%)")
    for g in GOVS:
        print(f"  {g:14s} {D['awd_under5_share'][g]}")


def herams() -> None:
    print("\nAPPENDIX C: HeRAMS NCD and mental health domain, % [available, partial, not available, "
          "not normally provided]")
    for k, v in D["herams"]["domains"].items():
        print(f"  {k:14s} {v.get('NCD and mental health')}")
    print("  services (strip): available / partial / not available")
    for r in D["herams"]["ncd"]:
        print(f"    {r['en'][:55]:55s} {r['available']:>3} {r['partial']:>3} {r['not_available']:>3}")


def supply() -> None:
    print("\nAPPENDIX D: essential medicines at zero / out of stock, by source")
    for r in D["supply"]:
        print(f"  {r['as_of']:10s} {r['pct']:>3}%  {r.get('wording', '')}  {r.get('source_ref', r)}")
    for r in D.get("service_signals", []):
        print(f"  service points functioning: {r}")


def coverage() -> None:
    print("\nCOVERAGE: weeks reported / expected")
    for g in GOVS:
        print(f"  {g:14s} " + "  ".join(f"{y}: {v[1]}/{v[0]}" for y, v in D["coverage"][g].items()))


if __name__ == "__main__":
    key_facts()
    disease_table()
    under5()
    herams()
    supply()
    coverage()
