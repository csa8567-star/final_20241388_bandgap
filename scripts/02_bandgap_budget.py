"""Replay paired bandgap-search campaigns with a query-only oracle."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matminer.datasets import load_dataset
from pymatgen.core import Composition
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parents[1]
RANDOM_COLOR = "#173448"
BAYESIAN_COLOR = "#087C7B"


class Oracle:
    def __init__(self, labels):
        self._labels = labels
        self.history = {}

    def query(self, candidate):
        if candidate in self.history:
            raise ValueError(f"Candidate already queried: {candidate}")
        label = float(self._labels[candidate])
        self.history[candidate] = label
        return label


def composition_features(formulas, excluded_elements):
    compositions = formulas.map(Composition)
    excluded = set(excluded_elements)
    allowed = compositions.map(lambda composition: excluded.isdisjoint(composition.get_el_amt_dict()))
    fractions = pd.DataFrame([
        composition.fractional_composition.get_el_amt_dict()
        for composition in compositions[allowed]
    ]).fillna(0).sort_index(axis=1).to_numpy()
    if not np.allclose(fractions.sum(axis=1), 1):
        raise ValueError("Invalid fractions")
    return fractions, allowed


def prepare_candidates(config):
    data = load_dataset("matbench_expt_gap", data_home=str(ROOT / "data/raw"))
    if data.shape != (4604, 2) or list(data.columns) != ["composition", "gap expt"]:
        raise ValueError("Unexpected Matbench dataset schema")
    fractions, allowed = composition_features(data["composition"], config["excluded_elements"])
    labels = data.loc[allowed, "gap expt"].to_numpy()
    if not np.isfinite(labels).all():
        raise ValueError("Invalid bandgaps")
    return fractions, labels, data.loc[allowed, "composition"].to_numpy()


def bayesian_search(kernel, query, order, config):
    initial, additional = config["initial"], config["additional"]
    target, tolerance = config["target"], config["tolerance"]
    prior_std, noise_std = config["prior_std"], config["noise_std"]
    observed = order[:initial].tolist()
    values = [query(candidate) for candidate in observed]
    remaining = order[initial:]
    trace = []
    for _ in range(additional):
        cross = kernel[np.ix_(observed, remaining)]
        covariance = kernel[np.ix_(observed, observed)]
        factor = cho_factor(covariance + (noise_std / prior_std)**2 * np.eye(len(observed)))
        mean = target + cross.T @ cho_solve(factor, np.asarray(values) - target)
        variance = 1 - np.sum(cross * cho_solve(factor, cross), axis=0)
        std = np.sqrt(prior_std**2 * np.maximum(variance, 0) + noise_std**2)
        score = ndtr((target + tolerance - mean) / std) - ndtr((target - tolerance - mean) / std)
        # Treat numerically indistinguishable scores as ties in seeded order.
        position = int(np.flatnonzero(score >= score.max() - 1e-12)[0])
        picked = int(remaining[position])
        measurement = query(picked)
        trace.append((picked, measurement, mean[position], std[position], score[position]))
        values.append(measurement)
        observed.append(picked)
        remaining = np.delete(remaining, position)
    return np.asarray(values), trace


def random_search(query, order, total):
    return np.array([query(candidate) for candidate in order[:total]])


def mean_difference(random, bayesian, bootstrap):
    difference = bayesian.astype(float) - random
    low, high = np.quantile(difference[bootstrap].mean(axis=1), [0.025, 0.975])
    return dict(random=random.mean(), bayesian=bayesian.mean(), difference=difference.mean(),
                ci_low=low, ci_high=high,
                random_std=random.std(ddof=1), bayesian_std=bayesian.std(ddof=1))


def save_curves(metrics, bootstrap, initial):
    paths = []
    rows = []
    for name, label, first, random, bayesian in metrics:
        figure = Figure(figsize=(9, 4.6), layout="constrained")
        FigureCanvasAgg(figure)
        axes = figure.subplots()
        steps = np.arange(first, first + random.shape[1])
        for method, values, color in (
            ("Random", random, RANDOM_COLOR), ("Bayesian", bayesian, BAYESIAN_COLOR)
        ):
            mean = values.mean(axis=0)
            low, high = np.quantile(values[bootstrap].mean(axis=1), [0.025, 0.975], axis=0)
            axes.plot(steps, mean, marker="o", color=color, label=method)
            axes.fill_between(steps, low, high, color=color, alpha=0.18)
            rows.extend(zip([name] * len(steps), [method] * len(steps), steps, mean, low, high))
        axes.set(xlabel="Total queries (including initial measurements)", ylabel=label,
                 xticks=np.arange(1, steps[-1] + 1))
        axes.axvline(initial, color="0.65", linestyle=":")
        axes.grid(alpha=.2)
        axes.legend()
        path = ROOT / f"figures/bandgap_{name}.png"
        figure.savefig(path, dpi=155, facecolor="white")
        paths.append(path)
    pd.DataFrame(rows, columns=["metric", "method", "total_queries", "mean", "ci_low", "ci_high"]
                 ).to_csv(ROOT / "results/bandgap_curves.csv", index=False, float_format="%.6f")
    return paths


def save_failure(trace, formulas, campaign, order, random_values, initial, target, tolerance):
    failure = pd.DataFrame(trace, columns=["candidate", "measured_eV", "predicted_eV",
                                          "predicted_std_eV", "probability_in_window"])
    failure["candidate"] = failure["candidate"].astype(int)
    failure["composition"] = formulas[failure["candidate"]]
    failure["random_composition"] = formulas[order[initial:initial + len(failure)]]
    failure["random_measured_eV"] = random_values[initial:]
    failure["additional_query"] = np.arange(1, len(failure) + 1)
    failure.insert(0, "campaign", campaign)
    failure.to_csv(ROOT / "results/bandgap_failure.csv", index=False, float_format="%.6f")
    steps = failure["additional_query"]
    figure = Figure(figsize=(9, 4.8), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.axhspan(target - tolerance, target + tolerance, color="0.86", label="Target window")
    axis.plot(steps, failure["measured_eV"], "o-", color=BAYESIAN_COLOR, label="Bayesian measured")
    axis.errorbar(steps, failure["predicted_eV"], yerr=failure["predicted_std_eV"],
                  fmt="x--", capsize=4, alpha=.72, color=BAYESIAN_COLOR,
                  label="Bayesian prediction ± 1 SD")
    axis.plot(steps, failure["random_measured_eV"], "s:", color=RANDOM_COLOR, label="Random measured")
    axis.set(xlabel="Additional query", ylabel="Band gap (eV)", xticks=steps)
    axis.grid(alpha=.2)
    axis.legend(ncols=2)
    figure.savefig(ROOT / "figures/bandgap_failure.png", dpi=155)
    return failure


def main():
    config = json.loads((ROOT / "config.yaml").read_text())
    features, gaps, formulas = prepare_candidates(config)
    initial, additional = config["initial"], config["additional"]
    total = initial + additional
    limit = min(150, len(gaps) // 10) if len(gaps) < 1500 else 150
    if not 0 < initial < total <= limit:
        raise ValueError("Invalid query budget")
    target, tolerance = config["target"], config["tolerance"]
    trials = config["campaigns"]
    rng = np.random.default_rng(config["seed"])
    orders = np.array([rng.permutation(len(gaps)) for _ in range(trials)])
    bootstrap = rng.integers(trials, size=(config["bootstrap_samples"], trials))
    for folder in ("results", "figures"):
        (ROOT / folder).mkdir(exist_ok=True)

    def is_match(values):
        return np.abs(values - target) <= tolerance + 1e-9

    random_values = np.array([random_search(Oracle(gaps).query, order, total) for order in orders])
    random_counts = is_match(random_values[:, initial:]).cumsum(axis=1)
    random_best = np.minimum.accumulate(np.abs(random_values - target), axis=1)
    distances = cdist(features, features, "sqeuclidean")
    records = []
    for length in config["length_scales"]:
        kernel = np.exp(distances * (-0.5 / length**2))
        campaigns = [bayesian_search(kernel, Oracle(gaps).query, order, config) for order in orders]
        values = np.array([values for values, _ in campaigns])
        counts = is_match(values[:, initial:]).cumsum(axis=1)
        best = np.minimum.accumulate(np.abs(values - target), axis=1)
        for name, random, bayesian in (
            ("success_probability", random_counts[:, -1] > 0, counts[:, -1] > 0),
            ("matching_candidates", random_counts[:, -1], counts[:, -1]),
            ("best_error_at_budget_eV", random_best[:, -1], best[:, -1]),
        ):
            records.append(dict(length_scale=length, metric=name,
                                **mean_difference(random, bayesian, bootstrap)))
        if length == config["baseline_length"]:
            if not np.array_equal(random_values[:, :initial], values[:, :initial]):
                raise AssertionError("Initial measurements differ")
            save_curves([
                ("best_so_far", "Mean best absolute error (eV)", 1, random_best, best),
                ("success", "Probability of at least one new match", initial,
                 np.column_stack((np.zeros(trials), random_counts > 0)),
                 np.column_stack((np.zeros(trials), counts > 0))),
                ("matches", "Mean number of new matches", initial,
                 np.column_stack((np.zeros(trials), random_counts)),
                 np.column_stack((np.zeros(trials), counts))),
            ], bootstrap, initial)
            failure = np.flatnonzero((counts[:, -1] == 0) & (random_counts[:, -1] > 0))
            if len(failure):
                index = int(failure[0])
                save_failure(campaigns[index][1], formulas, index + 1, orders[index],
                             random_values[index], initial, target, tolerance)
                print(f"First paired failure: campaign {index + 1}; total: {len(failure)}/{trials}")
        del kernel
    results = pd.DataFrame(records)
    results.to_csv(ROOT / "results/bandgap_budget_summary.csv", index=False, float_format="%.6f")
    print(f"Schema OK; eligible: {len(gaps)}, matching: {is_match(gaps).sum()}, total queries: {total}")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
