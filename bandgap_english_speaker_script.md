# English narration for the final presentation

Read this separately from the submitted slide PDF. Estimated delivery time is about 7–8 minutes with pauses at the figures. Read “eV” as “electron volts” and “Pb and Cd” as “lead and cadmium.”

## Slide 1 — Screening question

Suppose we have already measured five materials, but we only have enough time to measure ten more. Every measurement uses one of those ten slots. My question is how many more materials between 1.3 and 1.7 electron volts, if any, Bayesian optimization can find in those ten measurements compared with random search. I expected an advantage because related compositions might provide information about one another.

The bars show how I built the candidate pool. The oracle is the Matbench Experimental Band Gap dataset from the course, accessed through Matminer. It contains 4,604 compositions and experimental band gaps. I used the composition to remove candidates containing lead or cadmium, leaving 4,178. Of those, 241 are in the target window. The last count is for analysis. The policies are not given that list.

## Slide 2 — A fair comparison at the same budget

Each query reveals one experimental band gap from the table and costs one unit of the budget. All other measurements stay hidden from the search policy. This lets us compare decision strategies without carrying out new experiments.

The two bars show the same budget. The first five candidates are randomly chosen, with the same candidates and order for both methods in each run. Five represents a small set of results a lab might already have. Sharing those results prevents one method from benefiting from a better start. Each method then selects ten more candidates, for fifteen total queries. Random search draws from the same remaining pool, without replacement.

I repeated the comparison 200 times. A random number generator with seed forty-two created the paired starting orders, which were reused for every model setting. Before looking at the results, I defined the primary outcome as the number of new matches in ten additional queries. I also measured the proportion of runs that found at least one new match and the best absolute error from 1.5 electron volts. The first two measures exclude initial matches. The best-error curve includes the initial measurements.

## Slide 3 — How Bayesian search chooses

I represented each composition as elemental atom fractions. This uses only the composition column and keeps information about the relative amounts of the elements. A Gaussian process links nearby compositions and returns a predictive mean and a predictive standard deviation. The standard deviation describes uncertainty about the band gap we would observe for a candidate.

I fixed the prior standard deviation at two electron volts, the observation-noise standard deviation at point two electron volts, and the reference kernel length scale at point three five. I chose fixed settings because each run starts with only five labels. The model updates its predictions after each measurement. I tested two alternative length scales to check sensitivity.

The two curves are illustrative predictive distributions. The horizontal axis is the predicted band gap. The shaded area under each curve is the probability of being inside our window. I chose the candidate with the largest shaded probability because any sample inside the window qualifies. The uncertainty can give a candidate a chance even when its predicted mean is outside the window. The rule has no separate exploration bonus, so it can keep choosing similar compositions.

## Slide 4 — Probability of finding a new match

The horizontal axis counts all queries, including the five shared starting measurements. The vertical axis shows the fraction of runs that have found at least one new match. Both curves start at zero after the fifth query because I am counting new discoveries from that point. The shaded bands are pointwise ninety-five percent bootstrap intervals across paired runs.

At fifteen total queries, or ten additional measurements, the reference Bayesian method had found at least one new match in sixty-five percent of runs. Random search had found one in thirty-eight point five percent. The paired difference was twenty-six point five percentage points, with a ninety-five percent interval from seventeen to thirty-six percentage points.

## Slide 5 — Number of matches

This graph keeps the same horizontal axis. The vertical axis now shows the mean number of new matches. After ten additional queries, random search found about zero point four eight per run, and Bayesian search found about one point nine four. The difference was about one point four six more matches per run. The paired confidence interval was approximately one point sixteen to one point seven seven more matches. The intervals reflect changes across starting orders in this pool. The theoretical random expectation, averaged over random starts, is about zero point five eight. The reported difference uses the 200 paired runs.

## Slide 6 — Best-so-far error

The vertical axis now shows the mean smallest absolute difference from the target of 1.5 electron volts, so lower is better. As we measure more candidates, each run can only improve or keep its best result. At the full budget, the averages were about zero point two six electron volts for random search and zero point two two for the reference Bayesian search. The paired interval for this difference includes zero. The evidence is clearer for finding more in-window candidates than for getting closer to the exact center of the window.

## Slide 7 — When Bayesian search failed

This is campaign fourteen, the first paired run where random search found a new match and the reference Bayesian search found none. The horizontal axis is the additional query number. The vertical axis is band gap, and the gray region is the qualifying window. Random search reached its lower boundary on the first additional query. Bayesian search returned ten measured gaps at or below half an electron volt.

The crosses are the Bayesian predicted means. The error bars extend one predictive standard deviation in each direction. Although all the means were below the window, the upper bars reached into or beyond it. The model therefore assigned some probability to a match. Seven of the ten Bayesian picks contained bismuth. Here, the rule kept returning to a similar low-gap set. Other runs could fail for different reasons.

## Slide 8 — Sensitivity

The horizontal axis shows the three kernel length scales. The vertical axis is the Bayesian mean minus the random mean for new matches. Each interval stays above zero, so the advantage in match count persisted across the three settings tested. Its size changed with the length scale.

## Slide 9 — Conclusion

My expectation held for the main question. A limitation is that the same fixed pool is reused in all two hundred runs, so the uncertainty describes starting-order variation within that pool. Atomic fractions also omit crystal structure. I would validate the method on a separate pool before applying these figures to a new campaign.

For this lead- and cadmium-free Matbench pool, Bayesian optimization found about one and a half more target-band-gap candidates than random search in ten additional queries.
