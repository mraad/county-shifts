# Model reference

## Use the Python model

This example starts a new series with an estimated rate of 4%. The variance inputs use squared percentage points. The example assumes zero seasonal offset.

```python
from model import Detector, Kalman

kf = Kalman(level=4, variance=0.1, process=0.04, measurement=0.16)
detector = Detector()
for observed in [4.1, 3.9, 4.0, 7.0, 7.2, 7.1]:
    base, sd, z = kf.update(observed)
    correction, log_density, recent = detector.update(z)
    forecast = base + sd * correction
    print(f"Forecast {forecast:.2f}%   Recent break {recent:.1%}")
```

The forecast in each row uses only prior observations. The break probability includes the current observation. Supply one observation per month in time order. Use a separate filter and detector for each county. Use `Detector((0,))` for the independent model.

## Filter equations

The underlying level follows a random walk. The measurement is the level plus the monthly offset and measurement noise. The model assumes independent Gaussian noise terms.

| Symbol | Meaning |
|---|---|
| L, P | Previous level estimate and its variance |
| Q, R | Process variance and measurement variance |
| b | Seasonal offset for the current month |
| y | Current observation |

```text
forecast = L + b
V = P + Q
S = V + R
z = (y − forecast) / √S
K = V / S
L_new = L + K (y − forecast)
P_new = K R
```

The function `fit` subtracts the training mean from each calendar month's average to estimate b. It removes these offsets before estimating noise. Under the random walk model, the variance of first differences is Q + 2R. Their lag-one covariance is −R.

The implementation sets a minimum difference variance of 0.01. It limits R to 10% through 49% of that variance. These bounds keep both noise terms positive. They are engineering choices. Test their sensitivity before operational use. The initial level is the first adjusted observation. The initial variance is R.

## Variance-preserving path model

This project uses a specific definition of variance preservation. Within a segment, the error has a fixed mean m and unit marginal variance **conditional on m and ρ**. This property does not apply to the original county rates or to uncertainty about m.

At the start of a segment, draw m from a standard normal distribution. Give the three correlations −0.5, 0 and +0.5 equal prior probability. Draw the first error from a normal distribution with mean m and variance 1. For each subsequent month, use an independent standard normal noise term ε.

```text
z[t] = ρ z[t−1] + (1−ρ) m + √(1−ρ²) ε[t]
Var(z[t] | m, ρ) = ρ² × 1 + (1−ρ²) = 1
```

A negative correlation favors reversals. A positive correlation favors persistence. The model uses one likelihood for each correlation. It averages these alternatives with their posterior weights. It does not count the same observation twice.

## Bayesian online change-point detection

The implementation adapts [Bayesian online change-point recursion](https://arxiv.org/abs/0710.3742). A change occurs immediately before the first observation of a new segment. The default monthly probability of a change is 1/36. This is a prior assumption.

Each row stores a possible segment age. Each column stores a correlation. For a continuing segment, M and U are the posterior mean and variance of m. The predictive distribution has the following parameters.

```text
a = 1 − ρ
v = 1 − ρ²
predicted error = ρ z[t−1] + a M
predictive variance = v + a² U
```

The continuation weight equals the previous weight times the survival probability times the predictive density. A new segment uses a normal predictive distribution with mean 0 and variance 2. The detector divides the change probability equally among the new correlations. It normalizes all weights in log space.

After the update, the first three rows represent starts this month or in the prior two months. Their combined probability excludes the initial segment. This score is neither the probability of a permanent shift nor the probability of an increase.

For a rate forecast, multiply the predicted standardized error by √S. Add the result to the Kalman forecast. Subtract log(√S) from the error log density to obtain the rate log density. The central interval check uses the full mixture distribution.

The detector keeps every possible start. For T months and K correlations it uses O(KT) memory and O(KT²) total work per county. This is practical for the example. Benchmark longer series before deploying a continuous service.

## Regional prior

The fixed detector uses monthly probability 1/36. The regional detector uses the previous month's mean recent-break probability p from six other county detectors. All six run with a fixed prior. The shuffled and national controls change only the source of p.

```text
baseline three-month probability = 1 − (35/36)³
monthly probability = 1 / (1 + 35 × exp(−2 × (p − baseline three-month probability)))
```

The coefficient 2 is fixed. The [confirmation experiment](confirmation.py) caps an increase at the baseline probability if the previous absolute local standardized error is below 1. Decreases remain possible. The current error enters the likelihood once.

See [validation](VALIDATION.md) for the tests and [the decision log](PROCESS.md) for the settings chosen before each run.
