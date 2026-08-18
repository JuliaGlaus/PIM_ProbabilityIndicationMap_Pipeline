PROVIDERS
=========
Provider code converts local forecast and snow-cover sources into the inputs
needed by prepare_scenarios.py.

The PIM modules should not contain code for a specific forecast model, file
server, station network or SNOWPACK installation.

Recommended forecast output:

    {"YYYY-MM-DD": {"STATION_A": new_snow_cm}}

The final scenario table must contain:

    date, station, scenario_type, fracture_depth_cm, temperature_c

and for the stability approach:

    slab_depth_slope_normal_m, density_kg_m3, shear_strength_kpa
