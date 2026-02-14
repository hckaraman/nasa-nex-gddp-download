"""nex-gddp: Download NASA NEX-GDDP-CMIP6 climate projection data."""

from .downloader import download
from .models import (
    MODELS,
    SCENARIOS,
    VARIABLES,
    list_models,
    list_scenarios,
    list_variables,
)

__version__ = "0.1.0"
__all__ = [
    "download",
    "list_models",
    "list_scenarios",
    "list_variables",
    "MODELS",
    "SCENARIOS",
    "VARIABLES",
]
