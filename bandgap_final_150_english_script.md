# English presentation script

Target delivery time is **9:35**, leaving 25 seconds before the 10-minute cutoff. The timestamps are rehearsal targets. Use the submitted PDF while speaking and keep this script separate.

## Slide 1 · 0:00–0:55 · Screening question

Solar absorber screening starts with a suitable band gap. Each query represents the cost of synthesizing and measuring one material. With ten extra queries, how many more candidates between 1.3 and 1.7 electron volts can Bayesian optimization find than random search? I expected an advantage because related compositions might provide information about one another.

The bars show the pool. The course sample is Matbench Experimental Band Gap, accessed through Matminer. It contains 4,604 compositions. Excluding compounds with lead or cadmium left 4,178 candidates. Of those, 241 qualify. That last count describes the dataset. The search policies never receive the list of qualifying candidates.

## Slide 2 · 0:55–2:00 · Fair comparison

The dataset acts as a frozen experiment. When a method picks a candidate, I reveal that candidate’s recorded band gap. The other values remain hidden. Both methods get the same five random starting measurements in the same order. Five represents a small set a lab might already have. Random search then picks uniformly without replacement from the remaining candidates.

I generated 200 paired starting orders with seed 42. Both methods use the same pool, starts and budgets. Fifteen total queries is the original comparison. Fifty and 150 are extensions of the same runs. Before showing results, I want to define two outcomes. I measure the fraction of runs with at least one new match and the mean number of new matches. Both exclude the first five. I also checked the best absolute error from 1.5 electron volts at the original budget.

## Slide 3 · 2:00–3:40 · Model and candidate selection

I used elemental atom fractions to preserve composition ratios using the information available before measurement. For silicon dioxide, that is one third silicon and two thirds oxygen. I chose a Gaussian process because it gives predictions and uncertainty from a small set of measurements. It uses composition similarity, and its predictive standard deviation shows how widely a new measurement could vary under the model.

I fixed the kernel length scale at point three five. It controls how quickly the relationship weakens as compositions differ. With only five starting measurements, I kept it fixed and checked two alternatives. I also fixed the prior standard deviation at two electron volts and the observation-noise standard deviation at point two. These hyperparameters were set, with no fitting step.

The horizontal axis is band gap. The shaded area is the predicted probability of landing in the target window. I choose the largest area because any in-window candidate counts. Uncertainty can give a candidate with an off-target mean a chance. I used no separate exploration bonus, so the rule can repeatedly choose related candidates.

## Slide 4 · 3:40–4:30 · The original 15-query result

The left panel shows the chance of finding a new match. The right panel shows the average number found. Error bars give pointwise 95 percent bootstrap confidence intervals from resampling runs. After five shared measurements and ten new ones, Bayesian search found at least one match in 65 percent of runs. Random search did so in 38.5 percent.

Bayesian search found 1.935 new matches on average, compared with 0.480 for random. That is about 1.46 extra matches per run. The paired 95 percent interval was approximately 1.16 to 1.77 extra matches. This answers the original ten-extra-measurement question.

## Slide 5 · 4:30–5:20 · Sensitivity and best error

Both panels compare Bayesian minus random across three kernel length scales. On the left, positive means more new matches. Every interval is above zero. On the right, negative means the best candidate was closer to the center of the target window. At our reference setting, point three five, the interval crosses zero.

At fifteen queries, the evidence is clearer for finding more matches than for moving closer to the center. The three-model sensitivity check shown here applies to the original budget. The longer runs use only the reference setting.

## Slide 6 · 5:20–6:30 · What changes at 50 and 150 queries

Time runs from left to right as total measurements. The dotted lines mark 15 and 50 queries. Shading shows the pointwise 95 percent bootstrap intervals. The left panel is the fraction of runs with any new match. The right panel shows how many new matches a run finds on average.

At 50 queries, random found at least one in 97 percent of runs, versus 87 percent for Bayesian search. Yet Bayesian found about nine new matches per run, versus about three for random. At 150, random found at least one in all 200 runs, versus 96.5 percent for Bayesian. For the mean count, Bayesian found 26.15, versus 8.50 for random. These are two different decisions: getting at least one candidate, or building a larger shortlist.

## Slide 7 · 6:30–7:25 · One failed campaign

Here is campaign fourteen. The horizontal axis counts the additional queries. The vertical axis is band gap, and the gray band is the target window. Squares are random measurements. Circles are Bayesian measurements. Crosses and error bars show Bayesian predictions plus or minus one predictive standard deviation.

Random found a match on its first extra query. All ten Bayesian measurements were at or below half an electron volt, and nine were below the predicted mean. My explanation is that predictive standard deviations of about 0.8 to 1.5 electron volts were wide compared with the 0.4-electron-volt window. Even with low predicted means, the model assigned these candidates about a nine to eleven percent chance of a match. That explains how they stayed competitive under the selection rule in this run.

## Slide 8 · 7:25–8:15 · Families of misses

The horizontal axis counts how many of the 26 Bayesian runs with zero new matches by query 50 selected each composition shown. Five of those runs already had a match among the first five. The other 21 had no match even counting the start.

The first formula appeared in nineteen of the 26 runs. The logs show where the algorithm spent measurements. Whether these compositions drove the misses remains open.

## Slide 9 · 8:15–8:45 · Reproduction

The lines are the earlier mean counts. The open markers show the checkpoints in the 150-query replay. The results match through query 50 for both outcomes, with the same seed and fixed settings. The code bundle includes the environment, settings, README commands and checks that the policies access labels only through a query.

## Slide 10 · 8:45–9:35 · Conclusion and limitation

My expectation held for mean discovery count. At longer budgets, random search more often found at least one match. The intervals reflect changing starting orders within a fixed dataset. An observed 200 out of 200 is not a guarantee for new data. Composition fractions also omit crystal structure, so I would test an independent candidate pool before using these numbers to plan real experiments.

In this Matbench pool, Bayesian search found about one and a half more matches in ten extra measurements and kept finding more at longer budgets, where random more often found at least one.
