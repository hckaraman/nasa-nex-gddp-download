"""NASA NEX-GDDP-CMIP6 model registry and metadata."""

# Model registry: model name -> {variant, grid, calendar}
# calendar: "360_day" for models using a 360-day calendar, "standard" otherwise
MODELS = {
    "ACCESS-CM2": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "ACCESS-ESM1-5": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "BCC-CSM2-MR": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "CanESM5": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "CESM2": {"variant": "r4i1p1f1", "grid": "gn", "calendar": "standard"},
    "CESM2-WACCM": {"variant": "r3i1p1f1", "grid": "gn", "calendar": "standard"},
    "CMCC-CM2-SR5": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "CMCC-ESM2": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "CNRM-CM6-1": {"variant": "r1i1p1f2", "grid": "gr", "calendar": "standard"},
    "CNRM-ESM2-1": {"variant": "r1i1p1f2", "grid": "gr", "calendar": "standard"},
    "EC-Earth3": {"variant": "r1i1p1f1", "grid": "gr", "calendar": "standard"},
    "EC-Earth3-Veg-LR": {"variant": "r1i1p1f1", "grid": "gr", "calendar": "standard"},
    "FGOALS-g3": {"variant": "r3i1p1f1", "grid": "gn", "calendar": "standard"},
    "GFDL-CM4": {"variant": "r1i1p1f1", "grid": "gr1", "calendar": "standard"},
    "GFDL-ESM4": {"variant": "r1i1p1f1", "grid": "gr1", "calendar": "standard"},
    "GISS-E2-1-G": {"variant": "r1i1p1f2", "grid": "gn", "calendar": "standard"},
    "HadGEM3-GC31-LL": {"variant": "r1i1p1f3", "grid": "gn", "calendar": "360_day"},
    "HadGEM3-GC31-MM": {"variant": "r1i1p1f3", "grid": "gn", "calendar": "360_day"},
    "IITM-ESM": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "INM-CM4-8": {"variant": "r1i1p1f1", "grid": "gr1", "calendar": "standard"},
    "INM-CM5-0": {"variant": "r1i1p1f1", "grid": "gr1", "calendar": "standard"},
    "IPSL-CM6A-LR": {"variant": "r1i1p1f1", "grid": "gr", "calendar": "standard"},
    "KACE-1-0-G": {"variant": "r1i1p1f1", "grid": "gr", "calendar": "360_day"},
    "KIOST-ESM": {"variant": "r1i1p1f1", "grid": "gr1", "calendar": "standard"},
    "MIROC-ES2L": {"variant": "r1i1p1f2", "grid": "gn", "calendar": "standard"},
    "MIROC6": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "MPI-ESM1-2-HR": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "MPI-ESM1-2-LR": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "MRI-ESM2-0": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "NESM3": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "NorESM2-LM": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "NorESM2-MM": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "TaiESM1": {"variant": "r1i1p1f1", "grid": "gn", "calendar": "standard"},
    "UKESM1-0-LL": {"variant": "r1i1p1f2", "grid": "gn", "calendar": "360_day"},
}

SCENARIOS = ["historical", "ssp126", "ssp245", "ssp370", "ssp585"]

VARIABLES = [
    "hurs",     # Near-Surface Relative Humidity
    "huss",     # Near-Surface Specific Humidity
    "pr",       # Precipitation
    "rlds",     # Surface Downwelling Longwave Radiation
    "rsds",     # Surface Downwelling Shortwave Radiation
    "sfcWind",  # Near-Surface Wind Speed
    "tas",      # Daily Mean Near-Surface Air Temperature
    "tasmax",   # Daily Maximum Near-Surface Air Temperature
    "tasmin",   # Daily Minimum Near-Surface Air Temperature
]


def get_time_end(year: int, model: str) -> str:
    """Return the last timestamp of the year for the given model's calendar."""
    cal = MODELS.get(model, {}).get("calendar", "standard")
    if cal == "360_day":
        return f"{year}-12-30T12:00:00Z"
    return f"{year}-12-31T12:00:00Z"


def list_models() -> list[str]:
    """Return sorted list of available model names."""
    return sorted(MODELS.keys())


def list_variables() -> list[str]:
    """Return list of available variables."""
    return list(VARIABLES)


def list_scenarios() -> list[str]:
    """Return list of available scenarios."""
    return list(SCENARIOS)
