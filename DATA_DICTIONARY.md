# Data dictionary

All CSV tables use UTF-8 with a header row. Gzip-compressed tables can be read with pandas.read_csv. Empty metric cells indicate inapplicable or unavailable values. Probabilities and rates are fractions unless explicitly marked as percentages. Time and duration are in seconds, timing benchmarks in milliseconds where indicated, and memory sizes in MiB. Logarithms of amplitudes use base 10.

## Development membership

The key of metadata/development_records.csv.gz is (event, station). Treat event as a string identifier. Each row represents a three-component surface record. The network and native_hz columns identify the sensor network and original sample rate in hertz. The columns log10_pga and log10_pgv are derived final log peaks of the processed resultant in metres per second squared and metres per second, respectively. The higher indicator equals one when 3.17 log10_pga + 3.00 log10_pgv + 4.36 is nonnegative. The same event may have records on both sides of this threshold.

The 33,596 rows retain all original development assignments. Three records of one event have scored = 0 because of potential overlap with phase-picker pretraining. Those rows have no evaluation scores. The original fit pools were retained. Filter scored = 1 when counting evaluation records. The fold_1, fold_2 and fold_3 fields give the separate roles fit, calibration, evaluation or unused for each outer split. The tables in display_data number these folds from zero. The number of scored events in each fold is 494, 479 and 465, respectively.

metadata/mapped_sites.csv lists the membership of each map layer. Layers for earlier comparisons include potential reporting sites. It is distinct from the scored record list.

## Event tables

Each events file contains scores averaged over the repetitions of a model. Within an event and intensity group, stations have equal weight. Use one vote per event for group averages. The keys are arm, event and group, with budget also required for alert_events. Each group has 226 or 1,437 events. The strong and weak codes indicate higher and lower calculated instrumental intensity.

- peak_events gives errors for both targets together and for PGA and PGV separately. MAE is mean absolute log error. Bias is forecast minus observation in log units. Half counts estimates below half the observed final peak.
- interval_events gives marginal coverage with the recorded precision rule, strict coverage, simultaneous coverage of both peaks at a report (joint), upper misses, log width and interval score (IS95). Lower scores are better. Strict comparisons treat floating-point differences as exact.
- alert_events gives early, sustained (sustain), persistent from first onset (first), withdrawn (withdraw) and missed (miss) fractions among higher-intensity records. A reissued warning may still qualify for sustain if issued at least one second before crossing and active at every subsequent scheduled report before crossing. For lower-intensity records, fp is any false alert and dwell counts active seconds through 20 seconds. The average time per false alert equals mean dwell divided by mean fp, both computed with event weights. The two calibration budgets are 0.01 and 0.02.

## Model keys

| Key | Definition |
| --- | --- |
| Base, RF400 | Base 300-tree forest and direct 400-tree forest |
| F, Growth | Residual forest and matched second-stage increment control |
| SVR, LGB, TCN, ATT | Support vector regression, gradient boosting, temporal convolution and causal Transformer |
| CSGM | Full point predictor. In interval tables this key denotes common residual calibration |
| F_free | Residual forest without the observed lower bound |
| P, L, T, R | Global reweighting, local reweighting, temporal mixing and mixing with reset |
| PT, PR, LT | Global with mixing, global with reset and local with mixing |
| F_unprojected, F_native, LR_native, CSGM_native | Unprojected, projected, updated before upper adjustment and final intervals |
| shared_ prefix | Common decision rule applied to a specified point predictor |
| Onset, Previous, Standard | Same first alerts with no continuation, binary continuation and the selected continuation rule |
| D, L, Q in distribution tests | Projected distribution, current distribution and updated distribution |

Additional development controls are retained in the analysis tables. Use the row selections in the corresponding table script to reproduce the displayed comparisons. The legacy label csgm in peak_errors identifies an earlier network. Only rf, single, multi and plum enter Table 9.

## Guide to display_data

| Files (CSV extension) | Contents |
| --- | --- |
| roles, rounding | Split counts and checks of floating-point boundary ties |
| peak, peak_folds, peak_paired | Point summaries, fold summaries and earthquake-paired contrasts |
| peak_by_time, peak_by_time_paired | Changes by report time and paired intervals |
| coverage, first_eligible, specialists, forest_controls | Waveform availability, window-specific predictions and residual-generation controls |
| joint_tests, history_terms, mechanism_pairs | Dependence controls, contributions to the four-state score and within-state tests |
| paired | Fixed station pairs. Peak 3 averages both targets. Rank measures ordering accuracy and gap measures log peak-ratio error |
| interval, interval_paired, upper_coverage, envelopes | Interval performance and time series. Groups 1 and 2 in envelopes denote higher and lower intensity |
| split_tests, tail_summary, tail_tests | Separate-state forecasts and diagnostics for large increases |
| warning, warning_paired, alert_folds, alert_window | Alert metrics and contrasts by budget, fold and crossing window |
| direction, duration_paired, thresholds | Signs of paired changes, durations and thresholds across folds and seeds |
| peak_errors | Earlier residual and spatial comparisons only. The additional samples do not test the full model |
| compute, latency | Single-thread computation and replay benchmarks |
| cases | Six report times for selected stations. A and V denote linear acceleration and velocity. First and keep are scores. On and off are thresholds |

Paired tables use the first estimate minus its reference for delta. The lo and hi fields are pointwise 95% earthquake bootstrap limits. The summaries preserve paired comparisons already performed. They do not include raw training data, all seed-level predictions or every resampled index.
