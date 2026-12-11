"""Make the extended final slides. Add --pptx to also export PowerPoint."""
import argparse
from io import BytesIO
from pathlib import Path

import matplotlib.image as mpimg
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
NAVY, TEAL = "#173448", "#087C7B"
METHODS = (("Random", NAVY), ("Bayesian", TEAL))
TITLE_STYLE = dict(x=.5, y=.94, fontsize=20, weight="bold", color=NAVY)


def figure(title):
    canvas = Figure(figsize=(12, 6.75), facecolor="white")
    FigureCanvasAgg(canvas)
    canvas.suptitle(title, **TITLE_STYLE)
    return canvas


def single(title):
    canvas = figure(title)
    return canvas, canvas.add_axes([.15, .16, .73, .62])


def panels(title):
    canvas = figure(title)
    return canvas, [canvas.add_axes([x, .18, .35, .59]) for x in (.10, .58)]


def embed(title, name):
    canvas = figure(title)
    axis = canvas.add_axes([.035, .05, .93, .80])
    axis.imshow(mpimg.imread(ROOT / f"figures/bandgap_{name}.png"))
    axis.axis("off")
    return canvas


def checkpoint_plot(axis, data, metric, low, high, budgets):
    offsets = np.arange(len(budgets))
    for i, (method, color) in enumerate(METHODS):
        rows = data[(data.method == method) & data.total_queries.isin(budgets)]
        values = rows[metric].to_numpy()
        axis.bar(offsets + (i - .5) * .34, values, .34, color=color, label=method,
                 yerr=[np.maximum(0, values - rows[low].to_numpy()), np.maximum(0, rows[high].to_numpy() - values)],
                 capsize=4)
    axis.set(xticks=offsets, xticklabels=budgets, xlabel="Total queries")
    axis.grid(axis="y", alpha=.2)
    axis.set_axisbelow(True)


def slides():
    budget = pd.read_csv(ROOT / "results/bandgap_budget150_summary.csv")
    reference = pd.read_csv(ROOT / "results/bandgap_budget_summary.csv")
    failures = pd.read_csv(ROOT / "results/bandgap_budget150_failure_summary.csv")
    canvas, axis = single("Which search finds more target-gap materials?")
    bars = axis.barh(["Matbench sample", "Pb/Cd-free pool", "Within 1.3–1.7 eV"],
                     [4604, 4178, 241], color=[NAVY, TEAL, "#529F8F"])
    axis.bar_label(bars, padding=5)
    axis.invert_yaxis()
    axis.set(xlabel="Compositions", xlim=(0, 5300))
    yield canvas

    canvas, axis = single("Both methods share five initial queries at every budget.")
    budgets = [15, 50, 150]
    labels = [f"{total} total" for total in budgets]
    axis.barh(labels, [5] * len(budgets), color=NAVY, label="Shared start", height=.50)
    extra = axis.barh(labels, [total - 5 for total in budgets], left=5, color="#9bd0c6",
                      label="Additional queries", height=.50)
    axis.bar_label(extra, labels=[f"+{total - 5}" for total in budgets], padding=7)
    axis.axvline(5, linestyle=":", color=NAVY, linewidth=1)
    axis.invert_yaxis()
    axis.set(xlabel="Total queries per method", xticks=[0, 15, 50, 100, 150], xlim=(0, 163))
    axis.legend(loc="upper center", bbox_to_anchor=(.5, 1.14), ncols=2)
    yield canvas

    canvas, axis = single("Bayesian search picks the most likely match.")
    x = np.linspace(0, 3, 500)
    for mean, spread, label, color in ((1.5, .28, "Candidate A", TEAL),
                                       (.95, .48, "Candidate B", NAVY)):
        density = np.exp(-.5 * ((x - mean) / spread)**2) / (spread * np.sqrt(2 * np.pi))
        axis.plot(x, density, color=color, label=label)
        axis.fill_between(x, density, where=(x >= 1.3) & (x <= 1.7), color=color, alpha=.27)
    axis.set(xlabel="Illustrative predicted band gap (eV)", ylabel="Predictive density (1/eV)")
    axis.legend()
    yield canvas

    canvas, axes = panels("At 15 queries, Bayesian search leads on both metrics.")
    checkpoint_plot(axes[0], budget, "success_probability", "success_ci_low", "success_ci_high", [15])
    checkpoint_plot(axes[1], budget, "mean_new_matches", "matches_ci_low", "matches_ci_high", [15])
    axes[0].set(ylabel="Runs with a new match", ylim=(0, 1))
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set(ylabel="Mean new matches", ylim=(0, 2.6))
    axes[0].legend()
    yield canvas

    canvas, axes = panels("At 15 queries, the advantage depends on the metric.")
    for axis, metric, label in (
        (axes[0], "matching_candidates", "Difference in mean new matches"),
        (axes[1], "best_error_at_budget_eV", "Difference in mean best error (eV)"),
    ):
        rows = reference[reference.metric == metric]
        delta = rows.difference
        axis.errorbar(rows.length_scale, delta,
                      yerr=[delta - rows.ci_low, rows.ci_high - delta],
                      fmt="o", capsize=5, color=TEAL, label="Bayesian − random, 95% CI")
        axis.axhline(0, color=NAVY, linestyle=":")
        axis.set(xlabel="Kernel length scale", ylabel=label, xticks=rows.length_scale)
        axis.legend(loc="best", fontsize=8)
        axis.grid(alpha=.2)
    yield canvas

    yield embed("Longer budgets separate the two success metrics.", "budget150")
    yield embed("Bayesian search kept picking low-gap samples in one run.", "failure")

    canvas, axis = single("The same compositions recur across 50-query misses.")
    rows = failures[failures.type == "composition"].head(5)
    bars = axis.barh(rows.group, rows.campaigns, color=TEAL)
    axis.bar_label(bars, padding=5)
    axis.invert_yaxis()
    axis.set(xlabel="Bayesian runs selecting this composition (out of 26 misses)", xlim=(0, 26))
    yield canvas

    canvas, axis = single("The extended runs reproduce both earlier checkpoints.")
    earlier = pd.read_csv(ROOT / "results/bandgap_budget50_summary.csv")
    for method, color in METHODS:
        old = earlier[earlier.method == method]
        extended = budget[(budget.method == method) & (budget.total_queries <= 50)]
        axis.plot(old.total_queries, old.mean_new_matches, color=color, label=method)
        check = extended[extended.total_queries.isin([15, 50])]
        axis.scatter(check.total_queries, check.mean_new_matches, edgecolor=color,
                     facecolor="white", zorder=3)
    axis.scatter([], [], edgecolor="0.3", facecolor="white", label="150-query replay at checkpoint")
    axis.set(xlabel="Total queries", ylabel="Mean new matches", xticks=[5, 15, 25, 35, 50])
    axis.legend()
    axis.grid(alpha=.2)
    yield canvas

    canvas, axes = panels("At 150 queries, Bayesian search finds more matches on average.")
    checkpoint_plot(axes[0], budget, "success_probability", "success_ci_low", "success_ci_high", [150])
    checkpoint_plot(axes[1], budget, "mean_new_matches", "matches_ci_low", "matches_ci_high", [150])
    axes[0].set(ylabel="Runs with a new match", ylim=(0, 1.08))
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set(ylabel="Mean new matches", ylim=(0, 32))
    axes[0].legend(loc="lower left")
    yield canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pptx", action="store_true", help="also export an editable-title PowerPoint")
    args = parser.parse_args()
    deck = None
    if args.pptx:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.text import PP_ALIGN
        from pptx.util import Inches, Pt

        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(12), Inches(6.75)

    with PdfPages(ROOT / "bandgap_final_150_slides.pdf") as pdf:
        for canvas in slides():
            title = canvas.texts[0]
            canvas.canvas.draw()
            box = title.get_window_extent(canvas.canvas.get_renderer())
            if box.xmin < .04 * canvas.bbox.width or box.xmax > .96 * canvas.bbox.width:
                raise ValueError(f"Title exceeds slide margins: {title.get_text()}")
            pdf.savefig(canvas)
            if deck is not None:
                title.set_visible(False)
                rendered = BytesIO()
                canvas.savefig(rendered, dpi=150, format="png")
                rendered.seek(0)
                slide = deck.slides.add_slide(deck.slide_layouts[6])
                slide.shapes.add_picture(rendered, 0, 0, deck.slide_width, deck.slide_height)
                box = slide.shapes.add_textbox(Inches(.4), Inches(.37), Inches(11.2), Inches(.47))
                paragraph = box.text_frame.paragraphs[0]
                paragraph.text = title.get_text()
                paragraph.alignment = PP_ALIGN.CENTER
                paragraph.font.name = "DejaVu Sans"
                paragraph.font.size = Pt(20)
                paragraph.font.bold = True
                paragraph.font.color.rgb = RGBColor.from_string(NAVY[1:])
    if deck is not None:
        deck.save(ROOT / "bandgap_final_150_presentation.pptx")


if __name__ == "__main__":
    main()
