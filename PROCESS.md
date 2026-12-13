# County Shifts research record

## Sequence of decisions

1. [Original proposal](SYNOPSIS.md). Two counties had the same April jump. Their recoveries differed. The pair was selected after seeing the outcomes.
2. [Spatial pilot](SPATIAL.md). The regression errors clustered. A six-neighbor predictor increased absolute error by about 2.1%. This motivated a test of timing.
3. [Temporal implementation](PLAN.md). The Kalman filter supplies standardized errors. The independent and path detectors use the same input. The controlled spike and step experiment showed a trade-off between lingering alerts and missed steps.
4. [Panel validation](VALIDATION.md). The path model improved log density. Kalman had the lowest absolute error. Local Moran and Gi* described concurrent clusters. Interpolation helped recover a missing observation when nearby observations were available.
5. Lagged regional experiment. Can an earlier cluster of alerts improve a forecast before the next observation arrives?

## Design recorded before the lagged run

Use the existing panel. This is exploratory because previous runs used the same dates. Freeze the model settings. Exclude the two original examples from scoring. Start the regional adjustment in February 2015. Score through April 2024. Report the effect of removing 2020 from scoring.

Use the six nearest other counties. Form the mean of their unmodified path detector probabilities from the previous month. Increase the log odds of a new segment by twice the difference between this mean and the baseline three-month break probability. The coefficient 2 is a trial setting. Use the same rule with a fixed shuffled graph and a national average excluding the target county. Each variant maintains its own run-length history. No variant feeds adjusted alerts back to its neighbors.

The primary comparison uses mean log density against the fixed path detector. Check the paired difference against shuffled and national controls. Use the existing state and year block bootstrap. Check absolute error separately. Do not infer event detection quality from forecast scores. Test detection on simulated events with known start dates.

### Detection design

Use standardized innovations directly. Each county starts with independent standard normal noise. Add 1.5 standard deviations to six consecutive target errors. Compare isolated shifts, simultaneous shifts, and a wave in which two neighbors start each month during the three months before the target shift. Include a case where the wave stops outside the target. Use the same random noise for each scenario. Calibrate a separate 5% monthly alarm threshold for each detector on quiet trials. Count premature alerts and missed shifts. Report mean delay only for detected events.

### Separate test of the regional error

The local prior gave nearly the same full-period score as the shuffled and national priors. Test a different mechanism. Use the mean signed error in the six other counties as a noisy observation of a regional factor. Estimate its variance from concurrent target and neighbor products on 2007–2014 errors. Estimate persistence from the lagged product. Freeze the parameters before scoring 2015–2024. Compare the original Kalman forecast, a regional correction and the identical correction using shuffled neighbors. Use absolute error as the primary measure. No change detector enters this test.

## Initial decision

Keep the original point forecast and detector. The regional adjustment produced a small gain over the shuffled control. Its block interval included zero. A moving wave also produced false alerts in counties that stayed stable. These results motivated the matched false-alert test below. See [the comparisons](VALIDATION.md#regional-comparisons).

## Audit follow-up · 2026-12-13

Before scoring the extension, freeze the existing model settings. Use consecutive monthly BLS observations from May 2024 through September 2025, subject to coverage. Stop before the October 2025 gap. Use counties with complete records. Report exclusions and the effect of any geography changes. Compare fixed, local, shuffled and national priors by mean log density and absolute error. Leave the original data unchanged. Check sensitivity to the transition by excluding the first three new months from scoring. The newer observations are a historical holdout. They are not a prospective deployment.

For local confirmation use the previous month's absolute target error. Permit an increase in the regional prior only if that error reached one standard deviation. Keep downward adjustments. Compare fixed, regional and confirmed variants at a common 10% six-month false-alert target for stopped waves. Choose thresholds on separate stopped-wave trials. Report evaluation false alerts, missed shifts and conditional delays. Also compare sensitivity at the exact same empirical stopped-wave rate as a descriptive check.

### Checks 6 and 8 complete

Both regional experiments now call `geography.shuffled_neighbors` with seed 137. Both reports matched their recorded text exactly. The pilot now calls `replay.read_series`. Its reconstructed polygon IDs and regression results reproduced `results.txt`.

### Check 9 complete

Wave trials reuse two target traces and three neighbor histories across the five scenarios. The original case order and random draws remain unchanged. The default simulation reproduced `docs/waves.txt` exactly. The optional confirmation method runs separately.

### Check 11 complete

The [confirmation trial](docs/confirmation.txt) uses seeds 271 and 272. A local error in the previous month gave little additional discrimination when all methods faced the same stopped-wave false-alert rate. Keep regional scores as context. Publish both the independently calibrated results and the matched-rate comparison. The latter uses evaluation outcomes to set thresholds and cannot establish operational performance.

### Check 10 complete

The [17-month holdout](docs/holdout.txt) used a fixed common geography of 3,073 counties. Rebuilding the neighbor graph excluded eight historical Connecticut IDs. Excluding the original two examples left 3,071 targets. Local alerts improved mean log density over the national control in 16 months. The improvement was small. Kalman alone still minimized mean absolute error. We retained the original defaults.

### Check 12 complete

The [guide](README.md) contains commands. The [reference](PLAN.md) defines the equations. [Validation](VALIDATION.md) records results, controls and limitations. This file records decisions. The original proposal and spatial notes remain dated evidence of the early reasoning.

The review reproduced the original panel in a temporary directory. All 17 saved arrays matched, including metadata. Both example CSVs, the example scores, spatial pilot, controlled experiment, validation, factor, kriging, regional, diagnostic and original wave reports matched the recorded outputs. The extended comparison reproduced after the original panel and holdout began sharing the same replay function.

The [discovery synopsis](FINDINGS.md), [blog article](BLOG.md) and [LinkedIn post](LINKEDIN.md) distinguish historical forecasts from simulations. The [comparison figure](docs/findings.png) accompanies both posts.
