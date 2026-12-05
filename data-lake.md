---
title: Coverage notes
---

[Home](./) · **Coverage notes** · [Yield models](yield-models.html)

# Coverage notes

These notes describe the coverage, measurement methods and quality checks behind the yield and nutrient models.

> **Data dates.** Raw lake: 20 November 2026. Model-ready tables: 3 November 2026 (the pre-season table, 23 November).
> Every number and figure on this page was recomputed from those files on 3 December 2026 by re-running our data
> notebook end to end. Nothing on this page is typed by hand from an earlier run.

## What the data covers

| Observation group | What it contributes | Level reported here |
|---|---|---|
| Field measurements and farm surveys | Yield observations from farms and experimental plots | Counts by measurement method, crop and geography |
| Administrative statistics | Yield series for broader areas | Counts by geographic and administrative level |
| Fertiliser trials | Yield response to different nutrient rates and omissions | Trial counts and response summaries by crop or continent |

## 1 · The question

A fertiliser recommendation needs two things:

- the **level** of yield a field can reach this season, which a yield model predicts;
- the **shape** of the response: how much yield one more kg of N, P₂O₅ or K₂O buys at this site. Only fertiliser
  trials show this shape, because their rates vary on purpose and everything else is held equal.

The lake gathers both kinds of evidence in one harmonised table.

| | Count |
|---|---|
| Yield observations | **1,525,766**: maize 647,518 · wheat 259,976 · rice 93,697 · cassava 82,404 · bean 61,484 |
| Usable after quality control | 1,470,762 |
| Sources | 41 |
| Countries | 196 |
| Crops | 24 |
| Fertiliser trials | **25,058**: maize 13,094 · wheat 4,345 · rice 3,015 · soybean 798 · rapeseed 699 (211,351 treatment means, 106 countries, 21 crops) |

## 2 · How yield was measured

Every row records how its yield was measured: a combine's yield monitor, a weighed crop cut, a trial harvest, a farmer's
report, a survey, or an official statistic.

![Labels by measurement method](img/data-lake/methods.png)

| Method | Usable rows | Sources | Countries |
|---|---|---|---|
| Official statistic (district, province, country) | 730,209 | 5 | 195 |
| Trial | 381,811 | 20 | 112 |
| Survey (farmer-declared production ÷ area) | 204,087 | 3 | 28 |
| Crop cut (a sampled area is harvested and weighed) | 89,752 | 10 | 11 |
| Farmer report | 61,715 | 2 | 3 |
| Yield monitor (combine harvester) | 3,188 | 5 | 7 |

Observations are concentrated in a few large collections. Training weights reduce their dominance so that smaller collections also contribute.
The method is also given to the model, so it can learn that yields measured in different ways sit at different levels
(section 5).

## 3 · Where the data is

Country shading summarises field observations on the left and subnational statistics on the right.

![Coverage by country](img/data-lake/coverage-by-country.png)

- Field, plot or trial observations cover 113 countries. Subnational statistics cover 87, and the national series covers 195.
- Most field labels: Australia, Nigeria, Mexico, Malawi, India, Ethiopia, Rwanda, Colombia, Kenya, China.

![Field labels by crop and continent](img/data-lake/crop_by_continent.png)

**Gaps.** Central Asia, the Middle East and Southeast Asia have few or no field labels. Roots, tubers and pulses are
thin outside Africa.

## 4 · When the data is

The model's features come from satellites and weather reanalysis, so **2001–2024 is the modelling window**. 89.5 % of
field labels fall inside it. Older rows stay in the lake and feed the history features.

![Aggregate observations by harvest year and administrative level](img/data-lake/coverage-by-year.png)

## 5 · From raw to model-ready

| Step | Rows |
|---|---|
| Lake | 1,525,766 |
| After quality control (implausible values, outliers, duplicates, points off land) | 1,470,762 |
| Inside 2001–2024 with a season window | 1,051,032 |
| of which field, plot or trial labels | 632,313 |
| of which official statistics | 418,719 |

- **Target:** log of yield in t/ha. Yield errors are proportional: 0.5 t/ha matters a lot at 1 t/ha and little at
  10 t/ha.
- **Season window.** Observed dates are available for 20.9% of rows. The other windows use crop calendars.
- **Evaluation:** fixed folds by country, by year and by 2° spatial block. Leave-one-country-out and leave-one-year-out
  are the honest tests.

![Yield by crop and measurement method](img/data-lake/yield_by_method.png)

Yields differ by method: trials and yield monitors sit high, surveys and crop cuts on smallholder fields sit low. This
is why the method is given to the model.

![Season timing and weather totals](img/data-lake/season.png)

## 6 · Fertiliser response evidence

| Trial design | What it measures | Fits |
|---|---|---|
| Rate (≥ 3 rates, including 0) | a full response curve, the optimum rate | N 1,864 · P₂O₅ 5,179 · K₂O 316 |
| Omission (full NPK vs. NPK minus one nutrient) | how much the field loses without that nutrient | N 4,544 · P₂O₅ 9,954 · K₂O 4,724 |
| Contrast (2 rates) | kg of grain per kg of nutrient | N 4,094 · P₂O₅ 4,122 · K₂O 3,171 |

![Nitrogen response in the trial data](img/data-lake/n_response.png)

**Optimum N rates** (median over responsive rate trials with a good fit, kg N/ha). AONR is the rate that gives the most
yield; EONR is the most profitable rate when 1 kg of N costs as much as *r* kg of grain.

| Crop | AONR | EONR, r = 3 | EONR, r = 6 | EONR, r = 10 |
|---|---|---|---|---|
| Maize | 172 | 161 | 151 | 130 |
| Wheat | 192 | 188 | 173 | 153 |
| Rice | 125 | 121 | 112 | 102 |
| Sorghum | 120 | 110 | 93 | 82 |

![Distribution of optimum N rates and omission gaps](img/data-lake/optimum_n.png)

**Yield without one nutrient, as a share of full NPK** (median of omission trials):

| Continent | Without N | Without P₂O₅ | Without K₂O |
|---|---|---|---|
| Africa | 0.69 | 0.80 | 0.91 |
| Asia | 0.80 | 0.90 | 0.91 |
| Europe | 0.23 | 0.56 | 0.79 |
| North America | 0.72 | 0.98 | 0.99 |

N limits yield almost everywhere; K rarely does.

## 7 · Is it enough?

| Continent | Field labels 2001–24 | Trials | N rate curves | P₂O₅ rate curves | K₂O rate curves | Omission experiments | Trials with measured soil |
|---|---|---|---|---|---|---|---|
| Africa | 335,775 | 7,495 | 373 | 454 | 65 | 3,388 | 336 |
| Asia | 86,554 | 11,575 | 78 | 4,713 | 217 | 7,213 | 0 |
| Europe | 6,132 | 738 | 470 | 3 | 3 | 278 | 0 |
| North America | 80,065 | 1,578 | 881 | 8 | 14 | 64 | 0 |
| Oceania | 90,533 | 3,339 | 8 | 1 | 0 | 0 | 0 |
| South America | 33,255 | 333 | 54 | 0 | 17 | 51 | 0 |

- **Yield prediction:** enough to train and to test honestly for maize, wheat, rice, soybean and sorghum in the
  Americas, Europe, Africa and South Asia. Elsewhere, predictions rest on official statistics and should be flagged as
  less certain.
- **N recommendations:** response curves are plentiful for US maize and for African and Ethiopian cereals.
- **P and K recommendations:** mostly omission and two-rate trials. P rate curves come mostly from China; K rate curves
  are few everywhere. Optimum P and K rates outside those regions are extrapolations.
- **Soil tests:** only 336 trials (northern Nigeria) have laboratory soil analysis. Other soil values come from mapped estimates.

**Data that would help most:** P and K rate trials outside Africa, rice N trials in Southeast Asia and North Africa,
on-farm N strips with yield monitors, and trials that report soil tests.

## Licences

The underlying records retain their original licence terms. The public summaries report aggregate counts and statistics. Access to individual records and field locations depends on the applicable terms.
