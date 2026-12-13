# County Shifts

> Historical proposal. See the [discovery synopsis](FINDINGS.md) for the results.

**Can the order of monthly forecast errors help distinguish a temporary unemployment spike from a lasting shift?**

Two counties in the local data went from 4.7% unemployment in March 2020 to 13.5% in April. By December they were 7.4 percentage points apart. How soon could an online model have told their recoveries apart?

| County ID | March | April | May | June | December |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18053 | 4.7% | 13.5% | 10.7% | 8.8% | 4.2% |
| 36081 | 4.7% | 13.5% | 23.2% | 18.2% | 11.6% |

I selected the largest December gap among 160 county pairs with identical March and April rates and an increase of at least eight percentage points. This illustrates the question. It gives no evidence of predictive skill. By May even a simple forecast might distinguish them.

## Data

Use [county_unemployment.csv](https://github.com/google-research/population-dynamics/blob/67b3f44a5b56cab39f7fa4e84f99c672440ac1e4/data/benchmarks/county_unemployment.csv) in place. The [source project](https://github.com/google-research/population-dynamics/blob/67b3f44a5b56cab39f7fa4e84f99c672440ac1e4/README.md) attributes the series to the Bureau of Labor Statistics. The local file has 3,081 distinct place IDs and 412 consecutive months from January 1990 through April 2024. All 1,269,372 rates are finite. Keep leading zeros in IDs. Treat this as a historical replay because the file does not provide separate data vintages.

## Proposed model

1. **Kalman filter.** Track each county's underlying level with a random walk and monthly seasonal offsets estimated on training data. Before updating each month, save the forecast error divided by its predicted standard deviation, z. This puts surprises from counties with different noise levels on a comparable scale.
2. **Bayesian online change-point detection.** Use the [Bayesian online change-point model](https://arxiv.org/abs/0710.3742) to track how long the current pattern of surprises has lasted. Start with independent Gaussian errors within each segment, allowing the segment mean to change. Report the posterior probability of a break in the past three observations. A recent break alone says little about how long it will last.
3. **Variance-preserving path information.** My working definition is to let the order of surprises matter while holding their within-segment marginal variance fixed. For a segment mean m and variance s², draw the first z from N(m, s²). For subsequent months use

   `z[t] = m + ρ (z[t−1] − m) + s √(1−ρ²) ε[t]`

   where ε is independent standard Gaussian noise. The two variance contributions sum to s². Positive ρ favors persistence and negative ρ favors reversals. Compare a small mixture over ρ ∈ {−0.5, 0, 0.5} per segment with the independent model (ρ = 0). Start fresh at each break. Use this conditional density once inside the detector. Counting a second score derived from the same errors would exaggerate the evidence.

For intuition, (+2, +2, −2, −2) and (+2, −2, +2, −2) have identical means and variances. The second sequence reverses direction every month. That distinction is the contribution to test.

## First experiment

Fit on 1990–2006, tune on 2007–2014, then freeze settings and replay 2015–April 2024 one month at a time. Compare the Kalman forecast alone, the independent detector, and the path model. For each detector, convert its predicted next error back to rate units using the Kalman forecast mean and standard deviation.

- **Real data.** Compare one-month predictive log scores and 90% interval coverage by county. Report results separately with 2020 excluded from scoring. Plot the two example counties with forecasts and recent-break probabilities.
- **Known events.** Simulate seasonal series at fitted noise levels. Inject either a single spike or a six-month step of the same height. Compare detection delay for steps at a matched false-alarm rate on unchanged runs. Count how often a spike still triggers a recent-break alert three months later.

**Decision rule.** Keep the path term only if it improves held-out predictions and reduces lingering spike alerts without delaying step detection. A well-calibrated Kalman model may leave little serial dependence. If the advantage disappears after improving seasonality or filter tuning, keep the simpler model. A change in forecast behavior alone cannot establish its economic cause.

## Research record

[Spatial pilot and next experiment](SPATIAL.md) · [Replay script](spatial.py) · [Recorded output](results.txt)

The original hypothesis above remains open. The first pilot found regional clustering in forecast errors, but little evidence that simple neighbor averages improve prediction. Start by mapping the context of each alert.

[Emerging hot spots and empirical Bayesian kriging](SPATIAL.md#regional-patterns-and-local-exceptions) explores how to distinguish regional shifts from local exceptions.
