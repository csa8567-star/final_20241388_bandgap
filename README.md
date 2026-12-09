# Target-band-gap screening with a ten-query budget

This final project replays Bayesian optimization and random search on the course's Matbench experimental band-gap sample. The search pool contains 4,178 Pb/Cd-free compositions. The target window is 1.3–1.7 eV.

## Reproduce the analysis from a clean checkout

Run these commands from the repository root with Miniforge or Conda installed. If a `mi` environment already exists, use `conda env update -n mi -f environment.yml` in place of the create command.

```bash
conda env create -f environment.yml
conda activate mi
export OPENBLAS_NUM_THREADS=1
python scripts/00_load.py
python -m unittest discover -s tests -v
python scripts/02_bandgap_budget.py
python scripts/03_bandgap_slides.py
```

The first data load uses Matminer's public dataset download and requires network access. A previously downloaded course copy can also be placed at `data/raw/matbench_expt_gap.json.gz`. No API key is required. The smoke test verifies 4,604 rows, the two specified columns, and produces the histogram. The campaign prints the eligible pool size and checks that the two policies have identical initial measurements. The unit tests check query budgets, duplicate rejection, and that labels are fetched individually through the query interface.

## Settings and outputs

`config.yaml` is the single settings file (JSON syntax, which is valid YAML). Seed 42 generates 200 paired initial permutations, and the same stream generates the paired bootstrap indices. Each run has five common initial queries and ten additional queries. The feature matrix and candidate identities are available before querying. Band-gap labels are revealed individually to each search policy.

- `results/bandgap_budget_summary.csv` contains point estimates, across-run standard deviations and paired confidence intervals.
- `results/bandgap_curves.csv` contains curve estimates and pointwise bootstrap intervals.
- `results/bandgap_failure.csv` records the first paired run where the reference Bayesian policy found no new match and random search found at least one.
- `bandgap_final_slides.pdf` is the English slide deck.
- `bandgap_english_speaker_script.md` contains the separate English narration for recording and presenting.

Expected reference results at length scale 0.35 are 38.5% versus 65.0% for at least one new match, and 0.480 versus 1.935 mean new matches (random versus Bayesian). Rounded figures can vary slightly with numerical platform. Compare a rerun against the tracked reference CSV and the reported paired intervals.
