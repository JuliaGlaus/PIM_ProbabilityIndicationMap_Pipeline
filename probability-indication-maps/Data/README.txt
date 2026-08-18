DATA INPUTS
===========

Structure: 

USER PROVIDES
    Forecast data
    Snowpack / SNOWPACK data
    RAMMS simulation results
    PRA terrain information for stability approach

CODE CREATES
    Scenario combinations
    Dynamic scenario weights
    Stability weights
    Probability indication maps


PROBABILITY CONVENTION
----------------------
All weights and probability GeoTIFFs use values from 0 to 1.
Percent is used only for plotting or reporting:

    percent = probability * 100


1. SCENARIO ENSEMBLE
--------------------
Create:

    Data/ScenarioInputs/scenarios.csv

Each row represents one predicted release scenario before weighting.

Required columns:

    date
    station
    scenario_type
    scenario_key
    fracture_depth_cm
    temperature_c

For the stability approach also provide:

    slab_depth_slope_normal_m
    density_kg_m3
    shear_strength_kpa

The paper distinguishes newly accumulated fresh-snow releases and releases on
the most unstable buried weak layer. Wind-drift and temperature-uncertainty
scenarios should be added during this preprocessing step where applicable.


2. FORECAST DATA
----------------
Put local forecast inputs in:

    Data/Forecast/

The core PIM calculation is independent of the forecast source.


3. SNOWPACK / SNOW-COVER DATA
-----------------------------
Put local snow-cover inputs in:

    Data/Snowpack/

Users may replace SNOWPACK by another provider if it produces the scenario
properties required above.


4. FREQUENCY SIMULATIONS
------------------------
Put aggregated large-scale outputs in:

    Data/SimulationResults/frequency/

Recommended names:

    case_s060t080_maxCoreHeight.tif
    case_s060t080_MaxPowderPress.tif


5. STABILITY SIMULATIONS
------------------------
Put individual-PRA outputs in:

    Data/SimulationResults/stability/

Recommended names:

    case_s060t080_r264499_maxCoreHeight.tif
    case_s060t080_r264499_MaxPowderPress.tif

Also create:

    Data/Terrain/release_areas.csv

with columns:

    release_id,mean_slope_deg


6. EXAMPLES
-----------
Three format examples are stored in:

    Data/Example/

They are illustrative only and are not paper data.



