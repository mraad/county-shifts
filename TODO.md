# County Shifts audit checklist

All 12 findings are complete. Numbers follow the original audit. Each entry identifies the verification or decision.

## Correctness and shared code

- [x] **1. Validate source history.** All panel readers check a full CSV fingerprint. Tests reject pre-2015 edits and older panels without a fingerprint.
- [x] **2. Protect variance preservation.** The detector owns its correlation array. A test modifies the caller's array and checks the variance identity.
- [x] **3. Share the Kalman warm-up.** Both experiments use `replay.warm_errors()`. All 96 errors matched the single-county replay for each example.
- [x] **4. Replace numeric date positions and odds.** Headers locate the warm-up, scoring and example months. A test changes the default hazard to check the regional odds.
- [x] **5. Share predictive equations.** Both detector methods use `_predictive_parameters()`. The example forecast files and scores matched.
- [x] **6. Share the shuffled graph.** Both geographic controls use `geography.shuffled_neighbors()`. A test checks the seed 137 permutation. The saved regional and factor reports matched.
- [x] **7. Release the full sort array.** Eight neighbor columns own their storage. The original indices matched. The change releases about 72 MiB after sorting.
- [x] **8. Reuse the CSV reader.** The spatial pilot uses `read_series()`. The polygon lookup and [recorded results](results.txt) reproduced.
- [x] **9. Reuse wave histories.** A full five-case trial calls `trace` 25 times instead of 40. [The original simulation](docs/waves.txt) reproduced exactly.

## Research and documentation

- [x] **10. Test later months.** [Seventeen new months](VALIDATION.md#later-months) gave a small probability-score advantage to the local model. Keep the original point forecast.
- [x] **11. Test local confirmation.** [Independent and matched tests](VALIDATION.md#confirming-a-regional-warning) recorded missed shifts and delay. Keep local confirmation experimental.
- [x] **12. Consolidate documentation.** [Usage](README.md), [equations](PLAN.md), [decisions](PROCESS.md) and [results](VALIDATION.md) have separate homes. [The proposal](SYNOPSIS.md) and [spatial notes](SPATIAL.md) remain historical records.
