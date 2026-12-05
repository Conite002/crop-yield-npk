## Summary {#summary}

The benchmark gives a clear starting point for a field forecast. LightGBM is competitive across the five evaluation settings, and the full ensemble adds little in a chronological forecast. The harder problems are transferring to a new country and predicting whether a particular season will perform above or below a place's usual yield.

{{figure overview}}

At mid-season, the ensemble ranges from **0.632 in new countries to 0.736 in new fields** on log-yield R². In Forward, trees with context, HCRAN and the ensemble are within 0.001 R² of one another at the displayed precision. HCRAN's strongest result is the observed coverage of its prediction intervals. The training and calibration choices behind those results are documented below.

## How to read the scores {#evaluation}

The main score is R² on log yield, which gives proportional errors more weight. A score of zero matches a constant predictor at the test mean on that scale. RMSE in tonnes per hectare gives the absolute size of the errors. The notebook reports field and territorial results separately.

{{figure protocol}}

The code checks group separation for all five scenarios. It rebuilds context from the training fold, masks own-field history where required and keeps future years out of Forward training. In the older context-network runs, group-size ties could change folds between Linux and macOS. Pooled results still describe the recorded scenarios, while fold-level comparisons across those runs require a shared split. Spatial blocks also permit neighbouring fields on opposite sides of a boundary.

## What limits accuracy · the site-year reference {#site-year}

The notebook calculates a descriptive reference using the observed mean log yield within each repeated crop–site–year group. The reference scores **0.84 overall** on its repeated-group subset. Seven of the twelve main crops fall below 0.75 on that reference, with the largest plotted gap to the new-season ensemble for rapeseed.

{{figure site_year}}

Replicate plots, treatments, households and measurement error can all contribute to the within-group spread. A model with informative within-group covariates could exceed the group-mean reference. The figure compares the reference on repeated groups with the new-season ensemble on its evaluation population, so the gap is descriptive.

## Global models · benchmark {#benchmark}

The models answer the same prediction question using different ways to represent information. LightGBM learns from crop, soil, terrain, weather, vegetation, satellite embeddings and history. Context trees add historical yields from nearby or comparable observations. Kriging interpolates tree residuals. The context network uses attention over retrieved observations, with separate runs removing neighbours or using DANN to discourage region-specific representations.

{{figure benchmark}}
{{table benchmark}}

The context network was trained on up to 300,000 rows per fold. The global TabPFN comparison used the approximately 30,000 rows on which it made predictions in each of two scenarios, with up to 8,000 similar training observations per held-out group. On those matched rows it scored **0.713 vs 0.727** for the best tree on new fields and **0.664 vs 0.696** on new seasons. Adding TabPFN changed the ensemble by about **+0.001** in each case.

{{table tabpfn_global}}
{{figure distance}}

The distance panels use the nearest training label of the same crop. Their rankings change by scenario and distance band. The context network scores higher with neighbours in the two recorded ablations, but its scores remain below the best tree variant.

## What each family of inputs adds {#inputs}

The input experiment keeps LightGBM fixed and changes what it receives. The first two bars are separate reference models: history and location, or crop, soil and climate. Following bars add seasonal weather, NDVI, satellite embeddings and Sentinel-2, before comparing a fuller model with history and retrieved context.

{{figure inputs}}

On the first two new-season folds, crop, soil and climate score about **0.63**. The recorded gain from adding seasonal and satellite inputs to that reference is about **+0.02**. This measures the contribution of these features to the tested pipeline. Timing, completeness and the way satellite and weather information are represented can all affect that result.

## Results by crop {#crops}

A pooled model gains some of its score by distinguishing typical yields across crops. The notebook's descriptive crop-mean reference reaches 0.46 on the pooled field labels. Scoring each crop separately gives a closer view of the prediction problem a grower faces.

{{figure crops}}
{{table crops}}

New-season R² ranges from **0.597 for soybean** and **0.581 for maize** to **0.121 for cassava** among these examples. In new countries, soybean retains 0.546, while wheat reaches 0.226 and groundnut 0.014. Field-row totals in the table describe the eligible label pool. Model performance may depend on the mix of geography, measurement methods and seasons for each crop.

## Single datasets and dataset experts {#experts}

The notebook asks two distinct questions. First, how well can a model generalise within one programme using that programme's own splits? Second, can a programme-specific expert improve on global trees when both predict the programme's held-out rows in the global folds?

{{figure datasets}}

On each programme's own unseen-field split, YieldSAT reaches **0.880** and MasAgro about **0.85**. The Senegal trials show the importance of the split. Their score goes from about **0.90** on random rows to **0.53** on unseen fields. PULA falls to **−0.47** on unseen seasons.

The separate TabPFN comparison on small datasets uses matched rows and splits and caps training at 10,000 observations per fold. It wins three of 14 reported comparisons, all on PULA, and loses on DRIVES, Broadbalk seasons and Senegal fields. Inside the global folds, experts can help or hurt. The CSISA expert scores 0.640 against 0.383 for global trees on new fields, while the Senegal expert scores 0.340 against 0.572. The recorded programme experts add about 0.005 to the ensemble and apply only to observations from their programmes.

{{table tabpfn_datasets}}
{{table dataset_experts}}

## YieldSAT field images · ConvLSTM {#yieldsat}

The ConvLSTM reads 32 × 32 Sentinel-2 field images over 24 time steps, with weather, soil and crop information. The notebook reports five seeds and 2,123 matched observations per comparison. It tests two horizons, roughly 65% of the season and full season.

{{figure convlstm}}
{{table convlstm}}

LightGBM leads in the four matched comparisons. With full-season inputs it reaches **0.897 vs 0.869** on unseen fields and **0.795 vs 0.742** on unseen seasons. The ConvLSTM's country holdout scores are **0.165 and 0.205** at the two horizons. The notebook has no LightGBM country holdout result for this experiment. The 3D CNN and final cube models remained outside this run.

## Regional and national statistics {#territories}

The territorial models predict official district, regional and national yields. The key comparison is with a historical trend, since pooled R² can reward persistent differences between places.

{{figure territorial}}
{{table territorial}}

Forward RMSE falls from **2.38 to 2.00 t/ha**, a reduction of about **16%**. In new countries the selected model records **2.15 t/ha** against **2.13 t/ha** for the trend. The table reports the best recorded variant per scenario and keeps the territorial anomaly scores alongside the absolute errors.

## Combining models and testing learned routing {#ensemble}

The local ensemble estimates weights using performance on comparable held-out predictions. Forward restricts these references to earlier years. The notebook also tests fixed stacking, a learned gate, a sparse mixture and a boosted stacker on the saved predictions.

{{figure ensemble}}
{{table ensemble}}
{{table weights}}

The local ensemble beats the strongest single tree variant by **0.006–0.010** in the four non-Forward scenarios and around **0.002** in Forward using the underlying values. Removing deep components changes the score by up to about **0.005**. The learned routers tie fixed weights in some comparisons and score lower on new seasons and countries. The hindsight routers use the observed test errors to illustrate possible gains from group-specific routing.

{{table routing}}

## HCRAN · development, ablations and uncertainty {#hcran}

HCRAN combines four predictors. Its tree anchor averages five inner-fold LightGBM fits. A hierarchical expert combines a regional baseline, crop–climate sub-experts and a seasonal component. A retrieval expert interpolates honest residuals from comparable observations. A neural-process expert uses a set of 56 retrieved observations. A gate trained on held-out groups mixes the four predictions and initially favours the tree anchor. The main experiments used all rows and two seeds per fold on A5000 GPUs.

{{figure hcran}}
{{table hcran}}
{{table hcran_experts}}

The predefined performance criterion was a gain of **at least 0.01 R² in three of four scenarios**, along with better within-crop and year-to-year results and calibrated intervals. The largest recorded gain over single trees is **0.009** in new countries. Removing the tree anchor reduces R² by **0.031 on new fields** and **0.044 on new seasons** relative to the anchor in the ablation runs. The other changes are smaller in those first two folds and one seed.

{{table hcran_ablation}}
{{table hcran_coverage}}

HCRAN's intervals use its predicted standard deviation, with an 80% range of roughly ±1.28 standard deviations on the log scale. Its largest contrast with the conformal ensemble appears in Forward, where coverage is **82% vs 76% overall**, and **69% vs 42% at 50–200 km**.

## Prediction ranges {#uncertainty}

The notebook calibrates ensemble intervals by distance band and measurement method using other folds. Forward uses residuals from earlier forecast years, so the first Forward year lacks those intervals.

{{figure coverage}}
{{table coverage}}
{{table width}}

The typical median width across scenarios is **2.9–4.3 t/ha**. Forward coverage drops to **42% at 50–200 km**, where the median interval is just **1.0 t/ha**. Coverage and width answer different questions, so both matter when deciding how much confidence to place in a forecast.

## Where the 0.75 target is met {#target}

None of the pooled field results, measured-label subsets, or crop medians in the global forecast table reaches the project's 0.75 log-R² target. The near-data column summarises the two bands below 50 km through a row-weighted mean of band scores, which differs from pooling predictions before computing R².

{{figure target}}
{{table target}}

YieldSAT and MasAgro pass the target on their own unseen-field splits. Territorial scores also exceed 0.75, alongside the separate finding that the model does not beat the trend on new countries. Those comparisons use different populations and baselines.

## What the platform serves · Phase 3 bundle {#serving}

The recorded bundle, `phase3_v20261123`, contains two model families and five forecast leads. Trees blend base and context LightGBM models using fixed weights. HCRAN returns a prediction range, expert predictions and weights, a regional baseline and a seasonal component. Both have CPU inference paths.

{{figure serving}}
{{table bundle}}
{{table served_ranges}}

The notebook records that the HCRAN configuration used 700,316 rows per lead, with 57,906 held back from recent seasons to calibrate the gate. The four pre-harvest configurations use 271 field inputs, and the after-harvest configuration uses 335. The 2,000-row serving check runs on rows seen in training, with their own sites excluded from the retrieval context. At mid-season, the batch took **3.852 seconds for trees** and **10.615 seconds for HCRAN**, with about **0.60 seconds** for one HCRAN request on the recorded CPU. This is a bundle check. A live deployment identifies its served version through `model_version` and `GET /yield/model`.

{{table serving_check}}
{{table serving_gate}}
{{table serving_leads}}

## Every lead, from sowing to after harvest {#leads}

Each lead has its own feature table and cutoff. The saved chronological comparison evaluates 157,534 eligible field observations. The tree blend weights were fitted using these same Forward predictions, which can slightly favour the blend in the comparison.

{{figure leads}}
{{table leads}}
{{table seasonal_skill}}
{{table coverage_leads}}
{{table gate_leads}}
{{table new_seasons_leads}}

Forward R² for the served trees moves from **0.694 at sowing to 0.707 before harvest**. The bagged anchor leads the served blend at four of five leads. HCRAN's observed overall interval coverage is **82–83%** at all leads, with median widths near **3.8 t/ha**.

The anomaly-targeted HCRAN variant first trained the hierarchy to predict departures from each site-year's normal. The rule required **at least +0.01 in Forward anomaly R²** and a **maximum 0.002 loss in log-R²** in every checked scenario. The variant improved new-season anomaly R² by 0.030, worsened Forward anomaly R² by 0.013, and lost 0.004 log-R² in both. The bundle used the base variant.

{{table anomaly_variant}}

## Limits and next steps {#limits}

{{figure anomaly}}

The notebook's field anomaly score remains negative at every lead. The current implementation groups by unit and requires multiple rows, so repeated treatments in one year can contribute. A stricter seasonal test would require verified unit and crop identities across distinct harvest years and compare with a history baseline available at the forecast date.

The notebook also records where uncertainty under-covers, how tied group sizes changed historical folds, and how ties between equally distant neighbours can differ across operating systems. It identifies the bagged tree anchor as a candidate for serving and calls for stronger seasonal features and label analysis. Its limits section and bundle section describe different stages of API integration. Production status requires a live version check.

[Saved benchmark and provenance](data/yield-models/provenance.json)
