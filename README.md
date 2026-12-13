# County Shifts

[Discovery synopsis](FINDINGS.md) · [Validation](VALIDATION.md) · [Model reference](PLAN.md) · [Research decisions](PROCESS.md)

County Shifts forecasts the unemployment rate for a county one month ahead. It also estimates the probability that the pattern of forecast errors changed in the last three months.

A large error can occur during a short disruption or at the start of a long change. The detector cannot tell which event occurred from one observation. Use the next observations to check how the county responds.

## Read the example

In March 2020, Grant County, Indiana (18053), and Queens County, New York (36081), had an unemployment rate of 4.7%. In April, both rates increased to 13.5%. In May, one rate decreased to 10.7%. The other increased to 23.2%.

<img src="docs/replay.png" width="700" alt="Monthly forecasts and observations for 2020. The two rates separate in May. The path detector gives high break probabilities for both counties in April.">

The upper charts show the observed rate and two forecasts. Each forecast uses data through the previous month. The lower charts show the path detector's probability **after** it receives the observation. A high bar can refer to the same break for three months.

In June, the path forecast for 36081 reached about 30%. The observed rate decreased to 18.2%. The model gave too much weight to the previous increases. A high break probability does not tell you the direction of the next change.

## How the model works

1. The **Kalman filter** estimates the underlying rate. It adds the seasonal offset for the month to make a forecast.
2. The filter divides the forecast error by its predicted standard deviation. The result is the **standardized error**. A value of +2 means the observation was two standard deviations above the forecast.
3. **Bayesian online change-point detection** assigns a probability to each possible start month of the current segment. A segment is a period in which the error model stays the same.
4. The **path model** uses the order of the errors within each segment. It allows errors to persist or reverse. It holds the variance around a fixed segment mean constant.
5. The program uses the predicted error to correct the next Kalman forecast. It keeps the original Kalman forecast for comparison.

<img src="docs/order.png" width="700" alt="Two sequences contain six positive and six negative errors. The probability of negative correlation is 19.3 percent for grouped errors and 99 percent for alternating errors.">

Both sequences have the same mean and variance. The sequence on the right changes sign each month. The path model assigns a higher probability to negative correlation for this sequence. This example uses simulated errors.

## Run the project

Use a terminal with UV installed. The project selects Python 3.12. The default input is the [county rate file](https://github.com/google-research/population-dynamics/blob/67b3f44a5b56cab39f7fa4e84f99c672440ac1e4/data/benchmarks/county_unemployment.csv). Keep the two project folders in the same parent folder.

From the parent of the cloned County Shifts folder, download the public inputs.

```sh
git clone https://github.com/google-research/population-dynamics.git
git -C population-dynamics checkout 67b3f44a5b56cab39f7fa4e84f99c672440ac1e4
```

1. Open the project folder.

   ```sh
   cd county-shifts
   ```

2. Install the locked dependencies.

   ```sh
   uv sync --locked
   ```

3. Run the tests.

   ```sh
   uv run python -m unittest -v
   ```

4. Run the two example counties.

   ```sh
   uv run replay.py
   ```

5. Open [the monthly results for 18053](output/18053.csv).

Each run replaces the CSV for each selected county in `output/`. The program leaves the input files unchanged.

### Other commands

| Task | Command |
|---|---|
| Select a county by its five-digit ID | `uv run replay.py 01003` |
| Use a different rate file | `uv run replay.py --data /path/to/rates.csv 01003` |
| Repeat the controlled experiment | `uv run experiment.py` |
| Rebuild the figures after the default replay | `uv run figures.py` |
| Repeat the spatial regression pilot | `uv run spatial.py` |

The rate file must have a place column and consecutive monthly columns from January 1990 through at least January 2015. Use headers such as `1990-01`. Use one row per county. Use IDs such as `geoId/01003` or `01003`. Supply rates from 0 to 100 with no missing months. The experiment and spatial pilot use the original data files.

## Read the results

| CSV field | Meaning |
|---|---|
| `month`, `rate` | Observation month and unemployment rate in percent |
| `kalman`, `independent`, `path` | One-month forecasts in percent. The independent detector fixes correlation at zero. |
| `sd`, `z` | Kalman forecast standard deviation in percentage points and standardized error |
| `*_break` | Probability of a break this month or in the previous two months |
| `*_logp` | Natural log of the forecast density at the observed rate. Higher is better. |
| `*_cdf` | Forecast probability of a rate at or below the observation. Values from 0.05 to 0.95 indicate coverage by the central 90% interval. |


## Repeat the analysis

Start in the project folder after [installation](#run-the-project). The first command reads the original rate file. The two spatial commands also require the county polygons.

1. Build the monthly panel.

   ```sh
   uv run panel.py
   ```

2. Compare forecasts.

   ```sh
   uv run validation.py
   ```

3. Calculate local statistics.

   ```sh
   uv run diagnostics.py
   ```

4. Test interpolation.

   ```sh
   uv run kriging.py
   ```

The panel uses four worker processes. The programs replace `output/panel.npz`, `output/diagnostics.csv` and `docs/clusters.png`. The two data files use about 90 MB together. The panel contains the same forecast fields as the [single-county replay](#read-the-results). Each forecast array has one row per county and one column per month. Use the codes array to identify the rows.

The panel stores the SHA-256 fingerprint of the full rate CSV in `source_sha256`. All panel readers require the original CSV. Run `uv run panel.py` after any CSV change or when a panel has no fingerprint. Rebuild after model changes as well. The fingerprint checks the data only.

### Geographic controls and simulations

| Task | Command |
|---|---|
| Compare lagged priors using the saved panel | `uv run regional.py` |
| Test a regional Kalman factor using the saved panel | `uv run factor.py` |
| Reproduce the original wave results | `uv run waves.py` |
| Compare local confirmation at matched false-alert rates | `uv run confirmation.py` |
| Plot the recorded wave comparison | `uv run wave_figure.py` |
| Plot the recorded holdout and confirmation results | `uv run findings_figure.py` |

The simulations use fixed seeds. The figure scripts read the recorded reports in `docs/`. The programs print new reports to the terminal.

### Run the 17-month holdout

The original rate file must end in April 2024. The holdout script reads the [BLS county file](https://downloadt.bls.gov/pub/time.series/la/la.data.64.County) and the original polygons. It leaves the saved panel unchanged. Download the BLS file separately. The repository excludes raw data.

1. Create the output directory if necessary.

   ```sh
   mkdir -p output
   ```

2. Download the file if it is absent.

   ```sh
   curl -fL https://downloadt.bls.gov/pub/time.series/la/la.data.64.County -o output/la.data.64.County
   ```

3. Run the comparison.

   ```sh
   uv run holdout.py
   ```

4. Compare the printed SHA-256 fingerprint with [the recorded run](docs/holdout.txt).

The BLS revises historical data. A later download can give different scores. The script uses four workers and calculates the complete history again.

## Project records

- [Audit checklist](TODO.md)
- [Original research proposal](SYNOPSIS.md)
- [Historical spatial pilot](SPATIAL.md)
- [Blog article](BLOG.md)
- [LinkedIn post](LINKEDIN.md)

## License

The project code and documentation use the [MIT License](LICENSE). External data and dependencies retain their own terms.
