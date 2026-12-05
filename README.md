# Crop yield & NPK

**Field-level yield forecasts and N, P, K recommendations, tested on fields, seasons and countries the models have
never seen.** Our focus is sub-Saharan Africa, Morocco and China.

**Website: <https://conite002.github.io/crop-yield-npk/>**

This repository holds the public research notes of the project: what data the models learn from, how they are
evaluated, what works and what does not. It publishes aggregate results only.

## Pages

| Page | What it answers |
|---|---|
| [The data behind the models](https://conite002.github.io/crop-yield-npk/data-lake.html) | Where 1.5 million yield observations and 25,058 fertiliser trials come from, how each yield was measured, where the evidence is thin |
| [Yield models](https://conite002.github.io/crop-yield-npk/yield-models.html) | Which models work where, on five held-out scenarios, with prediction ranges |
| [Training the deep models](https://conite002.github.io/crop-yield-npk/training.html) | How the neural models are trained on a GPU with the same rows, folds and context as the tree models |
| [NPK recommendation](https://conite002.github.io/crop-yield-npk/npk-recommendation.html) | Learning the fertiliser response from trials, and how far a site-specific recommendation can travel |

## Principles

- **Held-out evaluation.** Scores come from fields, seasons, regions and countries kept out of training. Random splits
  are shown only to say how much they flatter a model.
- **Negative results are reported.** Results below target, and methods that did not beat a simple baseline, are
  published with the rest.
- **Traceable numbers.** Each page names the notebook and the data date it was computed from.
- **Aggregates only.** Individual records and field locations stay with the organisations that collected them, under
  their own licence terms.

## Repository layout

```
index.html              home page
data-lake.md            the data page
yield-models.html       the yield-model report (generated, see below)
training.md             the GPU training procedure
npk-recommendation.md   the NPK recommendation report
_layouts/, _includes/   page layout and navigation (Jekyll, served by GitHub Pages)
assets/site.css         the shared stylesheet
img/                    figures, one folder per page
data/yield-models/      provenance of the yield-model report and the per-dataset scores it plots
scripts/                the generator of the yield-model report and its text
```

`scripts/build_yield_models_page.py` rebuilds `yield-models.html` from a run of the project's yield-model notebook,
which is not part of this repository. The other pages are written by hand from recorded notebook runs; their figures
are exported by the project's own scripts.

## Licence of the data

The underlying records keep their original licence terms, and several of them do not allow redistribution. This
repository contains no individual records and no field locations.
