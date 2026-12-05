---
layout: report
title: Training the deep models
eyebrow: Methods / GPU training
dek: How the neural yield models are trained on a GPU so that each of their predictions can be compared, row for row, with the tree models.
source_line: "Based on Notebook 19 · Training procedure only · The scores are on the Yield models page"
---

## What this page covers

The tree models (LightGBM and its variants) train on a CPU. Four model families need a GPU. They are trained in a
separate notebook that runs on a cloud GPU, using **the same code, the same rows, the same folds and the same
fold-safe context** as the tree models. Every held-out prediction they write can therefore be put next to the tree
prediction for the same row, compared and combined.

This page describes the procedure. The results are on the [Yield models](yield-models.html) page.

## The four model families

| Model | What it reads | Evaluation |
|---|---|---|
| **Context network** (retrieval-augmented transformer) | The field's own covariates, plus up to 48 similar observations retrieved from the training rows of the same fold | The four field scenarios: new fields, new seasons, new regions, new countries |
| **Context network without neighbours** | The same network with the retrieved observations removed | New fields and new seasons, to measure what retrieval adds |
| **Domain-adversarial context network** | The same network, trained to discourage features that identify the region | New regions and new countries |
| **Field-image models** (3D ConvLSTM and 3D CNN) | 24 Sentinel-2 images of the field on a 32 × 32 grid, with weather and soil | Whole fields held out, one season held out, one country held out; at 65 % of the season and at the end |
| **TabPFN** (a pretrained tabular model used as a local expert) | For each crop and 3° area of held-out rows, the nearest training rows of the same crop | A sample of 30,000 held-out rows per scenario, and the small datasets on their own splits |

The field-image models use 2,173 commercial fields of one programme, in Argentina, Brazil, Uruguay and Germany.

## Rules that keep the comparison fair

- **Same folds.** A held-out group (a field, a season, a region or a country) is never seen during training, and never
  used as retrieved context for its own predictions.
- **History masked as the scenario requires.** A field's own past yields are hidden whenever the scenario asks for a
  field the model has never seen.
- **Early stopping on whole groups.** The stopping point is chosen on groups held out *inside* the training set, never on
  the test fold.
- **Several seeds.** Each network is trained with several random seeds and their predictions are combined.
- **Uncertainty is predicted, not added later.** The context network returns a mean and a standard deviation for each
  prediction, plus the value of its gate.

## Two compute profiles

The notebook runs on a free cloud GPU or on a larger one. Only the training budget changes; the rows held out, the
folds and the code stay the same.

| Setting | Small GPU (16 GB) | Large GPU |
|---|---|---|
| Seeds per network | 2 | 3 |
| Epochs | 15 | 20 |
| Training rows per fold | up to 300,000 | all |
| Batch size | 1,024 | 2,048 |
| Seeds for the field-image models | 3 | 5 |
| Domain-adversarial variant | off | on |

Each section saves its results as soon as it finishes. A session that stops loses only the section that was running,
and a restart skips what is already done.

## From experiments to the served models

After the held-out experiments, the same networks are trained once more on **all** the data (the context network with
one extra seed) to produce the models the platform can serve. Which of them are actually served, and with what weights, is decided from the
held-out results on the [Yield models](yield-models.html) page.

## Licences of the tools

TabPFN's version 2 weights are released under Apache 2.0 with an attribution requirement. Its version 2.5 weights are
for non-commercial use only, so a served model must use version 2.
