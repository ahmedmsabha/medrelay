# Healthcare Trends in Gaza: status and handover

> **Read this first in any new chat about the Gaza map, the article, the paper or the video.**
> It is the single place that says what is done, what was promised, and what comes next.
> Last updated: 2026-12-19.

## 1. What the project is

- **Working title (mentor's suggestion):** "Healthcare Trends in a Crisis-Hit Area: A Data-Driven Study of the
  Gaza Strip, 2024–2026". The site still shows the old name "Gaza Disease & Care Map"; renaming it is open (§5).
- **What exists:** a static bilingual map of non-injury diseases built from the public WHO / MoH EWARS
  dashboard (17 diseases, weekly, 5 governorates, Jan 2024 to epi week 45 of 2026). Code in `gaza_map/`,
  site at https://ahmedmsabha.github.io/medrelay/ , full Arabic guide of how it was built (outside the repo).
- **Joint project with Ahmed's mentor** (Wasla Connect). The mentor reviews the work and asked for
  findings that go *deeper than basic metrics*.

## 2. What the mentor asked for

1. Rename the project (title above).
2. A **4-page research paper** ("the more detailed writeup"). AI tools may assist, but the content must be
   primarily Ahmed's own work. Aim: arXiv, then a conference.
3. **Media:** a short one-page article (done) **plus a short video** (not done).

## 3. Status

| Item | Status | Where |
|---|---|---|
| Map site | Done, live | `gaza_map/site/` |
| Deeper patterns (monthly) | Done | `gaza_map/patterns.py`, §4 |
| LinkedIn article | **Published 2026-12-06** | https://www.linkedin.com/pulse/three-patterns-gazas-health-surveillance-data-ahmed-m-m-abu-sabha-fd3se · text `docs/article/article.md` |
| Article charts + cover | Done | `docs/article/*.png`, script `scripts/article/charts.js` |
| LinkedIn share post (mentor + Wasla Connect tagged) | Posted (confirm) | — |
| Patterns on **weekly** data | **Done 2026-12-19** (see §4a) | `python3 -I gaza_map/patterns.py --weekly` |
| Video (60–90 s, scabies → impetigo) | **Not done** | — |
| Paper outline | **Done 2026-12-19** | `docs/paper/outline.md` |
| Paper draft (4 pages + appendices) | **Draft v2 done 2026-12-19**: rebuilt around the map (system section, key-facts table, screenshot) with appendices for all 17 syndromes, coverage, under-5 AWD, HeRAMS services and medicine stock. Every outside source opened and checked in Chrome (`docs/paper/verification-log.md`). Drafted by Claude at Ahmed's request; Ahmed to review and rewrite, then fill the TODOs (affiliation, co-author, repo public, AI-use statement) | `docs/paper/main.tex`, `docs/paper/draft-v2.pdf` |
| Rename site / README | Not done | `gaza_map/site/index.html`, READMEs |

**Dates.** Ahmed first promised: video 10 Dec, outline 14 Dec, draft 24 Dec. These were missed. On
2026-12-19 the mentor asked for an update; the suggested reply proposed **video 22 Dec, outline 24 Dec,
draft 3 Jan 2027**. Confirm which dates were actually sent before planning.

## 4. Findings so far (monthly, from `data.json`; reproduce with `python3 -I gaza_map/patterns.py`)

All rates are suspected cases per 1,000 consultations at reporting facilities: a proxy, not incidence.
2024 is not comparable with later years (median weekly reporting sites 32.5 in 2024 vs 201 in 2026).

| # | Pattern | Numbers | Caveat |
|---|---|---|---|
| P2 | **Impetigo follows scabies/lice by ~3 months** (strongest) | Strip, 2026: r(scabies t, impetigo t+3 months) = 0.96, n = 8; same month r = −0.25. Scabies peak May–Jun 2026 (~44), impetigo peak Aug 2026 (24.3). Per governorate, best lag 2–3 months: Gaza 0.94, North Gaza 0.93, Deir al-Balah 0.92, Khan Yunis 0.94; **Rafah 0.10** | 7–8 monthly points; correlation, not cause. Rafah impetigo stays 60–87 whatever scabies does (only ~10k consultations/month: a few facilities drive it). Fits WHO: scabies → secondary bacterial skin infection (cite the WHO scabies fact sheet) |
| P1 | ARI rises in winter, AWD in summer | ARI Jan 2026 = 176.7 vs ~93 in Jul; 2025 vs 2026 monthly shape r = 0.87. AWD Jul 2025 = 63.9, Jun 2026 = 49.6, ~30 in Feb–Mar; shape r = 0.60 | Only two comparable years: say "repeated in 2025 and 2026", never "cycle". **AWD's 2025 maximum is Nov 2025 (72.0), cause unknown** |
| P3 | Consultations track displacement | Gaza governorate share of all consultations: 37% (Jul 2025) → 5% (Oct) → 26% (Dec). Deir al-Balah + Khan Yunis: 60% → 94% | Do **not** name a cause without a dated source (e.g. an OCHA report for Aug–Oct 2025) |
| P4 | Reporting bias, measured | 2024: monthly mean sites vs rate r = −0.65 (ARI), −0.73 (AWD), n = 12 | Weekly: −0.54 / −0.63, n = 51 (§4a) |
| — | Acute jaundice syndrome rose together in all governorates Nov–Dec 2025 (strip 0.3 → 2.0) | — | Not yet in the article |
| — | Rafah ARI 1–6 per 1,000 Apr–Sep 2025, then 162 in Oct: facility mix changed, not disease | — | Example of case-mix artefact |

## 4a. Weekly results (2026-12-19, data to epi week 45 of 2026)

Run on the laptop with `python3 -I gaza_map/patterns.py --weekly`. All four patterns hold in direction;
the weekly numbers are a little weaker, and **P2 is much weaker once trends are removed**.

| # | Weekly result |
|---|---|
| P1 | 2025 vs 2026 shape: ARI r = 0.79, AWD r = 0.50 (n = 45 weeks) |
| P2 levels | best k = 12 weeks, r = 0.95, n = 33; k = 0: r = −0.26 |
| P2 changes | first differences: r = 0.23–0.50 at k = 7–14 weeks (max 0.50 at k = 11), r = 0.03 at k = 0, noisy beyond 14 (n = 30–44) |
| P2 shift test | Not informative: with 45 weeks and k up to 20 only 4 rotations cannot recreate the alignment. A naive version that used all 44 rotations gave "p ≈ 0.11"; that was wrong (rotations near the true alignment wrap back to it) |
| P3 | Gaza governorate share 35–39% (weeks 27–35 of 2025) → 9% (wk 38) → 2% (wk 40–41) → 26–27% (wk 50–52) |
| P4 | 2024 sites vs rate: ARI r = −0.54, AWD r = −0.63 (n = 51 weeks) |

**What this means for P2:** the 2–3 month delay is consistent (levels, changes, monthly, four of five
governorates), but one season of data cannot test it statistically. Write it as a pattern plus a
**prediction**: if real, impetigo should peak about 12 weeks after the next scabies peak (2027). Never
present r = 0.95/0.96 alone as evidence.

## 5. Outside sources checked (2026-12-08)

| Source | What it really says | Use |
|---|---|---|
| OCHA Humanitarian Situation Report, 17 Apr 2026, section "Pests, rodents and public health" | Site Management Cluster alert system, 7–13 Apr 2026: skin infections or rashes (scabies, lice, bedbugs, other ectoparasites) reported in **1,322 of 1,644 displacement sites (81%)**; rodents/pests in 1,326 sites (81%), ~1.45 million people; sewage 61%, solid waste 56%, stagnant water 24% of sites. ">70,000 rodent and ectoparasitic cases in 2026" from health partners | **Independent** of EWARS (sites, not facilities) and in time with the scabies rise. The 70,000 is EWARS again (our data: 70,618 Jan–Mar), so not independent |
| UNICEF WASH update, 29 May 2026 | "skin diseases are widespread in **48 per cent**" **of displacement sites**. No footnote or data source for that sentence | 48% is a share of **sites**, not of people. Never write "48% of displaced people" |
| PAL Indicators Hub (WASH sector) | Re-publishes the figures above; its AWD and ectoparasite numbers match EWARS (81,000 vs our 80,988 Jan–Feb 2026; 496,000 vs our 494,967 for 2025) | Not an independent source. Cite the primary report instead |

## 6. Rules for this work

- **Ahmed writes the paper, article and posts in his own words.** Claude analyses, draws charts, builds
  outlines, checks numbers and reviews language. The mentor requires the paper to be primarily Ahmed's.
- Every number must come from `patterns.py`, `trends.py` or a named, dated primary source.
- No causes without a source. No drug names or doses. Not medical advice.
- Always report n with r. Monthly results are provisional until the weekly run agrees.
- Do not put personal details (applications, grades, emails, family) in this public repository.

## 7. Next steps, in order

1. **Video (60–90 s):** screen recording of `docs/article/chart2-scabies-impetigo.png` and the site's impetigo
   view (`?lang=en&tab=disease&disease=impetigo&year=2026`), Ahmed's voice. Claude can draft a script to read.
2. ~~**Weekly check (laptop)**~~ done 2026-12-19, §4a. To rerun: `python3 -I gaza_map/clean_ewars.py`,
   `python3 -W ignore -m gaza_map.clean_overview`, then `python3 -I gaza_map/patterns.py --weekly`. If the weekly best lag is
   ~9–14 weeks and r stays high, P2 holds.
3. ~~**Paper outline**~~ done: `docs/paper/outline.md`. Original plan: Introduction (surveillance in crisis, why rates mislead) · Data (EWARS,
   coverage, reporting sites) · Methods (pooled rates, late-added diseases, low-site weeks, lag correlation) ·
   Results (P2, P1, P3, P4 with one figure each) · Limitations · Conclusion. Cite the OCHA/SMC data as
   external support for P2.
4. **Draft v2 exists** (`docs/paper/draft-v2.pdf`; v1 kept for comparison). Source check found one error: the 16% stock figure from WHO Sitrep 61 is a West Bank figure; it was removed from the site and tests. The Health Cluster (Nov 2025) and PCBS (WHD 2026) figures could not be found online, so the paper leaves them out. Next: Ahmed reviews and rewrites it, mentor reads it, then arXiv (first submission: may need an endorsement; likely category cs.CY or stat.AP).
5. Rename the site and READMEs to the new title.

## 8. Files

| Path | What |
|---|---|
| `gaza_map/patterns.py` | All four patterns, monthly (repo) or weekly (laptop) |
| `gaza_map/tests/test_patterns.py` | Checks that the published numbers are reproduced |
| `docs/article/` | Published article text, cover image, three charts |
| `scripts/article/charts.js` | Redraws the charts from `data.json` (Node + Playwright) |
| `docs/gaza-map-launch.md` | Earlier launch checklist and post drafts |
| `docs/data-sources.md` | Source inventory and verification log |
