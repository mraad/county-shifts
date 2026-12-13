# When the neighbors sound an alarm, should your county listen?

In March 2020, [Grant County, Indiana](https://www2.census.gov/geo/pvs/bas/bas26maps/st18_in/cou/c18053_grant/BAS26C21805300000.pdf), and [Queens County, New York](https://www.census.gov/quickfacts/fact/table/queenscountynewyork/HCN010222), both had an unemployment rate of 4.7% in the historical file I used. In April, both rates jumped to 13.5%.

In May, Grant fell to 10.7%. Queens climbed to 23.2%.

I picked these counties because I knew how far apart they ended up. Then I tried to answer a question without that advantage. At the end of April, what could a forecast have learned from the surrounding counties?

<img src="docs/replay.png" width="700" alt="Grant County is on the left and Queens County is on the right. Both rates jumped in April. They went in opposite directions in May.">

*The lines compare one-month forecasts with observed rates. The bars show the estimated probability of a recent change after each observation arrives.*

## A tempting answer from the map

The six counties closest to Grant by geographic center averaged 19.88% unemployment in April. The six closest to Queens averaged 13.32%. If I had expected the county surrounded by higher unemployment to recover more slowly, I would have picked the wrong one.

I wanted to know whether the neighbors had seen something **unexpected**. A rate can be high every spring and still be predictable.

I built a monthly forecast for each of 3,081 counties. A Kalman filter estimated the underlying rate and accounted for regular seasonal changes. I divided each forecast error by the uncertainty the filter had estimated before it saw the new rate. That put surprises from relatively stable counties and volatile counties on a common scale.

<img src="docs/clusters.png" width="700" alt="County centers in the Northeast show clusters of larger surprises during April and May 2020.">

*Red areas had higher sums of standardized errors than expected relative to the country as a whole. Each map uses the displayed month and the prior month.*

The maps showed clusters. A local statistical test called Moran’s I picked up a cluster of high errors around Queens in May. Neither of the two counties passed the test in April after adjustment for the many counties I checked. The map helped describe what had happened by May. It gave no clear warning for this pair in April.

## What the order of errors tells us

Imagine two forecasts. Each misses high six times and low six times by the same amount. One alternates every month. The other misses in one direction for six months before reversing.

<img src="docs/order.png" width="680" alt="Two sets of errors have the same mean and variance. Their order differs.">

A Bayesian change-point detector tracks when a new pattern might have started. I gave it three possible behaviors inside each period. Errors could persist, alternate or occur independently. I adjusted the random noise in each case to keep the variance around a fixed mean the same. That let me test whether the order itself carried information.

It did. The version that accounted for order gave better probability forecasts than the independent version across all 49 state codes in the original comparison. Yet the Kalman filter on its own had the smallest average error when I asked for a single rate.

Those measurements answer different questions. A forecast can put its central estimate close to the outcome and still be far too confident about its range.

## A test with fake neighbors

I let last month's warnings in six neighboring counties change the probability of a new local break. Then I shuffled the county labels and ran the same test. I also replaced the six neighbors with the average for all other counties.

In the original period, the shuffled and national versions captured almost all the improvement. A national shock can set off alarms in places thousands of miles apart. A comparison with a county-only model would have missed that explanation.

I kept the rules fixed and extended the analysis with [Bureau of Labor Statistics county data](https://downloadt.bls.gov/pub/time.series/la/). The new test covered 3,071 counties from May 2024 through September 2025. I excluded the two original examples and eight former Connecticut counties after a [change in reporting geography](https://www.bls.gov/lau/geography-and-data-changes-in-2025.htm).

Local warnings beat the national comparison in **16 of 17 months** on mean log density. This score rewards a forecast for assigning more density to the outcome we actually observe. The average gain was small, about 0.0022. The Kalman forecast still came closest to the observed rate on average. The later data included revisions, so this was a historical test with new months.

## The experiment that changed my recommendation

The unemployment records do not tell us exactly when a change started or whether it spread. I simulated two kinds of regional events. In one, a wave reached the target county. In the other, the same wave stopped at its neighbors.

In the first test, nearby warnings increased detection from 69.1% to 75.1%. They also raised false alerts for stopped waves from 16.7% to 22.6%.

I repeated the experiment with new random draws. This time I compared the methods at the same false-alert rate. Each flagged 200 of 2,000 stopped waves in a six-month window.

<img src="docs/findings.png" width="740" alt="Local warnings had a small forecast advantage over national warnings. The three detectors each found about 55 percent of simulated arriving waves when false alerts were matched.">

The local method caught **18 more arriving waves** than the fixed detector in 2,000 trials. In a separate set of 2,000 trials where only the target county changed, it **missed 108 more isolated changes**.

I tried requiring a large local error before allowing a regional warning to raise the alarm probability. That recovered 75 of the lost isolated detections on net. It still left 33 fewer than the fixed detector.

I used evaluation outcomes to match the false-alert rates exactly. That comparison describes a trade-off. In a separate check, I set thresholds on independent simulations before scoring. All three methods detected between 57% and 59% of arriving waves.

## What I would put on a county dashboard

I would show the Kalman rate forecast, the probability of a recent local change, and the regional map side by side. The map can tell an analyst whether a surprise is widespread. A county that breaks away from its neighbors deserves attention too.

Before I let a map change the alert threshold, I would ask the person who receives the alert one question. **Which event would you most regret missing if every neighboring county looked fine?**
