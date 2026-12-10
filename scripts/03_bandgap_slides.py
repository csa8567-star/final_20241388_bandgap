"""Build the rubric-format English PDF from the campaign outputs."""

import json
from pathlib import Path

import matplotlib.image as mpimg
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parents[1]
NAVY = "#173448"
TEAL = "#087C7B"


def page(title):
    figure = Figure(figsize=(12, 6.75), facecolor="white")
    figure.suptitle(title, x=0.5, y=0.933, fontsize=20, weight="bold", color=NAVY)
    return figure, figure.add_axes([.13, .16, .74, .62])


def save_page(pdf, figure):
    canvas = FigureCanvasAgg(figure)
    canvas.draw()
    left, right = figure.bbox.xmax * .04, figure.bbox.xmax * .96
    title_box = figure.texts[0].get_window_extent(canvas.get_renderer())
    if title_box.xmin < left or title_box.xmax > right:
        raise ValueError(f"Title exceeds slide margins: {figure.texts[0].get_text()}")
    pdf.savefig(figure)


def picture_page(pdf, title, name):
    figure, axes = page(title)
    axes.set_position([.07, .075, .86, .75])
    axes.imshow(mpimg.imread(ROOT / f"figures/bandgap_{name}.png"))
    axes.axis("off")
    save_page(pdf, figure)


def main():
    config = json.loads((ROOT / "config.yaml").read_text())
    data = pd.read_csv(ROOT / "results/bandgap_budget_summary.csv")
    baseline = data[data.length_scale == config["baseline_length"]].set_index("metric")
    with PdfPages(ROOT / "bandgap_final_slides.pdf") as pdf:
        figure, axes = page("Which search finds more matches in ten extra queries?")
        axes.barh(["Course sample", "Pb/Cd-free pool", "Within 1.3–1.7 eV"],
                  [4604, 4178, 241], color=[NAVY, TEAL, "#529F8F"])
        axes.set(xlabel="Number of compositions", xlim=(0, 5000))
        axes.invert_yaxis()
        axes.grid(axis="x", alpha=.2)
        save_page(pdf, figure)

        figure, axes = page("Both methods start with the same five samples.")
        axes.barh(["Random", "Bayesian"], [5, 5], color=NAVY, label="Common initial queries")
        axes.barh(["Random", "Bayesian"], [10, 10], left=5, color=TEAL, label="Additional queries")
        axes.set(xlabel="Total candidate queries per run", xlim=(0, 15), xticks=[0, 5, 10, 15])
        axes.legend(loc="upper center", bbox_to_anchor=(.5, 1.12), ncols=2)
        save_page(pdf, figure)

        figure, axes = page("Bayesian search picks the most likely match.")
        x = np.linspace(.3, 2.7, 500)
        for mean, std, label, color in (
            (1.50, .28, "Candidate A", TEAL), (.95, .48, "Candidate B", NAVY)
        ):
            density = np.exp(-.5 * ((x - mean) / std)**2) / (std * np.sqrt(2 * np.pi))
            axes.plot(x, density, color=color, label=label)
            axes.fill_between(x, density, where=(x >= 1.3) & (x <= 1.7), color=color, alpha=.27)
        axes.set(xlabel="Illustrative predicted band gap (eV)", ylabel="Predictive density (1/eV)")
        axes.legend()
        save_page(pdf, figure)

        success = baseline.loc["success_probability"]
        picture_page(pdf, f"Bayesian search finds a new match in {success.bayesian:.0%} of runs.",
                     "success")
        picture_page(pdf, "Bayesian search finds 1.46 more matches per run.", "matches")
        picture_page(pdf, "Best-error differences are inconclusive at query fifteen.",
                     "best_so_far")
        picture_page(pdf, "In one failed run, Bayesian search keeps picking low-gap samples.",
                     "failure")

        figure, axes = page("Bayesian search finds more matches across all three settings.")
        subset = data[data.metric == "matching_candidates"]
        y = subset["difference"]
        axes.errorbar(subset.length_scale, y,
                      yerr=[y - subset.ci_low, subset.ci_high - y],
                      fmt="o", color=TEAL, capsize=7, markersize=8, label="Paired 95% interval")
        axes.axhline(0, color=NAVY, linestyle=":")
        axes.set(xlabel="Kernel length scale", ylabel="Additional matches: Bayesian − random",
                 xticks=subset.length_scale, ylim=(-.15, 2.1))
        axes.legend()
        axes.grid(alpha=.2)
        save_page(pdf, figure)

        figure, axes = page("Bayesian search finds more matches in this pool.")
        row = baseline.loc["matching_candidates"]
        axes.bar(["Random", "Bayesian"], [row.random, row.bayesian], color=[NAVY, TEAL], width=.55)
        axes.set(ylabel="Mean new matches at the ten-query budget", ylim=(0, 2.3))
        axes.grid(axis="y", alpha=.2)
        save_page(pdf, figure)


if __name__ == "__main__":
    main()
