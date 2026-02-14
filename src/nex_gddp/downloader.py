"""Core download logic for NASA NEX-GDDP-CMIP6 data."""

from __future__ import annotations

import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Union

import requests

from .models import MODELS, SCENARIOS, VARIABLES, get_time_end

BASE_URL = "https://ds.nccs.nasa.gov/thredds/ncss/grid/AMES/NEX/GDDP-CMIP6"


def _safe_get(url: str, params: dict, max_retries: int = 5) -> requests.Response | None:
    """GET with retries and exponential backoff. Returns None on permanent failure."""
    for attempt in range(max_retries):
        try:
            r = requests.get(url, params=params, stream=True, timeout=180)
            if r.status_code == 200:
                return r
            if r.status_code in (400, 404):
                print(f"  [skip] HTTP {r.status_code} – not available")
                return None
            print(f"  [warn] HTTP {r.status_code} on attempt {attempt + 1}")
        except requests.exceptions.RequestException as e:
            print(f"  [warn] Request error: {e}")

        if attempt < max_retries - 1:
            wait = 2 ** attempt + random.random()
            print(f"  [wait] Retrying in {wait:.1f}s...")
            time.sleep(wait)

    return None


def _download_single(
    year: int,
    model: str,
    variant: str,
    grid: str,
    scenario: str,
    variable: str,
    bbox: tuple[float, float, float, float] | None,
    output_dir: Path,
) -> Path | None:
    """Download a single year/model/variable NetCDF file. Returns saved path or None."""
    url = (
        f"{BASE_URL}/{model}/{scenario}/{variant}/{variable}/"
        f"{variable}_day_{model}_{scenario}_{variant}_{grid}_{year}_v2.0.nc"
    )

    west, south, east, north = bbox if bbox else (-180, -90, 180, 90)

    for accept_fmt in ("netcdf3", "netcdf4"):
        params = {
            "var": variable,
            "north": north,
            "west": west,
            "east": east,
            "south": south,
            "horizStride": 1,
            "time_start": f"{year}-01-01T12:00:00Z",
            "time_end": get_time_end(year, model),
            "accept": accept_fmt,
        }

        print(f"  Downloading {model} {variable} {year} ({grid}, {accept_fmt})...")
        r = _safe_get(url, params=params)
        if r is None:
            continue

        fname = output_dir / f"{variable}_{model}_{variant}_{grid}_{year}.nc"
        tmp = fname.with_suffix(".nc.part")

        try:
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(8192):
                    if chunk:
                        f.write(chunk)
            tmp.rename(fname)
            print(f"  Saved {fname}")
            return fname
        except Exception as e:
            print(f"  [error] Writing {fname}: {e}")
            if tmp.exists():
                tmp.unlink()

    time.sleep(random.uniform(1, 3))
    return None


def _normalize_list(value, allowed=None, name="value"):
    """Normalize a single value or list, validating against allowed values."""
    if isinstance(value, str) or not hasattr(value, "__iter__"):
        value = [value]
    else:
        value = list(value)
    if allowed:
        for v in value:
            if v not in allowed:
                raise ValueError(f"Unknown {name} '{v}'. Available: {sorted(allowed)}")
    return value


def download(
    variables: Union[str, list[str]],
    years: Union[int, range, list[int]],
    models: Union[str, list[str], None] = None,
    scenarios: Union[str, list[str]] = "ssp245",
    bbox: tuple[float, float, float, float] | None = None,
    output_dir: Union[str, Path] = "./data",
    max_workers: int = 5,
) -> list[Path]:
    """Download NASA NEX-GDDP-CMIP6 data.

    Args:
        variables: Variable name(s) to download (e.g. "tasmin", ["tasmin", "tasmax"]).
        years: Year(s) to download. Single int, range, or list.
        models: Model name(s). None means all 34 models.
        scenarios: SSP scenario(s) (e.g. "ssp245", ["ssp245", "ssp585"]).
        bbox: Bounding box as (west, south, east, north). None for global.
        output_dir: Base output directory.
        max_workers: Number of concurrent download threads.

    Returns:
        List of paths to successfully downloaded files.
    """
    # Normalize inputs
    variables = _normalize_list(variables, VARIABLES, "variable")
    scenarios = _normalize_list(scenarios, SCENARIOS, "scenario")
    years = _normalize_list(years)

    if models is None:
        model_names = list(MODELS.keys())
    else:
        model_names = _normalize_list(models, MODELS, "model")

    # Validate bbox
    if bbox is not None:
        if len(bbox) != 4:
            raise ValueError("bbox must be (west, south, east, north)")
        w, s, e, n = bbox
        if not (-180 <= w <= 180 and -180 <= e <= 180):
            raise ValueError("Longitude must be between -180 and 180")
        if not (-90 <= s <= 90 and -90 <= n <= 90):
            raise ValueError("Latitude must be between -90 and 90")

    output_dir = Path(output_dir)
    downloaded: list[Path] = []

    for model_name in model_names:
        info = MODELS[model_name]
        variant = info["variant"]
        grid = info["grid"]

        for scenario in scenarios:
            for variable in variables:
                target_dir = output_dir / model_name / scenario / variable
                target_dir.mkdir(parents=True, exist_ok=True)

                print(f"\n=== {model_name} / {scenario} / {variable} ===")

                futures = {}
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    for year in years:
                        fut = executor.submit(
                            _download_single,
                            year, model_name, variant, grid,
                            scenario, variable, bbox, target_dir,
                        )
                        futures[fut] = year

                    for fut in as_completed(futures):
                        try:
                            result = fut.result()
                            if result:
                                downloaded.append(result)
                        except Exception as e:
                            print(f"  [error] {model_name} year {futures[fut]}: {e}")

                print(f"  Finished {model_name} / {scenario} / {variable}")

    print(f"\nDone. {len(downloaded)} files downloaded.")
    return downloaded
