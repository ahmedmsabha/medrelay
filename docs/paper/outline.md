# Paper outline (4 pages)

> **Ahmed writes every sentence of the paper.** This file gives the skeleton: what each section must
> do, the exact numbers it may use, its figure, and questions to answer in your own words.
> Every number below comes from `gaza_map/patterns.py` (monthly and `--weekly`) run on 2026-12-19,
> data to epi week 45 of 2026. If the data are rebuilt, rerun and update this file first.

**Working title:** Healthcare Trends in a Crisis-Hit Area: A Data-Driven Study of the Gaza Strip, 2024–2026

**Possible sharper title (your call):** *Reading Syndromic Surveillance in a War Zone: Reporting Bias,
Displacement and a Scabies–Impetigo Lag in Gaza, 2024–2026*

**One-sentence contribution (write your own version first, then compare):**
Public crisis surveillance data can show real patterns, but only after correcting for changing
reporting coverage and testing lagged correlations against trend artefacts; we show both the patterns
and how much of the obvious signal disappears under those checks.

**Format:** arXiv preprint, LaTeX, two columns or 11pt one column, ≤ 4 pages + references.
Likely category: stat.AP (primary), cs.CY (cross-list). Three figures maximum.

---

## Page budget

| Section | Length | Figure |
|---|---|---|
| Abstract | 150–200 words | — |
| 1 Introduction | ~0.5 page | — |
| 2 Data | ~0.5 page | — |
| 3 Methods | ~0.6 page | — |
| 4 Results | ~1.5 pages | Fig 1, 2, 3 |
| 5 Limitations | ~0.4 page | — |
| 6 Conclusion | ~0.2 page | — |

---

## Abstract (write it last)

Four sentences: the problem (crisis surveillance data are public but hard to read), the data (EWARS,
17 syndromes, 5 governorates, Jan 2024 – Nov 2026), the methods (pooled rates, coverage correction,
lagged correlation with robustness checks), the main results (one number each for P4, P3, P2, P1) and
one honest sentence on limits.

## 1 Introduction

Must answer:
- Why does surveillance matter in Gaza now? (crowding, water and sanitation collapse, displacement)
- Why can't we read the dashboard's rates at face value? (the number of reporting sites changed ~6×)
- What does this paper add? (three patterns + the checks that tell which ones survive)

Questions for you: What made you start this? What would a health planner wrongly conclude from the raw
dashboard? Keep it to three short paragraphs.

## 2 Data

Facts to state:
- Source: WHO / MoH EWARS public dashboard, weekly, by governorate, 17 non-injury syndromes, epi week 1
  of 2024 to epi week 45 of 2026. Cite the dashboard with access date.
- Unit: suspected cases per 1,000 consultations at reporting facilities. This is a **proxy, not incidence**.
- Coverage: median weekly reporting sites 32.5 in 2024 vs 201 in 2026; 14 weeks had < 20 sites (all in 2024).
- Cleaning summary (from `clean_ewars.py`): what you dropped and why (late-added diseases, empty weeks).
  Point to the repo for detail.
- External data used only as support: OCHA Humanitarian Situation Report 17 Apr 2026 (Site Management
  Cluster alert system: skin infections in 1,322 of 1,644 displacement sites, 81%, 7–13 Apr 2026).

## 3 Methods

Describe, one short paragraph each:
1. **Pooled rates:** sum cases and consultations across governorates first, then divide (never average
   rates). Consultations counted once per governorate-week. A week with no consultations is missing, not 0.
2. **Coverage check (P4):** Pearson r between reporting sites and rate, 2024 only.
3. **Consultation share (P3):** each governorate's share of all consultations per week.
4. **Seasonal repeat (P1):** r between the 2025 and 2026 weekly curves on the same epi weeks.
5. **Lag analysis (P2):** r(scabies/lice rate at week t, impetigo rate at week t+k), k = 0–20, 2026.
   Robustness: (a) the same on first differences (week-to-week change), which removes shared trends;
   (b) a circular-shift test: rotate the impetigo series and count how often the best-lag r is at least
   the observed one. Only rotations that cannot recreate the true alignment inside the lag window are a
   fair null; with 45 weeks and k ≤ 20 there are just 4, so the test cannot reach significance. Say so:
   it is a limit of one season of data, not a failed test.

Concept to explain in one or two sentences (you should be able to say it out loud): two series that both
rise and fall slowly will correlate strongly at some lag even if they are unrelated, so a high r on
levels with n = 33 weeks is much weaker evidence than it looks.

## 4 Results

Order: start with the bias (it explains why the rest needs care), then the strongest-looking pattern and
its stress test, then the rest.

### 4.1 Reporting coverage biases 2024 rates (P4) — Fig 1

| Measure | Weekly (n = 51) | Monthly (n = 12) |
|---|---|---|
| r(sites, ARI rate), 2024 | −0.54 | −0.65 |
| r(sites, AWD rate), 2024 | −0.63 | −0.73 |

Say: fewer sites → higher rates, so 2024 is not comparable with 2025–2026. Fig 1: sites (bars) and ARI
rate (line) per week, 2024.

### 4.2 Care-seeking followed displacement (P3) — Fig 3 (or merge into text if space runs out)

Weekly share of consultations, Gaza governorate: 35–39% in weeks 27–35 of 2025 → 9% in week 38 → 2% in
weeks 40–41 → back to 26–27% by weeks 50–52. Deir al-Balah + Khan Yunis together: ~62% → ~97%.
Do **not** name the cause unless you cite a dated source (an OCHA report for Aug–Oct 2025). Without one,
write "coincides with" and leave the cause open.

### 4.3 Impetigo follows scabies/lice by 2–3 months (P2) — Fig 2

| Test | Result |
|---|---|
| Levels, weekly, 2026 | best k = 12 weeks, r = 0.95, n = 33; k = 0: r = −0.26 |
| Levels, monthly, 2026 | best k = 3 months, r = 0.96, n = 8 |
| Per governorate (monthly) | best k 2–3 months, r 0.92–0.94 in 4 of 5; **Rafah r = 0.10** |
| First differences, weekly | r = 0.23–0.50 for k = 7–14 weeks (max 0.50 at k = 11, 0.49 at 13); k = 0: r = 0.03; noisy beyond 14 |
| Circular-shift test (levels) | 0 of 4 valid shifts reach it; smallest possible p = 0.2, so **untestable** with one season |

How to state it honestly: the delay is consistent (same window in levels, differences, monthly and four
of five governorates) and fits known clinical sequence (scabies → secondary bacterial skin infection,
WHO scabies fact sheet), but the strength of the link is modest once trends are removed, and one season of
data cannot test it. End with a falsifiable prediction: if the lag is real, impetigo should peak about
12 weeks after the next scabies peak (2027). Rafah: impetigo stays at 60–87 per 1,000
whatever scabies does, with only ~10k consultations a month: a few facilities drive it.

Fig 2: two panels. Left: scabies and impetigo weekly rates, 2026. Right: r against lag k for levels and
for differences (this panel *is* the contribution).

### 4.4 Seasons repeat, partly (P1) — text only

ARI weekly 2025 vs 2026 shape r = 0.79 (monthly 0.87); AWD r = 0.50 (monthly 0.60), n = 45 weeks.
ARI peak Jan 2026 (176.7 per 1,000, monthly). AWD's 2025 maximum is Nov 2025 (72.0), cause unknown.
Say "repeated in 2025 and 2026", never "a seasonal cycle" (two years only).

Optional one line: acute jaundice syndrome rose together in all governorates Nov–Dec 2025 (strip
0.3 → 2.0); flag as a signal worth follow-up, not a finding.

## 5 Limitations

At least these, one line each: proxy not incidence; reporting coverage changes; only facilities that
report; two comparable years; lag result is correlation, modest after detrending, untestable with one season; no individual-level data; governorate level hides camps; suspected, not confirmed cases.

## 6 Conclusion

Two or three sentences: what survives the checks, what does not, and what a surveillance team should do
(publish site counts with every rate; test lags against detrended data).

## References to collect (verify each before citing)

- WHO / MoH EWARS Gaza dashboard (URL, access date)
- WHO scabies fact sheet
- OCHA Humanitarian Situation Report, 17 Apr 2026
- One reference on spurious correlation of trending / autocorrelated time series (e.g. Yule 1926)
- One reference on syndromic surveillance in humanitarian settings (to find)
- Your own repo and map site (code and data availability statement)

## Before submitting

- [ ] Every number traced to `patterns.py` output or a cited source
- [ ] Figures regenerated from the same data build
- [ ] Mentor has read the draft
- [ ] arXiv endorsement arranged (first submission in stat.AP / cs.CY may need one)
- [ ] Statement that AI tools assisted (analysis, figures, language review) and how
