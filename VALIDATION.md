# Forecast and detection results

[Run the experiments](README.md#repeat-the-analysis) · [Read the decisions](PROCESS.md) · [Review the methods](PLAN.md)

## Original pair

The program estimates filter parameters from 1990 through 2006. It updates the detector from 2007 through 2014 without tuning the parameters. It scores 112 monthly forecasts from January 2015 through April 2024.

| County | Model | Mean absolute error, percentage points | Mean log density | 90% interval coverage |
|---|---|---:|---:|---:|
| 18053 | Kalman | 0.420 | −2.053 | 94.6% |
| 18053 | Independent | 0.462 | −1.397 | 96.4% |
| 18053 | Path | 0.462 | −1.364 | 92.9% |
| 36081 | Kalman | 0.521 | −15.228 | 75.0% |
| 36081 | Independent | 0.501 | −5.422 | 83.9% |
| 36081 | Path | 0.527 | −4.855 | 85.7% |

The path model had the highest mean log density for both counties. Other models had smaller absolute errors. When the score excludes 2020, the independent detector has a higher log density than the path model for 36081. See the [complete scores](docs/scores.txt).

The original study selected this pair after observing the December gap. These results cannot establish performance for other counties. The rate file contains historical values. It does not show what data were available on each publication date.

## Controlled experiment

The [experiment](experiment.py) uses the training noise estimates and monthly offsets from 18053. It simulates a random walk with 60 months of history. Each trial then uses the same noise for three cases. The first case has no event. The second adds a one-month spike. The third adds a six-month step. Both events add three forecast standard deviations to the observed rate.

The program uses 200 calibration trials to set each detector's threshold at the 95th percentile of unchanged monthly scores. It uses 500 separate trials for evaluation. Delay starts at zero in the first event month.

| Detector | Threshold | False alarms per unchanged month | Alert three months after spike | Step detected within six months | Mean delay for detected steps |
|---|---:|---:|---:|---:|---:|
| Independent | 0.1388 | 5.27% | 49.0% | 82.0% | 0.33 months |
| Path | 0.1556 | 5.17% | 45.2% | 81.4% | 0.35 months |

[Recorded output](docs/experiment.txt) uses fixed random seeds. Both detectors often flag the return from a spike. The path model reduced these alerts in this run. It also detected slightly fewer steps. The differences are small. The experiment does not establish a winner. Do not use these thresholds as operational limits.

## Forecast results

The original filter settings stayed fixed. The replay covers 3,081 counties and 112 months from January 2015 through April 2024. The comparison excludes the two original examples. It gives equal weight to each of the remaining 344,848 county-month observations. The earlier regression pilot used this period. This is a retrospective test.

| Model | Mean absolute error in percentage points | Mean log density | 90% interval coverage |
|---|---:|---:|---:|
| Kalman | 0.51168 | −3.47952 | 87.9% |
| Independent | 0.53998 | −2.11457 | 89.6% |
| Path | 0.53813 | −2.06119 | 89.1% |

The path model improved mean log density over the independent model in all 49 state codes. Its average gain was 0.0534. The 95% block interval was 0.0299 to 0.0935. The gain remained positive at 0.0372 when the score excluded 2020.

The path model reduced absolute error by 0.00185 points compared with the independent model. The interval for path minus independent was −0.0112 to +0.0115. The data support either direction. Kalman had the smallest absolute error in each of three groups defined by the January 2015 forecast standard deviation.

The [validation script](validation.py) draws 2,000 paired bootstrap samples. Each sample resamples state codes and calendar years independently with replacement. It retains all county-month records in each selected block. Only ten calendar years are available. The last year has four months. Shared shocks across states limit the precision of these intervals. See the [full comparison](docs/validation.txt).

## Where did forecast errors cluster?

<img src="docs/clusters.png" width="720" alt="County centroid maps for April and May 2020. High standardized errors cluster in the Northeast and parts of the Midwest.">

Each dot represents one county. Red indicates that the sum of standardized errors in the neighborhood was higher than expected relative to the national reference. Blue indicates a lower sum. A blue county can still have a positive forecast error. The color scale stops at ±4.

[Local Moran’s I](https://pysal.org/esda/v2.9.0/source/generated/esda.Moran_Local.html) compares each county with its six nearest other county centroids each month. The first letter of the quadrant describes the county. The second describes its neighbors. H means above the monthly mean. L means below it. A dash indicates a tie. The statistic uses sample variance. Its sum divided by the county count minus one gives global Moran’s I.

The test draws 9,999 candidate neighborhoods each month. It removes duplicate members and draws that include the focal county. It doubles the smaller conditional tail probability with a one-count correction. The program applies the Benjamini–Hochberg procedure at 5% across counties each month. Use the `fdr05` field to screen the quadrants. Spatial dependence and repeated monthly tests limit inference.

The median monthly global statistic was 0.381 for Kalman errors. The earlier 0.338 result used a different regression. In May 2020, county 36081 belonged to a high–high cluster that passed the screen. County 18053 had a low–low pattern that did not pass. Neither passed in April. This example gives no advance warning in April. See the [monthly examples](docs/diagnostics.txt).

### Hot spot trends

The [diagnostic script](diagnostics.py) calculates [Getis–Ord Gi*](https://pro.arcgis.com/en/pro-app/3.5/tool-reference/spatial-statistics/h-how-hot-spot-analysis-getis-ord-gi-spatial-stati.htm) for the county and six neighbors over the current and previous months. The reference set contains all counties in those two months. The first month has no score. After 36 scores, `tau36` reports the fraction of increasing time pairs minus the fraction of decreasing pairs. A positive value indicates an upward trend in Gi*.

These are descriptive components of [Emerging Hot Spot Analysis](https://pro.arcgis.com/en/pro-app/3.6/tool-reference/space-time-pattern-mining/learnmoreemerging.htm). Overlapping windows share observations. The code does not assign official trend significance or emerging hot spot categories.

## Can other counties help estimate a missing error?

The [kriging experiment](kriging.py) withholds one county or all counties in its state. It estimates the missing standardized Kalman error from other counties in the **same month**. It uses all 3,081 counties. The target county's earlier observations remain available to its Kalman filter.

| Withheld area | Predict zero, MAE | Six-neighbor mean, MAE | Kriging MAE | Kriging 90% coverage |
|---|---:|---:|---:|---:|
| One county | 0.9886 | 0.6060 | 0.5941 | 89.8% |
| One state | 0.9886 | 0.8559 | 0.8101 | 82.9% |

The errors in this table use standardized units. They cannot be compared directly with the rate errors above. The estimate is less reliable across a large gap. Avoid using these intervals for state-wide gaps without recalibration. See the [complete results](docs/kriging.txt).

The experimental model assumes a zero mean. It estimates a local variance from the mean squared error of the 12 nearest available counties. It uses exponential covariance functions with distance scales of 25, 100 and 400 km. It assigns 30% of the variance to independent noise. Each scale starts with equal probability. The neighbor likelihood determines the final weights. The program averages the three conditional predictions and calculates coverage from the mixture distribution.

This is a finite empirical Bayes model for simple kriging. It uses county centroids and straight chord distances on a sphere. It does not simulate local semivariograms as [ArcGIS empirical Bayesian kriging](https://pro.arcgis.com/en/pro-app/3.6/help/analysis/geostatistical-analyst/what-is-empirical-bayesian-kriging-.htm) does. A centroid cannot represent all locations inside a large county.

## Regional comparisons

### Forecast density

The [lagged prior replay](regional.py) uses 3,079 target counties and 111 months. Each variant starts from the same January 2015 posterior. It then updates its own history.

See the [regional prior equation](PLAN.md#regional-prior).

The national control uses all other counties. The shuffled graph reassigns the county labels once with seed 137. This preserves graph structure and removes geographic meaning. The three controls and the local model use the same standardized Kalman errors.

| Prior | Mean log density | Absolute error in percentage points |
|---|---:|---:|
| Fixed | −2.07300 | 0.53900 |
| Six nearby counties | −2.05348 | 0.52999 |
| Six shuffled counties | −2.05364 | 0.53060 |
| National | −2.05365 | 0.53070 |

Higher log density is better. The local gain over the fixed model was 0.01952. Its gain over the national control was only 0.00017. The 95% state and year block interval for the latter was −0.00165 to +0.00143. The full-period data do not isolate a geographic advantage.

Excluding 2020 from scoring gave a small local gain over the national control of 0.00075, with an interval of +0.00027 to +0.00176. The detectors still processed 2020. This sensitivity check uses the same historical series. See the [recorded scores and intervals](docs/regional.txt).

### Detection with known event times

<img src="docs/waves.png" width="690" alt="Local alerts increase detections when a wave reaches the target. They also increase false alerts when the wave stops outside it.">

The [simulation](waves.py) uses 36 initial months, three lead months and six scoring months. The input is a standardized error. A sustained change in this input differs from a step in the observed unemployment rate. Calibration uses 250 quiet trials with seed 137. Evaluation uses 1,000 new paired trials with seed 138. Both detectors see the same target history. The local detector only receives lagged neighbor probabilities.

| Scenario | Fixed detector | Local detector | Meaning of an alert |
|---|---:|---:|---|
| Isolated change | 69.1% | 69.1% | Detection |
| Simultaneous change | 69.1% | 74.5% | Detection |
| Wave reaches target | 69.1% | 75.1% | Detection |
| Quiet | 16.7% | 17.0% | False alert |
| Wave stops outside target | 16.7% | 22.6% | False alert |

Each percentage counts trials with at least one alert in six months. In quiet trials the two monthly false-alert rates were 4.12% and 4.22%. For waves that reached the target, average delay among detected trials fell from 1.37 to 1.27 months. The detectors identified different subsets of trials. Alerts in the three lead months occurred in 10.6% and 11.2% of wave trials. See the [complete trial results](docs/waves.txt).

For every 1,000 simulated waves that reached the target, the local model detected 60 additional events. For every 1,000 that stopped, it gave 59 additional false alerts. Actual event frequencies and costs are unknown. This experiment cannot identify economic transmission.

### Regional Kalman factor

The [factor experiment](factor.py) assumes that a county error and the six-neighbor average share a latent component. Both loadings equal one. The factor follows a first-order autoregression. The fitted variance was 0.541, measurement noise variance was 0.042 and persistence was 0.339. Each forecast uses the previous posterior multiplied by persistence. Only after that forecast does the filter receive the current neighbor mean.

The matched January 2015–April 2024 comparison gave a mean absolute error of 0.51168 for Kalman alone, 0.51373 with the regional factor and 0.52144 with the shuffled factor. The local increase over the original model was 0.00204 points. Its 95% block interval was −0.00687 to +0.01218. Keep the original forecast. See the [factor results](docs/factor.txt).

## Later months

The [holdout script](holdout.py) appends 17 months from the [BLS county file](https://downloadt.bls.gov/pub/time.series/la/la.data.64.County) to the original series in memory. It selects monthly, unadjusted unemployment rates by county ID (LAUCN, measure 03). It skips annual averages and requires all 17 rates. The [recorded report](docs/holdout.txt) identifies the exact download by SHA-256.

- The original file ends in April 2024. Scoring runs from May 2024 through September 2025. The file marks October 2025 as missing. [BLS explains the interruption](https://www.bls.gov/osmr/research-papers/2026/st260040.htm).
- [BLS replaced eight Connecticut counties with nine planning regions](https://www.bls.gov/lau/geography-and-data-changes-in-2025.htm). The eight historical IDs have no direct match. There is no imputation. The script rebuilds the six-neighbor graph and shuffled control on the 3,073 common IDs for the full replay.
- The original pair remains available to neighbors. Excluding the pair from scoring gives 3,071 targets and 52,207 county-month observations. Each observation has equal weight.
- Each forecast uses prior observations only. These months were outside the original study. The two files can contain different revisions. This is a historical holdout. It cannot recreate publication-day inputs.

| Model | Mean log density, higher is better | Mean absolute error, percentage points |
|---|---:|---:|
| Kalman | −0.920492 | 0.449476 |
| Independent | −0.913093 | 0.466405 |
| Path with fixed prior | −0.891846 | 0.457758 |
| Path with local prior | −0.889825 | 0.457547 |
| Path with shuffled prior | −0.892056 | 0.458027 |
| Path with national prior | −0.891992 | 0.457975 |

The local prior improved mean log density by 0.00217 over the national control. It led in 16 months. September 2025 was the exception. The local prior also led the shuffled control in 16 months and the fixed prior in 14. Removing May through July 2024 from scoring left a gain of 0.00231 over the national control. All models still processed those months.

The results show a small advantage for the local probability model during this period. The 17 monthly comparisons share information over time. They are not independent replications. The geographic controls use a single permutation and centroid distances. The trial gives no evidence of causal transmission.

## Confirming a regional warning

The [confirmation trial](confirmation.py) uses the same five scenarios as the first wave experiment. The confirmed method permits an increase in the break prior only when the previous local error was at least one standard deviation in magnitude. The current observation cannot influence its own prior.

**Independent calibration.** Use seed 271 for 1,000 stopped waves. Set each threshold to the 90th percentile of the largest score during the six-month window. Use seed 272 for 2,000 new paired trials per scenario. This targets a 10% chance of any false alert in a stopped wave. The original experiment targeted a 5% monthly rate during quiet periods. Those measures are different.

| Method | Stopped waves with a false alert | Arriving waves detected | Arriving waves missed | Mean delay for detections, months |
|---|---:|---:|---:|---:|
| Fixed | 11.30% | 57.95% | 42.05% | 1.403 |
| Local | 10.75% | 57.35% | 42.65% | 1.341 |
| Confirmed | 11.55% | 58.45% | 41.55% | 1.393 |

**Matched comparison.** Recalculate each threshold on the evaluation set so that every method flags exactly 200 of 2,000 stopped waves. This describes the trade-off. It does not give an independent performance estimate.

| Method | Arriving waves detected | Missed | Delay, months | Isolated changes detected |
|---|---:|---:|---:|---:|
| Fixed | 54.75% | 45.25% | 1.420 | 54.75% |
| Local | 55.65% | 44.35% | 1.349 | 49.35% |
| Confirmed | 55.50% | 44.50% | 1.395 | 53.10% |

At this matched rate the local method found 18 additional arriving waves and missed 108 additional isolated changes per 2,000 trials of each type, compared with fixed. Confirmation recovered 75 of those detections **on net**. The scenarios have different observation paths. Deployment frequencies and costs are unknown. See [all scores](docs/confirmation.txt).

<img src="docs/findings.png" width="740" alt="Local priors beat national priors in 16 of 17 months. At a matched false-alert rate all three detectors found about 55 percent of simulated waves.">
