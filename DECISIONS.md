# Band-gap campaign decisions

| Choice | Alternative | Reason |
|---|---|---|
| Filter out Pb and Cd before querying | A second surrogate for constraint feasibility | The two element identities are known directly from the composition. Filtering costs no label query and both methods receive the same candidates. |
| Elemental atom fractions | Hand-picked chemistry descriptors | Fractions are obtainable from the course composition column alone and preserve proportions. They do not encode structure or similarities between different elements. |
| Gaussian process with a radial kernel | A point prediction or fitted kernel in every iteration | A predictive distribution is needed for the window probability. With just five starting labels, use fixed prior standard deviation 2.0 eV, observation-noise standard deviation 0.2 eV, and length scale 0.35. Compare 0.20 and 0.70 to test sensitivity. The posterior updates after each query. |
| Highest probability of falling inside 1.3–1.7 eV | Expected improvement of distance to 1.5 eV | The primary objective counts any in-window material as a success. The probability integrates over the predictive uncertainty. The rule does not explicitly reward information gain and can favor similar candidates. |
| Five random initial queries shared across methods | Stratified or larger initialization | A small common start reflects a limited existing measurement set and leaves the full ten extra queries for comparison. Paired starts prevent initial data quality from favoring a method. |
| Additional matches and best error at the total budget | First success alone | A lab might want several useful candidates. The best absolute-error curve also records progress before any match is found. |
