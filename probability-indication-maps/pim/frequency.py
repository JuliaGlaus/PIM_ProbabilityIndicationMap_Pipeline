from pathlib import Path
import numpy as np
import pandas as pd
from .rasters import raster_kind, read_raster, hit_indicator, ensure_same_grid, write_raster
from .scenario_io import extract_scenario_key


def create_frequency_weights(scenarios):
    rows = []
    for date, day in scenarios.groupby("date"):
        n = len(day)
        if n == 0:
            continue
        counts = day["scenario_key"].str.lower().value_counts()
        for key, count in counts.items():
            rows.append({"date": str(date), "scenario_key": key, "count": int(count), "weight": float(count / n)})
    return pd.DataFrame(rows)


def _simulation_index(folder):
    index = {"core": {}, "cloud": {}}
    for path in Path(folder).rglob("*.tif"):
        kind = raster_kind(path.name)
        key = extract_scenario_key(path.name)
        if kind and key:
            index[kind].setdefault(key, path)
    return index


def _one_map(day_weights, scenario_files, kind, core_threshold_m, cloud_threshold_kpa):
    total = None
    reference_profile = None
    for _, row in day_weights.iterrows():
        key = row["scenario_key"]
        path = scenario_files.get(key)
        if path is None:
            raise FileNotFoundError(f"Missing {kind} simulation for {key}")
        array, profile = read_raster(path)
        if total is None:
            total = np.zeros(array.shape, dtype=np.float32)
            reference_profile = profile
        else:
            ensure_same_grid(reference_profile, profile, path)
        total += float(row["weight"]) * hit_indicator(array, kind, core_threshold_m, cloud_threshold_kpa)
    return np.clip(total, 0.0, 1.0), reference_profile


def create_frequency_maps(scenarios, simulation_folder, results_dir, core_threshold_m=0.10, cloud_threshold_kpa=0.5):
    weights = create_frequency_weights(scenarios)
    index = _simulation_index(simulation_folder)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    weights.to_csv(results_dir / "frequency_weights.csv", index=False)
    outputs = []
    for date, day_weights in weights.groupby("date"):
        safe_date = str(date).replace("-", "")
        for kind in ("core", "cloud"):
            probability, profile = _one_map(day_weights, index[kind], kind, core_threshold_m, cloud_threshold_kpa)
            out = results_dir / f"{safe_date}_{kind}_frequency_probability.tif"
            write_raster(out, probability, profile)
            outputs.append(out)
    return weights, outputs
