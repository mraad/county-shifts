# County Shifts on LinkedIn

What happens if you give a county unemployment model fake neighbors?

I tried it. In the first historical test, shuffled neighbors captured almost all the forecast improvement I got from real ones.

So I froze the model settings and tested 17 later months across 3,071 US counties. Real neighbors beat the national comparison in 16 of those months on a probability score. The gain was small. A simple Kalman filter still gave the closest estimate of the unemployment rate on average.

Then I asked what happens when a regional warning never reaches your county.

I simulated changes that spread and changes that stopped at the county line. I compared two detectors at the same false-alert rate. Both flagged 10% of the waves that stopped.

With nearby warnings, the detector caught 18 more arriving waves in 2,000 trials.

When only the target county changed, it missed 108 more events in a separate set of 2,000 trials.

That second result changed what I would build. I’d show the regional map beside the local alert and keep the local detector independent. An isolated change may be exactly what an analyst needs to see.

If your team uses geographic alerts, how do you test for the events that happen in just one place?

#SpatialStatistics #TimeSeries #GIS
