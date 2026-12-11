"""Extend the paired campaign to 150 total queries and summarize 50-query misses."""

import importlib
import json

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter
from pymatgen.core import Composition

budget50 = importlib.import_module("04_bandgap_budget50")
search = budget50.search
ROOT = search.ROOT
TOTAL = 150
CHECKPOINTS = (15, 50)
METRICS = (
    ("success_probability", "success_ci_low", "success_ci_high"),
    ("mean_new_matches", "matches_ci_low", "matches_ci_high"),
)


def curve_summary(random_counts, bayesian_counts, bootstrap, initial):
    rows = []
    for method, counts in (("Random", random_counts), ("Bayesian", bayesian_counts)):
        for column, matches in enumerate(counts.T):
            sampled = matches[bootstrap]
            low, high = np.quantile(sampled.mean(axis=1), [0.025, 0.975])
            success_low, success_high = np.quantile((sampled > 0).mean(axis=1), [0.025, 0.975])
            rows.append({
                "total_queries": initial + column, "method": method,
                "success_probability": np.mean(matches > 0),
                "success_ci_low": success_low, "success_ci_high": success_high,
                "mean_new_matches": matches.mean(),
                "matches_ci_low": low, "matches_ci_high": high,
            })
    return pd.DataFrame(rows).sort_values("total_queries", kind="stable")


def verify_checkpoints(results, random_counts, bayesian_counts, initial):
    budget50.verify_checkpoint(random_counts, bayesian_counts, initial)
    reference = pd.read_csv(ROOT / "results/bandgap_budget50_summary.csv")
    for step in CHECKPOINTS:
        actual = results[results["total_queries"] == step].set_index("method").sort_index()
        expected = reference[reference["total_queries"] == step].set_index("method").sort_index()
        try:
            pd.testing.assert_frame_equal(actual, expected, check_exact=True, check_dtype=False)
        except AssertionError as error:
            raise SystemExit(f"{step}-query checkpoint mismatch. No outputs written.\n{error}") from error


def failure_summary(campaigns, bayesian_counts, formulas, config):
    initial = config["initial"]
    additional = 50 - initial
    failures = np.flatnonzero(bayesian_counts[:, additional] == 0)
    scope_counts = []
    picks = []
    for index in failures:
        values, trace = campaigns[index]
        # Initial measurements are excluded from the discovery curve, but reported separately.
        initial_match = bool(np.any(np.abs(values[:initial] - config["target"]) <= config["tolerance"] + 1e-9))
        for step, (candidate, measured, *_prediction) in enumerate(trace[:additional], initial + 1):
            formula = formulas[candidate]
            elements = sorted(Composition(formula).get_el_amt_dict())
            picks.append((int(index) + 1, step, formula, "-".join(elements), measured, initial_match))
    details = pd.DataFrame(picks, columns=[
        "campaign", "total_queries", "composition", "element_system", "measured_eV", "initial_match",
    ])
    for category in ("element_system", "composition"):
        counts = details.groupby(category).agg(
            selections=("campaign", "size"), campaigns=("campaign", "nunique"),
        ).reset_index().rename(columns={category: "group"})
        counts.insert(0, "type", category)
        scope_counts.append(counts)
    elements = details.assign(element=details["element_system"].str.split("-")).explode("element")
    counts = elements.groupby("element").agg(
        selections=("campaign", "size"), campaigns=("campaign", "nunique"),
    ).reset_index().rename(columns={"element": "group"})
    counts.insert(0, "type", "element")
    scope_counts.append(counts)
    summary = pd.concat(scope_counts).sort_values(
        ["type", "selections", "campaigns", "group"], ascending=[True, False, False, True],
    )
    return details, summary


def save_figure(results):
    figure = Figure(figsize=(12, 4.7), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 2, sharex=True)
    for axis, (metric, low, high) in zip(axes, METRICS, strict=True):
        for method, color in (("Random", search.RANDOM_COLOR), ("Bayesian", search.BAYESIAN_COLOR)):
            rows = results[results["method"] == method]
            axis.plot(rows["total_queries"], rows[metric], color=color, label=method)
            axis.fill_between(rows["total_queries"], rows[low], rows[high], color=color, alpha=.18)
        for step in CHECKPOINTS:
            axis.axvline(step, linestyle=":", color="0.45")
        axis.set(xlabel="Total measurements", xticks=[5, 15, 50, 75, 100, 125, TOTAL])
        axis.grid(alpha=.2)
    axes[0].set(ylabel="Runs with at least one new match", ylim=(0, 1.02))
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set(ylabel="Mean number of new matches")
    axes[0].legend(loc="lower right")
    axes[1].legend(loc="upper left")
    figure.savefig(ROOT / "figures/bandgap_budget150.png", dpi=170, facecolor="white")


def main():
    config = json.loads((ROOT / "config.yaml").read_text())
    initial = config["initial"]
    data = search.load_dataset("matbench_expt_gap", data_home=str(ROOT / "data/raw"),
                               download_if_missing=False)
    if data.shape != (4604, 2) or list(data.columns) != ["composition", "gap expt"]:
        raise ValueError("Unexpected Matbench dataset schema")
    features, allowed = search.composition_features(data["composition"], config["excluded_elements"])
    labels = data.loc[allowed, "gap expt"].to_numpy()
    formulas = data.loc[allowed, "composition"].to_numpy()
    if len(features) != 4178 or (initial, config["seed"], config["campaigns"],
                                config["baseline_length"]) != (5, 42, 200, 0.35):
        raise SystemExit("Reference configuration or candidate count changed. No outputs written.")
    print(f"Eligible candidates: {len(features)}; running {config['campaigns']} paired campaigns.",
          flush=True)
    rng = np.random.default_rng(config["seed"])
    orders = np.array([rng.permutation(len(features)) for _ in range(config["campaigns"])])
    bootstrap = rng.integers(config["campaigns"],
                             size=(config["bootstrap_samples"], config["campaigns"]))
    kernel = search.cdist(features, features, "sqeuclidean")
    kernel *= -0.5 / config["baseline_length"]**2
    np.exp(kernel, out=kernel)
    extended = {**config, "additional": TOTAL - initial}
    random = np.array([search.random_search(search.Oracle(labels).query, order, TOTAL)
                       for order in orders])
    campaigns = []
    for number, order in enumerate(orders, 1):
        campaigns.append(search.bayesian_search(kernel, search.Oracle(labels).query, order, extended))
        if number % 50 == 0:
            print(f"Completed {number}/{len(orders)} Bayesian campaigns.", flush=True)
    bayesian = np.array([values for values, _ in campaigns])
    if not np.array_equal(random[:, :initial], bayesian[:, :initial]):
        raise AssertionError("Initial measurements differ")
    random_counts = budget50.discovery_counts(random, config)
    bayesian_counts = budget50.discovery_counts(bayesian, config)
    results = curve_summary(random_counts, bayesian_counts, bootstrap, initial)
    verify_checkpoints(results, random_counts, bayesian_counts, initial)
    print("15- and 50-query checkpoints match the prior results exactly.", flush=True)

    details, summary = failure_summary(campaigns, bayesian_counts, formulas, config)
    results.to_csv(ROOT / "results/bandgap_budget150_summary.csv", index=False, float_format="%.6f")
    details.to_csv(ROOT / "results/bandgap_budget150_failure_picks.csv", index=False, float_format="%.6f")
    summary.to_csv(ROOT / "results/bandgap_budget150_failure_summary.csv", index=False)
    save_figure(results)
    print(results[results["total_queries"].isin((*CHECKPOINTS, TOTAL))].to_string(index=False))
    print(f"Bayesian runs without a new match by query 50: {details['campaign'].nunique()}")
    print(f"Of these, runs with an initial match: {details.loc[details['initial_match'], 'campaign'].nunique()}")
    print(summary.groupby("type", sort=False).head(5).to_string(index=False))


if __name__ == "__main__":
    main()
