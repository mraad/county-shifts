# County Shifts · Discovery synopsis

**Use the Kalman filter for a single rate forecast. Use the path model to describe uncertainty. Show regional warnings beside the local evidence.** The research did not justify making the spatial adjustment the default.

Two counties in the original file went from 4.7% unemployment in March 2020 to 13.5% in April. By December their rates differed by 7.4 percentage points. The study selected that pair after observing the gap. It excluded both from the main forecast comparisons.

<img src="docs/findings.png" width="740" alt="Local probability forecasts had a small advantage. Detection rates converged at a common false-alert rate.">

## What the experiments found

| Question | Evidence | Decision |
|---|---|---|
| Which model gave the closest point forecast? | Kalman had the smallest average absolute error in the [original comparison](VALIDATION.md#forecast-results) and the [17 later months](VALIDATION.md#later-months). | Keep the unadjusted Kalman estimate visible. |
| Does the order of errors matter? | The path model gave more density to observed outcomes on average than the independent detector. The gain appeared in all 49 state codes in the original comparison. | Retain the variance-preserving model for probability forecasts. The gain does not establish detection accuracy. |
| Can the detector separate a spike from a lasting shift? | In [controlled tests](VALIDATION.md#controlled-experiment) the path model gave fewer lingering spike alerts but caught slightly fewer six-month steps. | Treat a break as evidence of changed errors. It gives no duration or economic cause. |
| Do nearby counties share errors? | Median monthly Moran’s I was 0.381 for Kalman errors. Local Moran identified a high-error cluster around Queens in May 2020. Neither example passed the local screen in April. | Use [local maps](VALIDATION.md#where-did-forecast-errors-cluster) for context. Gi* trends are descriptive. Formal emerging hot spot categories remain untested. |
| Can neighbors fill a missing observation? | Experimental kriging reduced error relative to the neighbor mean. Its 90% intervals covered 89.8% for withheld counties and 82.9% for withheld states. | Use [same-month interpolation](VALIDATION.md#can-other-counties-help-estimate-a-missing-error) with caution across large gaps. |
| Can nearby changes predict the next rate? | The original spatial regression and regional Kalman factor increased absolute error. Shuffled alerts nearly matched real neighbors in the original lagged trial. Later, local priors beat national priors on log density in 16 of 17 months. The mean gain was 0.00217. | The advantage was small and depended on the metric. Keep the [regional models](VALIDATION.md#regional-comparisons) experimental. |
| Should a nearby warning trigger a local alert? | At equal stopped-wave false-alert rates, local priors gained 0.90 percentage points on arriving waves and lost 5.40 points on isolated changes. Local confirmation reduced the loss to 1.65 points. | Keep the fixed detector. Evaluate isolated events and propagating events separately. |

## Limits

The later test used 3,071 targets and 52,207 observations. It combined historical data releases. Eight former Connecticut county IDs could not be matched. Real change dates are unknown. Only the simulations have known event times. The matched comparison used evaluation data to align false-alert rates. The [independent calibration](VALIDATION.md#confirming-a-regional-warning) also found little separation.

[Run the project](README.md) · [Model equations](PLAN.md) · [Research decisions](PROCESS.md) · [Full evidence](VALIDATION.md)
