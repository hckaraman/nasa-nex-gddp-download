"""Command-line interface for nex-gddp."""

from __future__ import annotations

import argparse
import sys

from .downloader import download
from .models import list_models, list_scenarios, list_variables


def _parse_years(value: str) -> list[int]:
    """Parse year spec like '2020', '2020-2050', or '2020,2025,2030'."""
    if "-" in value and "," not in value:
        parts = value.split("-")
        if len(parts) == 2:
            return list(range(int(parts[0]), int(parts[1]) + 1))
    if "," in value:
        return [int(y.strip()) for y in value.split(",")]
    return [int(value)]


def _parse_bbox(value: str) -> tuple[float, float, float, float]:
    """Parse bbox string like 'west,south,east,north'."""
    parts = [float(x.strip()) for x in value.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("bbox must have 4 values: west,south,east,north")
    return (parts[0], parts[1], parts[2], parts[3])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="nex-gddp",
        description="Download NASA NEX-GDDP-CMIP6 climate projection data.",
    )
    sub = parser.add_subparsers(dest="command")

    # --- download ---
    dl = sub.add_parser("download", help="Download climate data files")
    dl.add_argument(
        "--variable", "-v",
        nargs="+", required=True,
        help="Variable(s) to download (e.g. tasmin tasmax pr)",
    )
    dl.add_argument(
        "--years", "-y",
        required=True,
        help="Year(s): single (2020), range (2020-2050), or comma-separated (2020,2025)",
    )
    dl.add_argument(
        "--models", "-m",
        nargs="+", default=None,
        help="Model name(s). Omit to download all models.",
    )
    dl.add_argument(
        "--scenario", "-s",
        nargs="+", default=["ssp245"],
        help="SSP scenario(s) (default: ssp245)",
    )
    dl.add_argument(
        "--bbox", "-b",
        type=_parse_bbox, default=None,
        help="Bounding box as west,south,east,north (e.g. 26.2,36.3,30.0,39.4)",
    )
    dl.add_argument(
        "--output", "-o",
        default="./data",
        help="Output directory (default: ./data)",
    )
    dl.add_argument(
        "--workers", "-w",
        type=int, default=5,
        help="Max concurrent downloads (default: 5)",
    )

    # --- list-models ---
    sub.add_parser("list-models", help="List available climate models")

    # --- list-variables ---
    sub.add_parser("list-variables", help="List available variables")

    # --- list-scenarios ---
    sub.add_parser("list-scenarios", help="List available SSP scenarios")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "list-models":
        for m in list_models():
            print(m)

    elif args.command == "list-variables":
        for v in list_variables():
            print(v)

    elif args.command == "list-scenarios":
        for s in list_scenarios():
            print(s)

    elif args.command == "download":
        years = _parse_years(args.years)
        download(
            variables=args.variable,
            years=years,
            models=args.models,
            scenarios=args.scenario,
            bbox=args.bbox,
            output_dir=args.output,
            max_workers=args.workers,
        )


if __name__ == "__main__":
    main()
