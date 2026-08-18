from pathlib import Path
import math
import numpy as np
import pandas as pd
from .rasters import raster_kind, release_id_from_name, read_raster, hit_indicator, ensure_same_grid, write_raster
from .scenario_io import extract_scenario_key

G = 9.81


def natural_stability_index(shear_strength_kpa, density_kg_m3, slab_depth_m, slope_deg):
    tau_pa = float(shear_strength_kpa) * 1000.0
    denominator = float(density_kg_m3) * G * float(slab_depth_m) * math.sin(math.radians(float(slope_deg)))
    return np.nan if denominator <= 0 else tau_pa / denominator


def release_weight_from_stability(stability_index, s50=1.5, sigma_s=0.25):
    if not np.isfinite(stability_index):
        return np.nan
    z = (float(stability_index) - s50) / (sigma_s * math.sqrt(2.0))
    return float(np.clip(0.5 * (1.0 - math.erf(z)), 0.0, 1.0))


def create_stability_weights(scenarios, release_areas, s50=1.5, sigma_s=0.25):
    required = {"slab_depth_slope_normal_m", "density_kg_m3", "shear_strength_kpa"}
    missing = required - set(scenarios.columns)
    if missing:
        raise ValueError("Missing stability columns: " + ", ".join(sorted(missing)))
    area_required = {"release_id", "mean_slope_deg"}
    missing = area_required - set(release_areas.columns)
    if missing:
        raise ValueError("Missing release-area columns: " + ", ".join(sorted(missing)))

    rows = []
    for date, day in scenarios.groupby("date"):
        n = len(day)
        if n == 0:
            continue
        for _, scenario in day.iterrows():
            for _, area in release_areas.iterrows():
                sn = natural_stability_index(
                    scenario["shear_strength_kpa"], scenario["density_kg_m3"],
                    scenario["slab_depth_slope_normal_m"], area["mean_slope_deg"]
                )
                p_release = release_weight_from_stability(sn, s50=s50, sigma_s=sigma_s)
                rows.append({
                    "date": str(date), "scenario_key": str(scenario["scenario_key"]).lower(),
                    "release_id": int(area["release_id"]), "natural_stability_index": sn,
                    "release_weight": p_release, "contribution": p_release / n,
                })

    raw = pd.DataFrame(rows)
    grouped = raw.groupby(["date", "scenario_key", "release_id"], as_index=False).agg(weight=("contribution", "sum"))
    return grouped, raw


def _simulation_index(folder):
    index = {"core": {}, "cloud": {}}
    for path in Path(folder).rglob("*.tif"):
        kind = raster_kind(path.name)
        key = extract_scenario_key(path.name)
        rid = release_id_from_name(path.name)
        if kind and key and rid is not None:
            index[kind].setdefault((key, rid), []).append(path)
    return index


def _one_map(day_weights, simulation_files, kind, core_threshold_m, cloud_threshold_kpa):
    product_not_hit = None
    reference_profile = None
    for _, row in day_weights.iterrows():
        pair = (row["scenario_key"], int(row["release_id"]))
        paths = simulation_files.get(pair)
        if not paths:
            raise FileNotFoundError(f"Missing {kind} simulation for scenario={pair[0]}, release_id={pair[1]}")
        hit_any = None
        for path in paths:
            array, profile = read_raster(path)
            if product_not_hit is None:
                product_not_hit = np.ones(array.shape, dtype=np.float32)
                reference_profile = profile
            else:
                ensure_same_grid(reference_profile, profile, path)
            hit = hit_indicator(array, kind, core_threshold_m, cloud_threshold_kpa)
            hit_any = hit if hit_any is None else np.maximum(hit_any, hit)
        product_not_hit *= 1.0 - float(row["weight"]) * hit_any
    return 1.0 - product_not_hit, reference_profile


def create_stability_maps(scenarios, release_areas, simulation_folder, results_dir, core_threshold_m=0.10, cloud_threshold_kpa=0.5, s50=1.5, sigma_s=0.25):
    weights, diagnostics = create_stability_weights(scenarios, release_areas, s50=s50, sigma_s=sigma_s)
    index = _simulation_index(simulation_folder)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    weights.to_csv(results_dir / "stability_weights.csv", index=False)
    diagnostics.to_csv(results_dir / "stability_diagnostics.csv", index=False)
    outputs = []
    for date, day_weights in weights.groupby("date"):
        safe_date = str(date).replace("-", "")
        for kind in ("core", "cloud"):
            probability, profile = _one_map(day_weights, index[kind], kind, core_threshold_m, cloud_threshold_kpa)
            out = results_dir / f"{safe_date}_{kind}_stability_probability.tif"
            write_raster(out, probability, profile)
            outputs.append(out)
    return weights, outputs
