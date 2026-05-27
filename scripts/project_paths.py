"""Shared project paths for direct script execution from scripts/."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_OSM_DIR = ROOT_DIR / "raw_osm"
CSV_DIR = ROOT_DIR / "csv"
OUTPUT_DIR = ROOT_DIR / "output"
