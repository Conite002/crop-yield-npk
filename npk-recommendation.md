---
layout: report
title: NPK recommendation
eyebrow: Fertiliser response / Held-out trials
dek: How much N, P₂O₅ and K₂O a field should receive when it has no trial of its own, and how far a site-specific answer can travel from the trials it was learned from.
source_line: "Based on Notebook 20 · Model-ready trial table 3 Nov 2026 · Every number recomputed on 5 Dec 2026"
results:
  - label: Trials used
    value: "16,403"
    unit: 91 countries, 20 crops
  - label: Gain inside a trial network
    value: "+0.086"
    unit: within-trial R² over one curve per crop
  - label: Gain in a new country
    value: "none"
    unit: without plots on the field
---

## The question

A fertiliser recommendation needs the **response** of yield to N, P and K at a site, not the yield level. Yield levels
are confounded: better-off farmers on better soils apply more and harvest more. The response is only identified inside
trials, where rates vary on purpose and everything else is held equal.

So every trial is treated as one small controlled experiment, and the models learn only from **differences between the
plots of the same trial**. The data are 16,403 trials with 65,144 treatments (distinct N, P, K combinations), on 11,261
sites in 91 countries.

## The method

1. **A site encoder** turns free public information about a site (soil maps, terrain, climate normals, crop, irrigation)
   into the parameters of a response surface: how much yield is lost without each nutrient, and how fast each kg closes
   that gap (a Mitscherlich–Baule surface). It is trained on within-trial differences only, so anything that moves all
   plots of a trial together (soil fertility, season, variety, management) cannot leak into the response.
2. **Analog trials.** For a new field, the most similar trials (in the encoder's response space, and the nearest trials of
   the same crop) are retrieved, and the response is refitted on their observed differences, pulled towards the encoder's
   estimate. We call this RAAR (response-aware analog retrieval).
3. **Local evidence**, when it exists (an earlier trial on the same site, or a few plots harvested on the field itself),
   enters through the same step with a large weight.

**Baselines.** One response curve per crop (the "blanket" curve), a gradient-boosting yield model queried at different
rates (the usual machine-learning recipe), analogs found in raw covariate space, and the same encoder trained on yield
level instead of differences.

## How it is scored

Three transfer tests, each with five folds, a trial never split:

| Test | Held out together | The situation it stands for |
|---|---|---|
| New site | every trial of one site | a new field inside an existing trial network |
| New region | every trial of a 2° × 2° block (about 220 km) | a district with no trials |
| New country | every trial of a country | a country with no trials at all |

- **Response skill** is the within-trial R²: observed and predicted log yields are centred inside each trial, so only the
  differences between treatments count. The blanket curve already scores well above zero, because "fertiliser raises
  yield" is true almost everywhere; the comparison that matters is against it.
- **Decision value** is read from plots that were really harvested. On each held-out cereal trial with three or more
  treatments (10,871 trials), the recommender picks the treatment with the highest predicted profit, and we read the
  profit that plot actually produced. **Regret** is the profit of the best harvested treatment minus that of the chosen
  one, in tonnes of grain per hectare. The best plot is picked with hindsight on noisy plots, so regret can never reach
  zero.
- Intervals are 95 % paired bootstrap intervals over 2° blocks.

## Result 1 · Site information helps inside a network, not in a new country

![Response skill and regret by transfer test](img/npk-recommendation/benchmark.png)

| Test | One curve per crop | RAAR | Difference in within-trial R² |
|---|---|---|---|
| New site | 0.420 | 0.506 | **+0.086** [+0.062, +0.106] |
| New region | 0.383 | 0.383 | +0.000 [−0.046, +0.054] |
| New country | 0.357 | 0.332 | −0.024 [−0.067, +0.024] |

With public covariates only, a site-specific model beats one curve per crop where similar trials exist nearby. In a
country with no trials, no method beats the blanket curve, and on the choice of treatment the blanket curve is clearly
better (regret 0.55 t/ha, against 0.73 for RAAR and 0.63 with the out-of-support safeguard described below).

## Result 2 · Learn from differences, not from yield levels

Querying a yield model at different rates is the weakest method once the site is new: in a new country, gradient
boosting reaches a response skill of 0.286 against 0.357 for the blanket curve (−0.071 [−0.155, −0.024]). The same
encoder trained on yield level does no better (0.269). Trained on differences, it beats the level-trained version in all
three tests (new country +0.063 [+0.021, +0.095]), and RAAR beats gradient boosting for new sites (+0.040 [+0.005, +0.092]).

## Result 3 · For P and K, site information is the whole signal

For every pair of plots that differ in one nutrient only (none against some), we compare the observed gain with the
predicted one.

| Nutrient | Median gain from applying it | Correlation, one curve per crop | Correlation, RAAR (new site / new region / new country) |
|---|---|---|---|
| N | 49.5 % | 0.44 | 0.56 / 0.32 / 0.27 |
| P₂O₅ | 12.7 % | −0.01 | 0.33 / 0.28 / 0.20 |
| K₂O | 12.1 % | 0.15 | 0.30 / 0.24 / 0.14 |

N raises yield almost everywhere, so one curve per crop already ranks fields reasonably for N. P and K pay only on some
fields, and a single curve cannot tell which (for P, correlation −0.01). Any skill at ranking fields for P and K comes from
site information.

## Result 4 · How much of the response can be known before sowing?

Two experiments on the same site and crop can be compared on the treatments they share. Across different years they
agree with a correlation of 0.85 (3,782 pairs); in the same year, side by side, 0.65 (1,775 pairs). Matched on the same
trials, the ceiling for predicting one trial ranges from 0.53 to 0.91 depending on the trial network. Inside a network,
RAAR reaches **69 % to 95 % of that ceiling**, the blanket curve 45 % to 85 %. What is left to gain is a minority of the
reproducible part; the rest of the scatter is plot noise.

## Result 5 · Where a site-specific answer can be trusted

![Skill against distance to the network, and against the support score](img/npk-recommendation/trust.png)

Skill falls with distance to the nearest trial of the same crop. A **support score** measures how far a site lies from the
training trials in the encoder's space. In the new-country test, the sites closest to the training trials gain about
+0.3 in within-trial R² over the blanket curve; farther away the gain disappears or turns negative (middle panel). A
safeguard that falls back to the blanket curve when support is poor reduces the loss in new countries but does not remove
it; its thresholds are still too coarse.

## Result 6 · Plots on the field are what moves the answer

![Adding local evidence in the new-site test](img/npk-recommendation/local-evidence.png)

| Evidence added (new-site test) | One curve per crop | RAAR, covariates only | RAAR + evidence |
|---|---|---|---|
| An earlier trial on the same site (3,368 trials), within-trial R² | 0.529 | 0.610 | **0.669** |
| Two plots harvested on the field, R² on the other treatments | 0.314 | 0.384 | **0.465** |

With two plots on the field (an unfertilised strip beside the fertilised crop), regret falls from 0.54 to 0.38 t/ha. Most
of this comes from knowing the field's yield level.

A transformer that reads the field's own plots (in-context, "ICR") is the one architecture that adds skill, and only with
plots on the field:

![Regret against the number of plots harvested on the field](img/npk-recommendation/plots-on-field.png)

| Plots harvested on the field | New site: R² on hidden differences, encoder → ICR | New site: regret, blanket → ICR (t/ha) | New country: R², blanket / ICR |
|---|---|---|---|
| 1 | 0.495 → 0.505 (+0.010 [−0.004, +0.021]) | 0.578 → 0.458 | 0.339 / 0.302 |
| 2 | 0.391 → 0.412 (+0.021 [−0.018, +0.041]) | 0.433 → 0.356 | 0.232 / 0.241 |
| 3 | 0.496 → 0.535 (**+0.040** [+0.017, +0.053]) | 0.407 → 0.328 | 0.312 / 0.319 |

With three plots, the gain over the encoder is significant in both tests (new country +0.070 [+0.016, +0.101]), and in a
new country the plots bring the site-specific model level with the blanket curve (+0.008 [−0.018, +0.042]), with lower
regret (0.36 against 0.42 t/ha). One plot is not enough.

## Result 7 · Prices change the value of a recommendation

For new sites at typical prices, RAAR lowers regret from 0.522 to 0.499 t/ha (−0.023 [−0.055, +0.008], not significant).
When fertiliser costs twice as much relative to grain, it lowers regret from 0.627 to 0.544 t/ha
(−0.083 [−0.131, −0.043]). Farm-gate price ratios in sub-Saharan Africa are often in that range.

## Result 8 · Phosphorus in 7,000 Chinese maize trials

![Phosphorus response, critical soil-test P, optimum rates and P balance](img/npk-recommendation/phosphorus.png)

Published on-farm trials (Yan et al., 2021): 7,023 maize experiments, each with four P levels (0, 50, 100 and 150 % of
the local recommendation) at fixed N and K; 5,379 have all four levels and a laboratory Olsen-P value. Curves are fitted on
pooled trials of each soil-test class, with one intercept per trial.

- The P response follows soil-test P up to a **critical Olsen-P of 15.7 mg/kg** [14.0–18.9]. Above it, yield without P
  stays at 0.87 of the best P treatment.
- The economic optimum falls from **119 kg P₂O₅/ha** on the poorest soils (Olsen-P below 5 mg/kg) to **81** on the
  richest (above 40), when 1 kg of P₂O₅ costs as much as 5.5 kg of grain. When P is expensive (ratio 10) it falls from 87
  to 11 kg. Local recommendations (114 falling to 85) follow the optimum at the middle price.
- **150 % of the recommendation lowers yield in 57 % of trials** and raises the P surplus from +38 to **+85 kg P₂O₅/ha per
  season**. Half the recommendation draws slightly on soil P (−5 kg) and costs about 0.5 t/ha.
- **A laboratory soil test does not predict a field's P response better than free public covariates**: within-trial R²
  0.333 against 0.330; both beat no site information (0.271), and together they reach 0.333.

## Result 9 · The limit is information, not the model

Each row changes one thing in the encoder, in the new-site test.

| Change | Within-trial R², base → variant | Difference [95 %] |
|---|---|---|
| Mixture of 8 response experts | 0.505 → 0.489 | −0.016 [−0.023, −0.010] |
| Larger network | 0.505 → 0.511 | +0.006 [+0.002, +0.011] |
| The season's weather, known in advance (8,347 trials) | 0.461 → 0.469 | +0.008 [+0.003, +0.013] |
| Laboratory soil analyses, northern Nigeria (346 trials) | 0.465 → 0.358 | −0.107 [−0.153, −0.061] |
| AlphaEarth satellite embedding of the site (3,156 trials) | 0.597 → 0.592 | −0.004 [−0.028, +0.005] |

No architecture and no extra input moves response skill by more than 0.016. Even knowing the season's weather in advance
adds less than 0.01. Fifteen laboratory soil variables on 346 trials are too few to learn from and make predictions worse.

## What did not work

- **The analog step adds almost nothing to the encoder when only covariates are available** (new site −0.001, new region
  −0.002, new country +0.008). Its value is as the channel for local evidence and for showing which trials a
  recommendation rests on.
- **Unsupervised similarity is a strong baseline.** Analogs in raw covariate space are within the interval of RAAR for new
  sites (difference +0.022 [−0.002, +0.044]).
- **No method beats one curve per crop outside a trial network without plots on the field.** These trials do not support
  claims of site-specific recommendation that transfers worldwide from remote-sensing covariates alone.
- **Mixture of experts, a larger network, a satellite foundation embedding, laboratory soil and known weather** change
  little or hurt (Result 9).

## What this means for the recommender

- **Inside a trial network:** give a site-specific recommendation, with the analog trials it rests on.
- **Far from any trial:** give the crop's regional curve and say so; a site-specific number would look precise without
  being better.
- **When a farmer or extension agent can harvest two or three plots** (an unfertilised strip, the usual rate, a middle
  rate): use them; they are the most reliable way to improve the recommendation.
- **For P:** a soil test helps set the rate class, but it does not rank fields better than free maps. Above about
  16 mg/kg Olsen-P, rates above the local recommendation lose yield and build up a surplus.

## Limits

- Trials are better managed than farms and cluster on research stations; absolute rates are upper estimates for
  farmers' fields.
- Regret uses the best harvested plot, chosen with hindsight, so it overstates what any recommender could gain.
- Price ratios are generic: no local prices, cost of application or risk aversion.
- The response surface cannot represent yield loss from excess, which the Chinese P trials show.
- Settings (32 analogs, shrinkage weight, three seeds) were set once, not tuned. The safeguard and the two-plot rule were
  each changed once after a first full run. A paper needs them fixed on a separate validation split.
- The in-context model was trained with one seed; its intervals are over blocks, not seeds.

## References

- Baule, B. (1918). Zu Mitscherlichs Gesetz der physiologischen Beziehungen. *Landwirtschaftliche Jahrbücher* 51.
- Kitchen, N. R. et al. (2017). A public–industry partnership for enhancing corn nitrogen research and datasets. *Agronomy Journal* 109.
- Ransom, C. J. et al. (2021). Data from a public–industry partnership for enhancing corn nitrogen research. *Agronomy Journal*. doi:10.1002/agj2.20812
- Yan, X. et al. (2021). What are the key factors affecting maize yield response to and agronomic efficiency of phosphorus fertilizer in China? *Field Crops Research*.
