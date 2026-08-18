from pathlib import Path
import re
import pandas as pd

SCENARIO_RE = re.compile(r"s(?P<height>\d{3})t(?P<temp>\d{3})", re.IGNORECASE)


def load_scenarios(path):
    df = pd.read_csv(path)
    required = {"date", "station", "scenario_type", "scenario_key", "fracture_depth_cm", "temperature_c"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError("Missing scenario columns: " + ", ".join(sorted(missing)))
    df["scenario_key"] = df["scenario_key"].astype(str).str.lower()
    return df


def scenario_key(fracture_depth_cm, temperature_c):
    height = int((float(fracture_depth_cm) + 5.0) // 10.0) * 10
    temp = int(abs(round(float(temperature_c))) * 10)
    return f"s{height:03d}t{temp:03d}"


def extract_scenario_key(filename):
    match = SCENARIO_RE.search(Path(filename).stem)
    if match:
        return match.group(0).lower()

    parts = Path(filename).stem.split("_")
    if len(parts) < 3 or not parts[1].isdigit():
        return None

    height = int(parts[1])
    temp_digits = "".join(c for c in parts[2] if c.isdigit())
    if not temp_digits:
        return None

    temp = int(temp_digits) * 10 if len(temp_digits) == 1 else int(temp_digits[-3:])
    return f"s{height:03d}t{temp:03d}"
