"""Build the static Phase 3 report from the saved outputs of Notebook 18.

Usage: python scripts/build_yield_models_page.py /path/to/18_models.ipynb
Dependencies: nbformat, beautifulsoup4, markdown, matplotlib, numpy.
"""
import argparse
import base64
import hashlib
import json
import re
import struct
from html import escape
from pathlib import Path

import markdown
import matplotlib
import nbformat
import numpy as np
from bs4 import BeautifulSoup

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = ROOT / "img/yield-models"
BLUE, GREEN, ORANGE, PURPLE, GRAY = "#215e81", "#316d5e", "#ad4b2b", "#635295", "#566777"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": "#172726",
    "axes.labelcolor": "#293b39", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#8a9c95", "xtick.color": "#344640", "ytick.color": "#344640",
    "axes.axisbelow": True, "savefig.facecolor": "white", "legend.frameon": False,
})

TABLES = {
    "benchmark": (9, 0, "Global benchmark by scenario"),
    "tabpfn_global": (11, 0, "TabPFN on matched global rows"),
    "crops": (17, 0, "Performance and sample counts by crop"),
    "tabpfn_datasets": (21, 0, "TabPFN versus LightGBM on small datasets"),
    "dataset_experts": (23, 0, "Dataset experts versus global trees"),
    "convlstm": (25, 0, "YieldSAT comparisons by horizon and split"),
    "territorial": (27, 0, "Territorial benchmark and anomaly scores"),
    "ensemble": (29, 0, "Ensemble scores and fold wins"),
    "weights": (29, 1, "Average weights in the local ensemble"),
    "routing": (31, 0, "Fixed weights, learned routers and hindsight comparisons"),
    "hcran": (33, 0, "HCRAN versus its anchor and the best single tree model"),
    "hcran_experts": (33, 1, "Scores and average gate weights for the four experts"),
    "hcran_ablation": (35, 0, "HCRAN component ablations"),
    "hcran_coverage": (37, 0, "HCRAN and ensemble coverage by distance"),
    "coverage": (40, 0, "Ensemble interval coverage by distance"),
    "width": (40, 1, "Median interval width by distance, in tonnes per hectare"),
    "target": (42, 0, "Target score, measured subsets and RMSE"),
    "bundle": (44, 0, "Phase 3 bundle contents and tree weights by lead"),
    "served_ranges": (44, 1, "Tree prediction range multipliers by distance"),
    "serving_check": (46, 0, "Mid-season CPU check on training rows"),
    "serving_gate": (46, 1, "Serving check gate weights by measurement method"),
    "serving_leads": (46, 3, "CPU and training-row checks at every lead"),
    "leads": (49, 0, "Forward accuracy by lead"),
    "seasonal_skill": (49, 1, "Forward anomaly scores and interval widths"),
    "coverage_leads": (49, 2, "Forward HCRAN coverage by lead and distance"),
    "gate_leads": (49, 3, "Forward HCRAN weights by lead"),
    "new_seasons_leads": (49, 4, "Tree scores by lead on held-out seasons"),
    "anomaly_variant": (52, 0, "Anomaly-targeted HCRAN versus the base variant"),
}

FIGURES = {
    "overview": ("Transfer to an unseen country remains the hardest field test", "Mid-season ensemble log-yield R² across the five field scenarios. The dashed line marks the project target of 0.75. Source: Notebook 18, §3."),
    "protocol": ("The benchmark holds out different groups for different questions", "The notebook checks group separation in every split. Forward tests each year from 2019 to 2024 with earlier years only. Source: Notebook 18, §1."),
    "site_year": ("Within-site variation differs substantially across crops", "Observed crop–site–year mean reference and new-season ensemble. The two estimates use the notebook's respective evaluation populations. Original notebook figure, §2."),
    "benchmark": ("Tree models are competitive in every scenario", "All global variants with available saved results. Points further right have higher log-yield R². Original notebook figure, §3."),
    "distance": ("Performance also depends on distance to a training label", "Distances are measured to the nearest training label of the same crop. Original notebook figure, §3."),
    "inputs": ("Seasonal inputs add modest gains in the recorded ablation", "LightGBM on the first two folds of each scenario. The bars compare two initial reference sets and successive additions. Original notebook figure, §4."),
    "crops": ("The pooled score hides substantial differences by crop", "Mid-season ensemble log-yield R² within each crop. Source: Notebook 18, §5."),
    "datasets": ("A dataset can look much easier under a random split", "Each LightGBM expert uses its dataset's own splits. The plot labels observations that fall below its displayed axis. Redrawn from the saved results, §6."),
    "convlstm": ("The image model trails LightGBM on the matched YieldSAT tests", "Scores are log-yield R². There is no matched LightGBM country-holdout result. Source: Notebook 18, §7."),
    "territorial": ("Territorial models improve on the trend in three scenarios", "RMSE for the trend and the selected model, in tonnes per hectare. Lower is better. Source: Notebook 18, §8."),
    "ensemble": ("The ensemble adds only 0.002 R² in Forward", "Differences use the table's reported gains, computed before rounding the individual scores. Source: Notebook 18, §9."),
    "hcran": ("The full model tracks its five-model tree anchor", "Log-yield R² for HCRAN, the anchor alone and the strongest single tree variant. Source: Notebook 18, §10."),
    "coverage": ("Forward coverage drops below the nominal 80% away from data", "Mid-season observed coverage by distance band. The ensemble uses conformal intervals. Source: Notebook 18, §§10–11."),
    "target": ("The global field benchmark remains below 0.75", "Ensemble log-yield R² for all field rows and the measured-label subset. Source: Notebook 18, §12."),
    "serving": ("Trees process the 2,000-row CPU check more quickly", "Recorded mid-season wall time for the two bundle inference paths. The check includes training rows. Source: Notebook 18, §13."),
    "leads": ("Overall accuracy changes little from sowing to harvest", "The original figure uses a narrow vertical scale. Solid lines describe Forward, and the dashed line shows the trees in held-out seasons. Original notebook figure, §14."),
    "anomaly": ("Field anomaly R² remains below zero at every lead", "Forward scores from the notebook's unit-level anomaly metric. Eligibility currently requires multiple rows per unit. Source: Notebook 18, §§14–15."),
}

ORIGINALS = {"site_year": 7, "benchmark": 9, "distance": 12, "inputs": 15, "leads": 50}
# Programmes whose results are not published, by SHA-256 of their dataset id so the names are not written here either.
# Their rows are removed from every table and the per-dataset chart is redrawn without them.
EXCLUDED_SHA256 = {"e51a0488485d4ef2de5928ca6ea3f9d20aeb7081156eee93105230da4ac64e08"}


def excluded(name):
    return hashlib.sha256(name.strip().encode()).hexdigest() in EXCLUDED_SHA256
SCENARIOS = ["New fields", "New seasons", "Forward", "New regions", "New countries"]


def notebook_table(notebook, cell, index):
    tables = []
    for output in notebook.cells[cell].outputs:
        html = output.get("data", {}).get("text/html", "")
        tables.extend(BeautifulSoup(html, "html.parser").find_all("table"))
    return tables[index]


def drop_excluded(table):
    """Remove the body rows of excluded programmes, including the rows covered by a rowspan header."""
    body = table.find("tbody")
    skip = 0
    for row in list(body.find_all("tr", recursive=False)):
        if skip:
            skip -= 1; row.decompose(); continue
        head = row.find("th")
        if head is not None and excluded(head.get_text(strip=True)):
            skip = int(head.get("rowspan", 1)) - 1
            row.decompose()
    return table


def datasets_chart():
    """Per-dataset LightGBM scores on each programme's own splits (data/yield-models/datasets.csv)."""
    import csv
    with open(ROOT / "data/yield-models/datasets.csv") as f:
        d = [r for r in csv.DictReader(f) if not excluded(r["dataset"])]
    d.sort(key=lambda r: float(r["fields"]))
    clip = -0.3
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    y = np.arange(len(d))
    for col, label, color, marker in [("random_rows", "Random rows (too optimistic)", GRAY, "|"),
                                      ("fields", "Unseen fields", BLUE, "o"), ("seasons", "Unseen seasons", ORANGE, "s")]:
        v = np.array([float(r[col]) if r[col] else np.nan for r in d])
        ax.scatter(np.clip(v, clip, None), y, s=48, color=color, marker=marker, label=label, zorder=3,
                   linewidth=2 if marker == "|" else 0.8)
        if col == "seasons":
            for yi, vi in zip(y, v):
                if vi < clip:
                    ax.text(clip + 0.02, yi, f"{vi:.2f}, off the chart", color=GRAY, fontsize=8.5, va="center")
    ax.set_yticks(y, [r["dataset"] for r in d])
    ax.axvline(0.75, color=GRAY, lw=1, ls="--")
    ax.set_xlim(clip - 0.03, 1); ax.set_xlabel("R² on log yield (LightGBM)")
    ax.grid(axis="x", alpha=.3)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=3)
    save(fig, "datasets")


def rows(table):
    return [[cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]
            for row in table.select("tbody tr")]


def numbers(data, column):
    return [float(row[column].replace("−", "-").rstrip("%")) if row[column] not in ("", "–") else np.nan
            for row in data]


def save(fig, name):
    fig.tight_layout(pad=1.1)
    fig.savefig(IMAGE_DIR / f"{name}.png", dpi=160)
    plt.close(fig)


def point_chart(name, labels, series, xlabel, limits=None, ref=None, annotate=False):
    fig, ax = plt.subplots(figsize=(8.1, max(2.8, len(labels) * 0.39 + 1.2)))
    positions = np.arange(len(labels))
    ax.grid(axis="x", color="#e1e8e4")
    ax.set_yticks(positions, labels)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    if limits:
        ax.set_xlim(*limits)
    if ref is not None:
        ax.axvline(ref, color=GRAY, lw=1.2, ls="--")
    offsets = np.linspace(-0.22, 0.22, len(series)) if len(series) > 1 else [0]
    for (label, values, color, marker), offset in zip(series, offsets):
        ax.scatter(values, positions + offset, label=label, color=color, marker=marker, s=44, zorder=3)
        if annotate:
            for y, value in zip(positions, values):
                if np.isfinite(value):
                    ax.annotate(f"{value:.3f}", (value, y + offset), xytext=(7, 0),
                                textcoords="offset points", va="center", fontsize=9)
    if len(series) > 1:
        ax.legend(ncols=min(3, len(series)), loc="lower center", bbox_to_anchor=(.5, 1.01))
    save(fig, name)


def make_figures(notebook, tables):
    for name, index in ORIGINALS.items():
        source = next(o.data["image/png"] for o in notebook.cells[index].outputs
                      if "image/png" in o.get("data", {}))
        (IMAGE_DIR / f"{name}.png").write_bytes(base64.b64decode(source))
    datasets_chart()

    s = rows(tables["benchmark"])
    point_chart("overview", SCENARIOS, [("Ensemble", numbers(s, 1), GREEN, "o")],
                "R² on log yield", (.60, .78), .75, True)

    checks = [line for output in notebook.cells[5].outputs for line in output.text.splitlines() if "splits checked" in line]
    count = [int(re.search(r"(\d+) splits checked", line)[1]) for line in checks]
    fig, ax = plt.subplots(figsize=(8.1, 3.25))
    ax.axis("off")
    cells = [[name, group, n] for name, group, n in zip(
        SCENARIOS, ["0.1° cells", "Harvest years", "Future year only", "1° blocks", "Countries"], count)]
    t = ax.table(cellText=cells, colLabels=["Scenario", "Held-out group", "Splits checked"],
                 loc="center", cellLoc="left", colLoc="left", colWidths=[.25, .43, .29])
    t.auto_set_font_size(False)
    t.set_fontsize(12)
    t.scale(1, 1.75)
    for (i, _), cell in t.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_facecolor("#e3eee7" if i == 0 else ["#f4f7f5", "white"][i % 2])
        if i == 0:
            cell.set_text_props(weight="bold")
    save(fig, "protocol")

    d = rows(tables["crops"])
    values = np.asarray([numbers(d, c) for c in range(3, 8)]).T
    fig, ax = plt.subplots(figsize=(8.1, 5.35))
    palette = matplotlib.colors.LinearSegmentedColormap.from_list(
        "crop_scores", ["#ecd6cb", "#faf8f2", "#9fc9b8", "#397b68"])
    heatmap = ax.imshow(values, cmap=palette, vmin=-.15, vmax=.80, aspect="auto")
    ax.set_xticks(range(5), ["Fields", "Seasons", "Forward", "Regions", "Countries"])
    ax.set_yticks(range(len(d)), [r[0].capitalize() for r in d])
    for y, x in np.ndindex(values.shape):
        ax.text(x, y, f"{values[y, x]:.2f}", ha="center", va="center", fontsize=10,
                color="white" if values[y, x] >= .68 else "#182f28")
    fig.colorbar(heatmap, ax=ax, label="R² on log yield", pad=.025)
    save(fig, "crops")

    d = rows(tables["convlstm"])
    labels = [f"{lead} · {test.lower()}" for lead in ("65% of season", "Full season")
              for test in ("Fields", "Seasons", "Country")]
    point_chart("convlstm", labels,
                [("ConvLSTM", numbers(d, -2), PURPLE, "D"), ("LightGBM", numbers(d, -1), BLUE, "o")],
                "R² on log yield", (0, 1))

    d = rows(tables["territorial"])
    point_chart("territorial", SCENARIOS[1:],
                [("Historical trend", numbers(d, 1), GRAY, "s"), ("Selected model", numbers(d, 2), GREEN, "o")],
                "RMSE (t/ha)", (1.65, 2.50))

    d = rows(tables["ensemble"])
    gains = numbers(d, 4)
    fig, ax = plt.subplots(figsize=(8.1, 3.4))
    ax.barh(SCENARIOS, gains, color=[BLUE if label == "Forward" else GREEN for label in SCENARIOS], height=.54)
    ax.invert_yaxis()
    ax.grid(axis="x", color="#e1e8e4")
    ax.set(xlabel="Gain in log-yield R² over best tree variant", xlim=(0, .0125))
    for i, value in enumerate(gains):
        ax.text(value + .0002, i, f"+{value:.3f}", va="center")
    save(fig, "ensemble")

    d = rows(tables["hcran"])
    point_chart("hcran", SCENARIOS,
                [("Single trees", numbers(d, 3), BLUE, "o"), ("Tree anchor", numbers(d, 2), GREEN, "s"),
                 ("HCRAN", numbers(d, 1), PURPLE, "D")], "R² on log yield", (.60, .75))

    d = rows(tables["hcran_coverage"])[2]
    bands = ["<10 km", "10–50 km", "50–200 km", "200–1,000 km", ">1,000 km"]
    point_chart("coverage", bands,
                [("HCRAN", [float(v.rstrip("%")) for v in d[2:7]], PURPLE, "D"),
                 ("Conformal ensemble", [float(v.rstrip("%")) for v in d[8:13]], BLUE, "o")],
                "Observed coverage (%)", (35, 100), 80)

    d = rows(tables["target"])
    point_chart("target", SCENARIOS,
                [("All field rows", numbers(d, 1), GREEN, "o"), ("Measured labels", numbers(d, 2), BLUE, "s")],
                "R² on log yield", (.48, .79), .75)

    runtime = next(r for r in rows(tables["serving_check"]) if "Time" in r[0])
    fig, ax = plt.subplots(figsize=(8.1, 2.35))
    ax.barh(["Trees", "HCRAN"], numbers([runtime], 1) + numbers([runtime], 2), color=[BLUE, PURPLE], height=.47)
    ax.invert_yaxis()
    ax.set(xlim=(0, 12.5), xlabel="CPU time for 2,000 rows (seconds)")
    ax.grid(axis="x", color="#e1e8e4")
    for i, value in enumerate(runtime[1:]):
        ax.text(float(value) + .14, i, value, va="center")
    save(fig, "serving")

    d = rows(tables["seasonal_skill"])
    point_chart("anomaly", [r[0] for r in d],
                [("Served trees", numbers(d, 1), BLUE, "o"), ("HCRAN", numbers(d, 2), PURPLE, "D")],
                "Forward anomaly R²", (-1, 0.03), 0)


def format_table(table, title):
    # Pandas' output CSS is scoped to transient IDs. Keep headers and values for the public report.
    for element in [table, *table.find_all(True)]:
        element.attrs = {key: value for key, value in element.attrs.items() if key in ("rowspan", "colspan", "scope")}
    for th in table.select("thead th"):
        th["scope"] = "colgroup" if th.get("colspan") else "col"
    for th in table.select("tbody th"):
        th["scope"] = "rowgroup" if th.get("rowspan") else "row"
    return (f'<details class="evidence"><summary>{escape(title)}</summary>'
            f'<div class="table-scroll" role="region" aria-label="{escape(title)}" tabindex="0">{table}</div></details>')


def render(tables):
    source = (ROOT / "scripts/yield_models_article.md").read_text()
    sections = re.split(r"^## (.+?) \{#([a-z-]+)\}\n", source, flags=re.M)
    navigation, articles = [], []
    for section_title, section_id, body in zip(sections[1::3], sections[2::3], sections[3::3]):
        navigation.append(f'<a href="#{section_id}">{escape(section_title.split(" · ")[0])}</a>')
        blocks = re.sub(r"^(\{\{(?:figure|table) \w+\}\})$", r"\n\n\1\n\n", body, flags=re.M)
        html = markdown.markdown(blocks, extensions=["tables"])
        for kind, name in re.findall(r"\{\{(figure|table) (\w+)\}\}", body):
            if kind == "figure":
                title, caption = FIGURES[name]
                path = IMAGE_DIR / f"{name}.png"
                width, height = struct.unpack(">II", path.read_bytes()[16:24])
                part = (f'<figure class="study-figure"><h3>{escape(title)}</h3>'
                        f'<img src="img/yield-models/{name}.png" alt="{escape(title)}" width="{width}" height="{height}" loading="lazy">'
                        f'<figcaption>{escape(caption)}</figcaption></figure>')
            else:
                part = format_table(tables[name], TABLES[name][2])
            html = html.replace(f"<p>{{{{{kind} {name}}}}}</p>", part)
        articles.append(f'<section id="{section_id}"><h2>{escape(section_title)}</h2>{html}</section>')
    template = (ROOT / "scripts/yield_models_template.html").read_text()
    page = template.replace("<!-- NAVIGATION -->", "\n".join(navigation)).replace("<!-- ARTICLE -->", "\n".join(articles))
    if "{{" in page:
        raise ValueError("Unexpanded article reference")
    (ROOT / "yield-models.html").write_text(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path)
    path = parser.parse_args().notebook
    notebook = nbformat.read(path, 4)
    tables = {name: drop_excluded(notebook_table(notebook, cell, index)) for name, (cell, index, _) in TABLES.items()}
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    make_figures(notebook, tables)
    render(tables)
    provenance = ROOT / "data/yield-models/provenance.json"
    provenance.parent.mkdir(parents=True, exist_ok=True)
    provenance.write_text(json.dumps({
        "source": "NPKPlateform/notebooks/yield/18_models.ipynb",
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "method": "Saved notebook figures and aggregate tables. Selected charts redrawn from the saved outputs. "
                  "The per-dataset chart is drawn from data/yield-models/datasets.csv, recomputed from the saved results.",
        "excluded_programmes": len(EXCLUDED_SHA256),
        "original_figures_notebook_cell_index": ORIGINALS,
        "table_notebook_cell_and_output_index": {k: v[:2] for k, v in TABLES.items()},
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
