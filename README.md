# CSGM ground motion forecasts

This repository provides derived data and reproducible checks for the Causal Streaming Ground Motion (CSGM) model. It covers the prediction of final peak ground acceleration and velocity from the three components available at one station. The six report times are 1, 2, 3, 5, 10 and 20 seconds after the local trigger.

The development evaluation contains 33,593 records from 1,438 earthquakes in Japan. Every record contributes six reports. The evaluation groups stations and reports by earthquake. Training quarters may follow the evaluation quarter. Results describe cross-validation during model development.

## Verify the results

Use Python 3.12. The requirements file records the versions used for the numerical checks and plots. Run these commands at the repository root.

~~~sh
python -m pip install -r requirements.txt
python analysis/verify.py
~~~

The script checks file digests, record membership, fold sizes, intensity groups and 6,069 numerical comparisons. It aggregates the event-level files, matches published contrasts to their tabulated inputs and verifies that changing the continuation rule leaves first alerts unchanged. It does not train a model. A normal Python interpreter with assertions enabled is required.

| Comparison | Evaluation | Result |
| --- | --- | --- |
| Full model versus direct 400-tree forest | Mean absolute log error, higher intensity | 5.1% lower |
| Full model versus direct 400-tree forest | Mean absolute log error, lower intensity | 3.2% lower |
| Residual versus increment target at fixed second-stage inputs and weights | Mean absolute log error, higher intensity | 2.2% lower |
| Time-dependent versus binary continuation at fixed onset | Sustained early alerts, 2% calibration target | +1.50 percentage points |

Differences use unrounded values. A record belongs to the higher-intensity group when the calculated full-record intensity reaches 6.0. The two groups contain 2,640 and 30,953 records. Some earthquakes contribute to both. The warning fractions apply to triggered records, with equal weight per earthquake in each group. They do not quantify false alerts per station-day.

## Reproduce tables and plots

Install Times New Roman locally for plotting. Its font files are excluded. The following command checks all ten table bodies against the archived versions and plots Figures 3–9.

~~~sh
python analysis/rebuild.py
~~~

Figure 1 is editable in draw.io. Figure 2 is included as the finished station map in [expected/figures](expected/figures/). To redraw it, join the panel and station keys in [metadata/mapped_sites.csv](metadata/mapped_sites.csv) to your own authorized station coordinates. Supply a local CSV with columns panel, station, lat and lon in decimal degrees, using the same station installations. The plotting script requires GMT with the intermediate-resolution GSHHG coastline. It was tested with GMT 6.7.0.

~~~sh
python analysis/map.py /path/to/stations.csv
~~~

The [data dictionary](DATA_DICTIONARY.md) gives variable definitions, model labels, units and scope. The scripts reproduce results from the archived evaluation. Raw waveform processing, fitting and full record-level forecast sequences are outside this archive.

## Data sources and acknowledgements

We acknowledge the National Research Institute for Earth Science and Disaster Resilience (2019), [NIED K-NET, KiK-net](https://doi.org/10.17598/NIED.0004). Obtain the source waveforms through the provider, following its [data use terms](https://www.kyoshin.bosai.go.jp/en/about_pubdata/). The earlier network comparison also used [J-SHIS installation information](https://www.j-shis.bosai.go.jp/en/labs/ground-motion-flatfile/) and the [Japan Meteorological Agency long-period ground motion archive](https://www.data.jma.go.jp/eew/data/ltpgm_explain/data/past/past_list.html). The original waveform files, source station catalogs and trained model files are excluded.
