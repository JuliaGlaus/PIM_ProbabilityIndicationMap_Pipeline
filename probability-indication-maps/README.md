# Probability Indication Maps for Avalanche Runout

Code to reproduce the probability-indication-map calculation described in:

**Glaus et al. — Probability indication maps for avalanche runout for decision support in daily traffic route risk management**

The manuscript is the specification for this repository. Later case-study scripts may contain additional experiments and are not treated as the reference implementation.

## Approaches

Set one option in `run_pipeline.py`:

```python
APPROACH = "frequency"
# or
APPROACH = "stability"
```

### Frequency approach

Each predicted release scenario is initially weighted equally. Fracture depths are grouped into 0.1 m classes; repeated classes therefore receive a larger relative-frequency weight. Storm-snow and buried-weak-layer releases are treated equally.

For a pixel `x`:

```text
P_hit(x) = sum_k w_k I_k(x)
```

### Stability approach

For each predicted scenario `j` and potential release area `i`:

```text
S_n = tau_p / (rho g D sin(alpha_i))
```

with `D` the slope-normal slab depth. The manuscript uses:

```text
S50 = 1.5
sigma_S = 0.25
```

The bin/release-area weight is the sum of the individual stability weights divided by the total number of predicted release scenarios. The final map follows Eq. (8):

```text
P_hit(x) = 1 - product_(k,i) (1 - w_(k,i) I_(k,i)(x))
```

## Probability scale

The repository uses **one convention everywhere in data products:**

```text
0.0 <= probability <= 1.0
```

This applies to weights, calculated probability arrays, CSV diagnostics and GeoTIFF outputs.

The manuscript figures show hit probability in **percent**. For plotting only:

```python
probability_percent = probability * 100.0
```

Do not store percent values in the probability GeoTIFFs.

## Hit definitions

The paper uses:

```text
core:   maximum core height >= 0.10 m
cloud:  maximum powder pressure >= 0.5 kPa
```

The same thresholds are used by both approaches.

## Repository structure

```text
probability-indication-maps/
├── run_pipeline.py
├── prepare_scenarios.py
├── pim/
│   ├── frequency.py
│   ├── stability.py
│   ├── rasters.py
│   └── scenario_io.py
├── providers/
├── Data/
│   ├── README.txt
│   ├── Example/
│   ├── Forecast/
│   ├── Snowpack/
│   ├── ScenarioInputs/
│   ├── SimulationResults/
│   │   ├── frequency/
│   │   └── stability/
│   └── Terrain/
└── Results/
```

## Data interface

Forecast and snow-cover data are deliberately separated from the PIM calculation because users may use different forecast models, station networks or snow-cover models.

All preprocessing ends in:

```text
Data/ScenarioInputs/scenarios.csv
```

Each row is one predicted release scenario before equal-frequency weighting is applied.

Required for both approaches:

```text
date
station
scenario_type
scenario_key
fracture_depth_cm
temperature_c
```

Additional columns for the stability approach:

```text
slab_depth_slope_normal_m
density_kg_m3
shear_strength_kpa
```

`scenario_key` links the predicted release condition to a precomputed avalanche simulation, for example `s060t080` for a 60 cm fracture-depth class and the corresponding -8 °C thermal class.

## Release scenarios described in the paper

The preprocessing should represent the two release types used in the manuscript:

1. newly accumulated fresh snow;
2. the most unstable buried weak layer.

The paper additionally applies 0.25 m and 0.50 m snow-loading scenarios where wind redistribution is relevant, and an additional colder or warmer simulation scenario based on the predicted temperature evolution.

The core PIM modules do not recreate those choices. They consume the scenario ensemble produced by `prepare_scenarios.py`. This avoids silently changing the scientific preprocessing when a user has another data source.

## Simulation results

### Frequency

Put aggregated large-scale simulation rasters in:

```text
Data/SimulationResults/frequency/
```

One raster represents the maximum result from all PRAs for one scenario.

Recommended names:

```text
case_s060t080_maxCoreHeight.tif
case_s060t080_MaxPowderPress.tif
```

### Stability

Put individual-PRA simulation rasters in:

```text
Data/SimulationResults/stability/
```

Recommended names:

```text
case_s060t080_r264499_maxCoreHeight.tif
case_s060t080_r264499_MaxPowderPress.tif
```

Create `Data/Terrain/release_areas.csv` with:

```text
release_id,mean_slope_deg
264499,37.4
```

## Example input files

`Data/Example/` contains three small files showing the required formats:

```text
forecast_example.csv
scenarios_example.csv
release_areas_example.csv
```

They illustrate the interfaces only and are not research data from the paper.

## Run

```bash
pip install -r requirements.txt
python run_pipeline.py
```
