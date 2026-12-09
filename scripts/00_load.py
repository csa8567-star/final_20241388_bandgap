from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matminer.datasets import load_dataset


def main():
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    figures_dir = project_root / "figures"

    raw_dir.mkdir(parents=True, exist_ok=True)
    dataset = load_dataset("matbench_expt_gap", data_home=str(raw_dir))

    columns = dataset.columns.tolist()
    if len(dataset) != 4604 or columns != ["composition", "gap expt"]:
        raise ValueError(f"Unexpected dataset schema: {len(dataset)} rows, columns {columns}")
    print(f"Verified {len(dataset):,} rows and columns {columns}")

    figures_dir.mkdir(parents=True, exist_ok=True)
    figure = Figure(figsize=(8, 5), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots()
    axes.hist(dataset["gap expt"], bins=30, color="steelblue", edgecolor="white")
    axes.set(title="Experimental band gaps", xlabel="Band gap (eV)", ylabel="Count")
    figure.savefig(figures_dir / "gap_hist.png", dpi=150)


if __name__ == "__main__":
    main()
