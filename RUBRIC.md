# Rubric evidence for the final project

Basis: W09-1 course PDF, pages 35–39. The talk criteria must be delivered in both the English recording and the live presentation.

| Item | Evidence to present |
|---|---|
| A1 | Slide 1 motivates solar-absorber screening, asks how many more 1.3–1.7 eV matches can be found in ten extra queries, and equates one query to synthesizing and measuring one material. |
| A2 | Slides 1–2 identify the Matbench oracle, the 4,178 eligible candidates, total budgets and hidden labels. |
| A3 | Slide 3 explains the atomic-fraction representation, Gaussian-process uncertainty, fixed hyperparameters and length-scale sensitivity check. |
| A4 | Slide 3 shows the probability-in-window acquisition and explains how predictive uncertainty can admit off-target means and why similar choices may recur. |
| A5 | Slide 2 explains five shared randomly selected starts and why they were shared and kept small. |
| A6 | Slide 2 states the comparison metrics, 200 paired runs, seed 42 and equal pool, starts and budgets before results. |
| A7 | Slides 4–6 read axes, uncertainty and performance relative to random across 15, 50 and 150 queries. |
| A8 | Slide 7 compares campaign 14's predictive standard deviations to the target window, explains why low predicted means remained competitive, and identifies nine measurements below prediction. Slide 8 summarizes repeated picks among 50-query misses. |
| A9 | Slide 10 limits the conclusion to starting-order variation in a fixed composition-only pool. |
| A10 | Slide 10 states how the expectation held and ends with the ten-extra-query answer and longer-budget trade-off. |
| B1 | README.md, environment.yml, config.yaml and four unit tests specify and check the reproduction path. |
| B2 | Slide 9 shows the earlier checkpoints reproduced in the extension. The tracked CSVs hold the reference estimates, uncertainty and failure records for comparison with a clean rerun. |

Submit the English slide PDF, your English recording, and the fixed code commit. The editable PowerPoint and separate narration accompany the PDF for rehearsal.
