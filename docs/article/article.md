# LinkedIn article: final text

**Headline:** Three patterns in Gaza's disease surveillance data, 2024–2026

**Cover image:** `cover-map.png`

---

A few weeks ago I built an interactive map of non-injury diseases in the Gaza Strip, using the public surveillance dashboard of WHO and the Palestinian Ministry of Health (EWARS). It covers 17 diseases, reported weekly for five governorates, from January 2024 to November 2026. In this article I look past the basic numbers and share three patterns I found.

One note first. The number of facilities that report changes a lot: a median of 32.5 per week in 2024, and 201 in 2026. So I don't compare raw case counts. I use suspected cases per 1,000 consultations, which is a proxy, not a true infection rate. For the same reason, 2024 is not directly comparable with later years, so the patterns below use 2025 and 2026.

## 1. Two diseases, two seasons

[Image: chart1-seasons.png]

Respiratory infections rise in winter and fall in summer. They reached 176.7 per 1,000 consultations in January 2026, and dropped to about 93 by July. The monthly shape in 2026 closely followed 2025 (correlation r = 0.87).

Watery diarrhoea moves the other way. It rose in summer: 63.9 in July 2025 and 49.6 in June 2026, against about 30 in February and March. There was also one extra spike, 72.0 in November 2025, that breaks the pattern. I don't yet know why.

Two years is not enough to call this a fixed cycle. But the same shape appearing twice gives a clear starting point for planning.

## 2. Impetigo followed scabies by about three months

[Image: chart2-scabies-impetigo.png]

This is the pattern I found most interesting. Scabies and lice rose through spring 2026 and peaked in May and June (about 44 per 1,000 consultations). Impetigo, a bacterial skin infection, peaked later, in August (24.3).

When I compared the two series month by month, the link was weak in the same month. But scabies in one month matched impetigo three months later very closely (r = 0.96).

This fits what WHO says about scabies: scratching damages the skin, and bacteria can then cause secondary infections such as impetigo ([WHO scabies fact sheet](https://www.who.int/news-room/fact-sheets/detail/scabies)). Still, this is a correlation on 8 monthly points, not proof of cause. I am now testing it on weekly data and for each governorate.

## 3. Where people sought care moved south, then back

[Image: chart3-consultation-share.png]

Consultations are usually only the denominator, but they also show where people are getting care. Gaza governorate's share of all consultations fell from 37% in July 2025 to 5% in October. Over the same months, Deir al-Balah and Khan Yunis together rose from 60% to 94%. By December, Gaza was back to 26%.

So the denominator itself tracks how people and services moved, and that changes how every rate in those months should be read.

## Limits

These are suspected cases from reporting facilities only. Consultations include war injuries. Some weeks were never reported, and a missing week is not a zero. This is a reading of published data, not a health assessment and not medical advice.

## What's next

I will test these patterns on weekly data and for each governorate, and write them up as a short research paper.

The map: https://ahmedmsabha.github.io/medrelay/
Code and notes: github.com/ahmedmsabha/medrelay

Data: WHO / Palestinian Ministry of Health (EWARS).

---

**Intro text for the share post:**

> I looked past the basic numbers in Gaza's disease surveillance data and found three patterns, including skin infections that followed each other by three months. Charts and limits inside.
