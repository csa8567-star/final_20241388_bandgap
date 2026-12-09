# Project: Can Bayesian search find more target-band-gap materials in ten extra queries?

- Use the `mi` environment and the course's `matbench_expt_gap` sample only. Keep raw data under `data/raw/` and API keys in the ignored `.env` file.
- W09 smoke test: `scripts/00_load.py` verifies 4,604 rows and the `composition` and `gap expt` columns, stores the raw sample, and produces `figures/gap_hist.png`.
- Run the final campaign from `config.yaml`. The reference campaign uses seed 42, 200 paired runs, five common initial queries, and ten additional queries. Both methods use the same eligible pool.
- Start with labels hidden. A policy may obtain a label only by querying a candidate. Run the query-only check before reporting results.
- Print row counts and a sanity check at each data-processing stage. Use no synthetic-data fallback.
- Preserve existing work and ask before deleting files.
