# Target-band-gap screening with a ten-query budget

This final project replays Bayesian optimization and random search on the course's Matbench experimental band-gap sample. The search pool contains 4,178 Pb/Cd-free compositions. The target window is 1.3–1.7 eV.

## Final submission materials

- [Submission slides (PDF)](final_20241388_bandgap.pdf)
- [Editable presentation (PowerPoint)](final_20241388_bandgap.pptx)
- [English presentation script](final_20241388_bandgap_english_script.docx)
- [Korean study guide](final_20241388_bandgap_study_guide.docx)
- [Rubric evidence](RUBRIC.md) and [150-query results](results/bandgap_budget150_summary.csv)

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

## Extend the reference campaign to 50 total queries

With the course dataset already under `data/raw/`, run these commands from the project root in the `mi` environment:

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -v
python scripts/04_bandgap_budget50.py
```

This extension keeps the five common initial queries and evaluates 45 additional candidates per method, at length scale 0.35. It uses the same candidate order, random seed, and selection rules as the reference experiment. Initial matches are excluded from the new-match metrics. Before writing anything, the script checks the exact 15-query counts underlying the four reference results above. A mismatch stops the run and prints the expected and observed counts.

The only outputs are `results/bandgap_budget50_summary.csv` and `figures/bandgap_budget50.png`. The CSV reports success rates and mean new matches at total queries 5 through 50. The intervals are pointwise 95% bootstrap intervals over the paired runs. The dotted line in the graph marks the 15-query checkpoint.

## Extend the same campaign to 150 total queries

With the course data and the 50-query summary available, run in `mi`:

```bash
export OPENBLAS_NUM_THREADS=1
python scripts/05_bandgap_budget150.py
```

The two-panel figure and summary track discoveries after the five shared initial measurements. The run writes its own `bandgap_budget150` files only after verifying the 15- and 50-query checkpoints against the prior results. The failure CSVs give the 45 post-initial picks in each Bayesian run with zero new matches by query 50 and group those picks by formula, element system, or individual element. `initial_match` identifies runs that already had a qualifying composition among the first five.

## Build the extended submission slides

After producing the reference, 50-query, and 150-query results, run:

    python scripts/06_bandgap_final_deck.py

This builds the English submission PDF. To regenerate the optional PowerPoint, install python-pptx in the authoring environment and run the same command with the `--pptx` flag. Use the separate English script for rehearsal and recording. The Korean study guide explains the analysis and provides practice questions.
