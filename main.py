"""Run the OSM to Refinery pipeline scripts sequentially from the project root."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT_DIR / "scripts"


def run_step(
    script_name: str,
    args: list[str],
) -> None:
    script_path = SCRIPTS_DIR / script_name
    command = [sys.executable, str(script_path), *args]
    print(f"\n=== Running {script_name} ===")
    subprocess.run(command, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run all pipeline scripts in order.",
    )
    parser.add_argument("--center-lat", type=float)
    parser.add_argument("--center-lon", type=float)
    parser.add_argument("--radius-m", type=float, default=300)
    parser.add_argument("--bbox", help="south,west,north,east")
    parser.add_argument(
        "--skip-fetch",
        action="store_true",
        help="Skip scripts/00_fetch_osm.py and reuse existing raw_osm/raw_osm.json.",
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="Skip scripts/02_extract_scenario.py and use full cached area.",
    )
    return parser.parse_args()


def build_geo_args(args: argparse.Namespace) -> list[str]:
    if args.bbox:
        return ["--bbox", args.bbox]

    if args.center_lat is not None and args.center_lon is not None:
        return [
            "--center-lat",
            str(args.center_lat),
            "--center-lon",
            str(args.center_lon),
            "--radius-m",
            str(args.radius_m),
        ]

    raise SystemExit("Provide either --bbox or --center-lat/--center-lon.")


def main() -> None:
    args = parse_args()
    geo_args: list[str] = []
    if args.bbox or (args.center_lat is not None and args.center_lon is not None):
        geo_args = build_geo_args(args)

    if not geo_args and not args.skip_fetch:
        raise SystemExit("Provide either --bbox or --center-lat/--center-lon.")

    if not geo_args and args.skip_fetch and not args.skip_extract:
        print(
            "No geo input provided; skipping scenario extraction and reusing existing csv/*.csv."
        )
        args.skip_extract = True

    try:
        if not args.skip_fetch:
            run_step("00_fetch_osm.py", geo_args)

        run_step("01_parse_osm.py", [])

        if not args.skip_extract:
            run_step("02_extract_scenario.py", geo_args)

        run_step("02_build_models.py", [])
        run_step("03_to_refinery.py", [])
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error

    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    main()
