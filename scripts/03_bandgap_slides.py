"""Build the rubric-format English PDF from the campaign outputs."""

import json
from pathlib import Path

import matplotlib.image as mpimg
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parents[1]
NAVY = "#173448"
TEAL = "#087C7B"


def page(title):
    figure = Figure(figsize=(12, 6.75), facecolor="white")
    figure.suptitle(title, x=0.55, y=0.933, fontsize=21, weight="bold", color=NAVY)
    return figure, figure.add_axes([.13, .16, .74, .62])


def picture_page(pdf, title, name):
    figure, axes = page(title)
    axes.set_position([.07, .075, .86, .75])
    axes.imshow(mpimg.imread(ROOT / f"figures/bandgap_{name}.png"))
    axes.axis("off")
    pdf.savefig(figure)


def main():
    config = json.loads((ROOT / "config.yaml").read_text())
    data = pd.read_csv(ROOT / "results/bandgap_budget_summary.csv")
    baseline = data[data.length_scale == config["baseline_length"]].set_index("metric")
    with PdfPages(ROOT / "bandgap_final_slides.pdf") as pdf:
        figure, axes = page("Can Bayesian search find more target-gap materials in ten extra measurements?")
        axes.barh(["Course sample", "Pb/Cd-free pool", "Within 1.3–1.7 eV"],
                  [4604, 4178, 241], color=[NAVY, TEAL, "#529F8F"])
        axes.set(xlabel="Number of compositions", xlim=(0, 5000))
        axes.invert_yaxis()
        axes.grid(axis="x", alpha=.2)
        pdf.savefig(figure)

        figure, axes = page("Both search methods start with the same five measured candidates.")
        axes.barh(["Random", "Bayesian"], [5, 5], color=NAVY, label="Common initial queries")
        axes.barh(["Random", "Bayesian"], [10, 10], left=5, color=TEAL, label="Additional queries")
        axes.set(xlabel="Total candidate queries per run", xlim=(0, 15), xticks=[0, 5, 10, 15])
        axes.legend(loc="upper center", bbox_to_anchor=(.5, 1.12), ncols=2)
        pdf.savefig(figure)

        figure, axes = page("Bayesian search selects by predicted probability inside the target window.")
        x = np.linspace(.3, 2.7, 500)
        for mean, std, label, color in (
            (1.50, .28, "Candidate A", TEAL), (.95, .48, "Candidate B", NAVY)
        ):
            density = np.exp(-.5 * ((x - mean) / std)**2) / (std * np.sqrt(2 * np.pi))
            axes.plot(x, density, color=color, label=label)
            axes.fill_between(x, density, where=(x >= 1.3) & (x <= 1.7), color=color, alpha=.27)
        axes.set(xlabel="Illustrative predicted band gap (eV)", ylabel="Predictive density (1/eV)")
        axes.legend()
        pdf.savefig(figure)

        success = baseline.loc["success_probability"]
        picture_page(pdf, f"Bayesian search finds a new match in {success.bayesian:.0%} of runs.",
                     "success")
        picture_page(pdf, "Bayesian search finds about four times as many matching candidates.",
                     "matches")
        picture_page(pdf, "The best-error difference is inconclusive at fifteen total queries.",
                     "best_so_far")
        picture_page(pdf, "In one failed run, Bayesian search repeatedly samples low-gap compositions.",
                     "failure")

        figure, axes = page("The match-count advantage persists across three kernel length scales.")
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
        pdf.savefig(figure)

        figure, axes = page("For this candidate pool, Bayesian search yields more matches in ten queries.")
        row = baseline.loc["matching_candidates"]
        axes.bar(["Random", "Bayesian"], [row.random, row.bayesian], color=[NAVY, TEAL], width=.55)
        axes.set(ylabel="Mean new matches at the ten-query budget", ylim=(0, 2.3))
        axes.grid(axis="y", alpha=.2)
        pdf.savefig(figure)


if __name__ == "__main__":
    main()
