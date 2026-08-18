from pathlib import Path
import re
import numpy as np
import rasterio

CORE_NAMES = ("maxcoreheight",)
CLOUD_NAMES = ("maxpowderpress", "maxpressure")
RELEASE_ID_RE = re.compile(r"(?:^|_)r(?P<rid>\d+)(?:_|$)", re.IGNORECASE)


def raster_kind(name):
    lower = name.lower()
    if any(token in lower for token in CORE_NAMES):
        return "core"
    if any(token in lower for token in CLOUD_NAMES):
        return "cloud"
    return None


def release_id_from_name(name):
    match = RELEASE_ID_RE.search(Path(name).stem)
    return int(match.group("rid")) if match else None


def read_raster(path):
    with rasterio.open(path) as src:
        array = src.read(1).astype(np.float32)
        profile = src.profile.copy()
        nodata = src.nodata
    if nodata is not None:
        array[array == nodata] = np.nan
    return array, profile


def hit_indicator(array, kind, core_threshold_m=0.10, cloud_threshold_kpa=0.5):
    if kind == "core":
        return (array >= core_threshold_m).astype(np.float32)
    if kind == "cloud":
        return (array >= cloud_threshold_kpa).astype(np.float32)
    raise ValueError(f"Unknown raster kind: {kind}")


def ensure_same_grid(reference_profile, profile, path):
    keys = ("height", "width", "transform", "crs")
    if any(reference_profile.get(k) != profile.get(k) for k in keys):
        raise ValueError(f"Raster grid differs from reference: {path}")


def write_raster(path, array, profile):
    out = profile.copy()
    out.update(dtype="float32", count=1, nodata=0.0, compress="deflate")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", **out) as dst:
        dst.write(array.astype(np.float32), 1)
