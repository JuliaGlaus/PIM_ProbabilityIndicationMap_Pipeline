from pathlib import Path
import pandas as pd
from pim.scenario_io import scenario_key

OUTPUT = Path("Data/ScenarioInputs/scenarios.csv")


def build_scenarios():
    # Replace this small example with the local forecast/SNOWPACK preprocessing.
    rows = [
        {"date": "2026-02-16", "station": "STATION_A", "scenario_type": "new_snow", "fracture_depth_cm": 60, "temperature_c": -8, "slab_depth_slope_normal_m": 0.60, "density_kg_m3": 180, "shear_strength_kpa": 0.75},
        {"date": "2026-02-16", "station": "STATION_B", "scenario_type": "buried_weak_layer", "fracture_depth_cm": 90, "temperature_c": -7, "slab_depth_slope_normal_m": 0.90, "density_kg_m3": 220, "shear_strength_kpa": 1.10},
    ]
    df = pd.DataFrame(rows)
    df["scenario_key"] = df.apply(lambda row: scenario_key(row["fracture_depth_cm"], row["temperature_c"]), axis=1)
    return df


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    scenarios = build_scenarios()
    scenarios.to_csv(OUTPUT, index=False)
    print(f"Saved {len(scenarios)} scenario rows to {OUTPUT}")


if __name__ == "__main__":
    main()
