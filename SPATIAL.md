# County Shifts research log · 2026-12-13

> This log records the spatial pilot before the temporal implementation. See [the current guide](README.md) for the completed temporal work.

## Idea retained

The [original proposal](SYNOPSIS.md) asks whether the order of equally variable forecast surprises helps distinguish a spike from a durable shift. Add a second question. **When a county changes course, is it moving with its region or breaking away from it?** A local exception can be just as interesting as a regional wave. Keep both visible.

## What the two examples reveal

The same [source project](https://github.com/google-research/population-dynamics/blob/67b3f44a5b56cab39f7fa4e84f99c672440ac1e4/README.md) includes [county polygons](https://github.com/google-research/population-dynamics/blob/67b3f44a5b56cab39f7fa4e84f99c672440ac1e4/data/county.geojson). All 3,081 series matched by place ID. I calculated unweighted means for the six closest other county centroids.

| 2020 unemployment rate | March | April | May | June |
|---|---:|---:|---:|---:|
| 18053 | 4.70% | 13.50% | 10.70% | 8.80% |
| Its neighbors | 4.88% | 19.88% | 15.48% | 10.93% |
| 36081 | 4.70% | 13.50% | 23.20% | 18.20% |
| Its neighbors | 5.15% | 13.32% | 18.98% | 15.73% |

In April, 18053 was 6.38 points below its neighbors. County 36081 was almost exactly at its neighborhood mean. In May, the first neighborhood improved while the second worsened. A rule that equated worse April conditions nearby with slower recovery would have ranked these examples backwards. The direction of regional change is worth tracking alongside the level. This pair was selected with hindsight.

## Pilot completed

I tried matching shared polygon edges exactly. That produced 4,054 pairs and 336 isolated counties, including 18053. I discarded that graph. For this replay I ranked planar longitude/latitude polygon centroids by spherical distance. Each row of W averages the nearest k other counties. Links can cross state lines and water, and need not be reciprocal. These are approximate neighborhoods. Commuting ties could be a better economic definition.

I fit a pooled linear regression on April 1991–December 2014 targets. Each forecast predicts next month's year-over-year rate difference from the last three such differences. Adding back the known year-ago rate gives the rate forecast with identical errors. Extra predictors use only the latest available month. State means include the focal county. Every county-month counts equally.

| Inputs | MAE 2015–Apr 2024 | MAE 2015–19 | Median monthly Moran’s I |
|---|---:|---:|---:|
| County history | 0.50862 | 0.27924 | 0.338 |
| + 4 neighbors | 0.51746 | 0.27897 | 0.330 |
| + 6 neighbors | 0.51949 | 0.27905 | 0.329 |
| + 8 neighbors | 0.52107 | 0.27923 | 0.329 |
| + state | 0.52902 | 0.28045 | 0.329 |
| + state and 6 neighbors | 0.52883 | 0.28008 | 0.330 |

Mean absolute errors are percentage points. For every row, I used the same six-neighbor graph to compute [global Moran’s I](https://pysal.org/esda/dev/generated/esda.Moran.html) each month on centered forecast errors e, using `eᵀWe / eᵀe`. The median covers all 112 test months. This describes simultaneous clustering. It does not establish lead time, statistical significance or transmission between counties.

**Decision.** Six neighbors increased overall error by about 2.1%. The small pre-2020 improvement was under 0.1%. Keep neighbor information out of the default forecast for now. This tests a simple regression only. The Kalman filter, path likelihood and change-point detector have yet to be fitted.

## How to integrate spatial statistics

1. **Interpret alerts first.** Save each county’s standardized one-step Kalman surprise before updating. Plot its six-month path beside the neighbor mean and mark the Bayesian detector’s recent-break probability. Compute [local Moran’s I](https://pysal.org/esda/v2.9.0/source/generated/esda.Moran_Local.html) on each month’s centered surprises. High–high and low–low flag coherent regions. High–low and low–high identify local exceptions. Use conditional permutations and control false discoveries across counties each month before labeling clusters significant. Show raw quadrants separately. Repeat after removing state effects to check sensitivity.
2. **Test whether the regional path leads.** Keep the original variance-preserving likelihood. Compare the county-only path with a model where the prior probability of a break depends on last month's neighboring break probabilities. Try `logit(hᵢ,t) = α + β Σⱼ Wᵢⱼ pⱼ,t−1`, where p comes from a frozen county-only detector. Setting β to zero restores the baseline. Use this as a predictive heuristic. Avoid feeding spatially adjusted probabilities back into the same graph, which could amplify one false alarm.
3. **Separate shared noise from shared breaks.** If residual clustering persists, test a regional latent factor in the Kalman model before changing the hazard. Standardize each county's remaining surprise by its own predictive uncertainty. Averaging correlated surprises changes their variance, so substituting a neighborhood average directly into the original path formula would lose its variance guarantee.

## What would change the decision?

Simulate isolated spikes, simultaneous regional steps and changes spreading one county per month. Compare county-only, regional-factor and lagged-hazard variants separately. Include a shuffled-neighbor placebo. Hold out whole regions and use rolling time splits, with no tuning on the illustrative pair. This pilot has already exposed the 2015–2024 results, so treat that period as exploratory. Require shorter detection delay at matched false-alarm rates without losing isolated events or worsening probability calibration. If only simultaneous clustering persists, keep the map and the county-only detector.

## Reproduce

Run `python3 spatial.py` here with NumPy and Shapely installed. I used NumPy 2.5.3 and Shapely 2.1.2 from the existing local environment. Compare with [results.txt](results.txt), which also records neighbor IDs and root mean squared errors. The script reads both original files in place.

## Regional patterns and local exceptions

Research note · 2026-12-13

**Try Emerging Hot Spot Analysis first.** We have complete monthly observations and geographically clustered errors. The immediate question is whether those clusters persist or change direction. Empirical Bayesian kriging (EBK) becomes useful if we want to estimate how unusual a county is relative to its surroundings, or recover a missing observation.

### Is a regional pattern taking shape?

Build a space-time cube with one location per county polygon and one time step per month. Start with the pilot's signed forecast errors, then repeat with standardized one-step Kalman innovations when available. Positive means unemployment was higher than predicted. A chronically high unemployment rate can still produce a cold spot if it repeatedly comes in below expectations.

[Emerging Hot Spot Analysis](https://pro.arcgis.com/en/pro-app/3.6/tool-reference/space-time-pattern-mining/learnmoreemerging.htm) uses space-time Getis–Ord Gi* to find concentrations of high or low values and a Mann–Kendall test to assess trends in the Gi* scores. Its categories describe the history of local clustering. A county change point answers a different question about when that county's own behavior shifted.

Start with the six nearest counties and one preceding month using the [tool's neighborhood settings](https://pro.arcgis.com/en/pro-app/3.6/tool-reference/space-time-pattern-mining/emerginghotspots.htm). Compare four and eight neighbors and a longer time window. Gi* includes the focal location, unlike the pilot's neighbor-only average. Keep local Moran's I alongside it to identify counties moving against their region.

| County detector | Regional context | Interpretation to investigate |
|---|---|---|
| Recent upward break | New or intensifying hot spot | Possible regional deterioration |
| Recent upward break | No hot spot, local high–low outlier | Possible isolated disruption |
| No recent break | Persistent hot spot | Repeated regional underprediction or a missing shared factor |
| Recent downward break | Diminishing hot spot | Possible early local recovery |

A break probability has no direction. Estimate direction from the change in fitted level. For the original pair, ask whether the neighborhoods of 18053 and 36081 had distinguishable patterns **by April 2020**, then update through May. A classification calculated through 2024 would leak the recovery into the answer. Compare fixed trailing windows of 36 and 60 months because a “new” pattern depends on the history examined.

### How surprising is this county given the region?

[Empirical Bayesian kriging](https://pro.arcgis.com/en/pro-app/3.6/help/analysis/geostatistical-analyst/what-is-empirical-bayesian-kriging-.htm) uses simulated semivariograms to account for uncertainty in how spatial dependence varies with distance. Its role here would be same-month spatial prediction.

1. Hide the focal county before fitting. Use other counties' signed innovations to predict its regional expectation and prediction interval. Compare against zero, the six-neighbor mean and a polygon-based spatial model.
2. Show the observed innovation beside the predicted interval. A large surprise inside that interval may be consistent with a regional shock. A value far outside it warrants a closer look. Retain the original series so regional shocks remain visible.
3. Test isolated omissions and contiguous withheld regions. Score absolute error and 90% interval coverage by county area. County rates represent areas, and a centroid is an approximation. Avoid interpreting an interpolated surface as within-county unemployment.

Subtracting an EBK estimate changes variance and serial dependence. Before passing regional residuals into the path model, calibrate their scale on held-out training predictions and recheck autocorrelation. Simply adding Kalman and EBK variances assumes an error structure we have yet to establish.

### Decision for the next experiment

Keep both methods diagnostic initially. A useful first output is a paired county timeline showing the raw surprise, regional interval, change probability and hot/cold classification. Build the hot spot and EBK layers independently from the same unsmoothed inputs. Running Gi* on a kriged surface could mistake smoothing for evidence of clustering.

For a forecasting trial, use only regional information available by the prior month. Compare each addition separately with the county-only detector on simulated isolated shocks, simultaneous shocks and traveling waves. Measure delay at equal false-alarm rates and count missed local exceptions. Neither a spreading map nor an earlier neighboring alert establishes causation.

**Status.** Design note only. Neither analysis has been run. The numerical results above remain those of the original regression pilot.
