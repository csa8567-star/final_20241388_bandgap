"""Extend the paired bandgap campaign to 50 queries without changing reference outputs."""

import importlib
import json

import numpy as np
import pandas as pd

search = importlib.import_module("02_bandgap_budget")
ROOT = search.ROOT
TOTAL = 50
REFERENCE_TOTAL = 15
EXPECTED = ((77, 96), (130, 387))


def prepare_oracle_data(data, excluded_elements):
    features, allowed = search.composition_features(data["composition"], excluded_elements)
    # Transfer labels to the oracle in feature order without filtering on their values.
    return features, data.loc[allowed, "gap expt"].to_numpy()


def discovery_counts(values, config):
    additional = values[:, config["initial"]:]
    matches = np.abs(additional - config["target"]) <= config["tolerance"] + 1e-9
    return np.column_stack((np.zeros(len(values), dtype=int), matches.cumsum(axis=1)))


def verify_checkpoint(random_counts, bayesian_counts, initial):
    index = REFERENCE_TOTAL - initial
    actual = tuple(
        (int(np.count_nonzero(counts[:, index])), int(counts[:, index].sum()))
        for counts in (random_counts, bayesian_counts)
    )
    if actual != EXPECTED:
        raise SystemExit(
            "15-query checkpoint mismatch. No outputs written. "
            f"Expected (successful runs, total matches) {EXPECTED}; "
            f"observed {actual} for random and Bayesian, respectively."
        )


def save_results(random_counts, bayesian_counts, bootstrap, initial):
    figure = search.Figure(figsize=(9, 4.6), layout="constrained")
    search.FigureCanvasAgg(figure)
    axes = figure.subplots()
    rows = []
    steps = np.arange(initial, TOTAL + 1)
    for method, counts, color in (
        ("Random", random_counts, search.RANDOM_COLOR),
        ("Bayesian", bayesian_counts, search.BAYESIAN_COLOR),
    ):
        curve = []
        for column, step in enumerate(steps):
            matches = counts[:, column]
            successes = matches > 0
            sampled = matches[bootstrap]
            match_low, match_high = np.quantile(sampled.mean(axis=1), [0.025, 0.975])
            success_low, success_high = np.quantile((sampled > 0).mean(axis=1), [0.025, 0.975])
            curve.append((matches.mean(), match_low, match_high))
            rows.append({
                "total_queries": step, "method": method,
                "success_probability": successes.mean(),
                "success_ci_low": success_low, "success_ci_high": success_high,
                "mean_new_matches": matches.mean(),
                "matches_ci_low": match_low, "matches_ci_high": match_high,
            })
        mean, low, high = np.asarray(curve).T
        axes.plot(steps, mean, color=color, label=method)
        axes.fill_between(steps, low, high, color=color, alpha=0.18)
    axes.axvline(REFERENCE_TOTAL, color="0.45", linestyle=":", label="15-query checkpoint")
    axes.set(xlabel="Total measurements (including the five initial measurements)",
             ylabel="Mean number of new matches", xticks=np.arange(initial, TOTAL + 1, 5))
    axes.legend()
    axes.grid(alpha=0.2)
    results = pd.DataFrame(rows).sort_values("total_queries", kind="stable")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "figures").mkdir(exist_ok=True)
    results.to_csv(ROOT / "results/bandgap_budget50_summary.csv", index=False, float_format="%.6f")
    figure.savefig(ROOT / "figures/bandgap_budget50.png", dpi=155, facecolor="white")
    print(results[results["total_queries"].isin([REFERENCE_TOTAL, TOTAL])].to_string(index=False))


def main():
    config = json.loads((ROOT / "config.yaml").read_text())
    initial = config["initial"]
    if (initial, config["additional"], config["seed"], config["campaigns"],
            config["baseline_length"], config["target"], config["tolerance"]) != (
            5, 10, 42, 200, 0.35, 1.5, 0.2):
        raise SystemExit("Reference configuration changed. No outputs written.")
    data = search.load_dataset("matbench_expt_gap", data_home=str(ROOT / "data/raw"),
                               download_if_missing=False)
    if data.shape != (4604, 2) or list(data.columns) != ["composition", "gap expt"]:
        raise ValueError("Unexpected Matbench dataset schema")
    features, labels = prepare_oracle_data(data, config["excluded_elements"])
    if len(features) != 4178:
        raise SystemExit(f"Unexpected candidate pool size: {len(features)}. No outputs written.")
    print(f"Schema OK; source rows: {len(data)}; eligible: {len(features)}", flush=True)
    rng = np.random.default_rng(config["seed"])
    orders = np.array([rng.permutation(len(features)) for _ in range(config["campaigns"])])
    bootstrap = rng.integers(config["campaigns"],
                             size=(config["bootstrap_samples"], config["campaigns"]))
    extended = {**config, "additional": TOTAL - initial}
    kernel = search.cdist(features, features, "sqeuclidean")
    kernel *= -0.5 / config["baseline_length"]**2
    np.exp(kernel, out=kernel)

    random = np.array([search.random_search(search.Oracle(labels).query, order, TOTAL)
                       for order in orders])
    bayesian = np.array([search.bayesian_search(kernel, search.Oracle(labels).query,
                                                order, extended)[0] for order in orders])
    if not np.array_equal(random[:, :initial], bayesian[:, :initial]):
        raise AssertionError("Initial measurements differ")
    random_counts = discovery_counts(random, config)
    bayesian_counts = discovery_counts(bayesian, config)
    verify_checkpoint(random_counts, bayesian_counts, initial)
    print("15-query checkpoint matched all four reference values.", flush=True)
    save_results(random_counts, bayesian_counts, bootstrap, initial)


if __name__ == "__main__":
    main()
