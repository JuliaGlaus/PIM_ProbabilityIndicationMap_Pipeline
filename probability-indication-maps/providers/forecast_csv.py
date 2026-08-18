import pandas as pd


def get_forecast_data(path):
    df = pd.read_csv(path)
    required = {"date", "station", "new_snow_cm"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError("Missing forecast columns: " + ", ".join(sorted(missing)))
    out = {}
    for _, row in df.iterrows():
        out.setdefault(str(row["date"]), {})
        out[str(row["date"])][str(row["station"])] = float(row["new_snow_cm"])
    return out
