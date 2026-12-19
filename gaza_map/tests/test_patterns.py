import csv
from datetime import date, timedelta

from gaza_map import patterns
from gaza_map.patterns import lag_table, pearson


def test_pearson_basic_and_degenerate():
    assert round(pearson([1, 2, 3], [2, 4, 6]), 6) == 1.0
    assert round(pearson([1, 2, 3], [3, 2, 1]), 6) == -1.0
    assert pearson([1, 1, 1], [1, 2, 3]) is None  # no variance: no r, not 0
    assert pearson([1, 2], [1, 2]) is None        # too few points


def test_lag_table_finds_a_shifted_copy():
    x = {i: v for i, v in enumerate([0, 1, 5, 2, 0, 0, 3, 0])}
    y = {i + 2: v for i, v in x.items()}  # y is x delayed by 2
    keys = list(range(10))
    best = max((t for t in lag_table(x, y, keys, 4) if t[1] is not None), key=lambda t: t[1])
    assert best[0] == 2 and round(best[1], 6) == 1.0


def test_monthly_mode_reproduces_published_numbers(capsys):
    patterns.run_monthly()
    out = capsys.readouterr().out
    assert "ari: r = +0.87" in out                  # article: r = 0.87
    assert "k = 3 month(s): r = +0.96  n = 8" in out  # article: r = 0.96 at 3 months
    assert "2025-10: gaza 5  dab+ky 94" in out       # article: 5% and 94%
    assert "highest month since 2025: 2025-11 = 72.04" in out  # the November spike


def test_weekly_mode_runs_on_a_tiny_synthetic_table(tmp_path, monkeypatch, capsys):
    path = tmp_path / "ewars_weekly.csv"
    start = date(2025, 12, 28)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["governorate", "year", "epi_week", "week_start", "disease", "age_group",
                               "cases", "deaths", "consultations"])
        w.writeheader()
        sc = [3, 9, 4, 15, 7, 22, 5, 11, 30, 8, 2, 17, 26, 6, 13, 1, 19, 10, 24, 12, 4, 28, 9, 16, 3, 21, 7, 14, 25, 18]
        for i in range(30):
            imp = 2 * sc[i - 3] + 1 if i >= 3 else 1  # impetigo = scabies delayed by 3 weeks
            for dis, cases in (("ectoparasitic", sc[i]), ("impetigo", imp),
                               ("ari", 100 + i), ("awd", 40 + i % 5)):
                w.writerow({"governorate": "Gaza", "year": 2026, "epi_week": i + 1,
                            "week_start": (start + timedelta(weeks=i)).isoformat(), "disease": dis,
                            "age_group": "all", "cases": cases, "deaths": "", "consultations": 1000})
    monkeypatch.setattr(patterns, "CLEAN", tmp_path)
    patterns.run_weekly()
    assert "best: k = 3 weeks, r = +1.00" in capsys.readouterr().out
