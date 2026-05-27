**Overview**
- **Description**: Pipeline that fetches a small OpenStreetMap extract, parses and caches roads/nodes, builds a graph model, and converts it to a Refinery (.refinery) file.

**Prerequisites**
- **Python**: 3.9 or newer.
- **Run from project root**: commands assume your current directory is the repository root.

**Quick run (recommended)**
- **Run full pipeline with a center/radius:**

```bash
python main.py --center-lat 47.4979 --center-lon 19.0402 --radius-m 300
```

- **Run full pipeline with a bbox:**

```bash
python main.py --bbox 47.4950,19.0380,47.5000,19.0520
```

- **Skip fetching (reuse existing cached files):**

```bash
python main.py --skip-fetch
```

- **Skip fetching but still extract a smaller scenario (provide geo args):**

```bash
python main.py --skip-fetch --bbox 47.4950,19.0380,47.5000,19.0520
```

**Notes on skip flags**
- `--skip-fetch`: do not run `scripts/00_fetch_osm.py`; useful when `raw_osm/raw_osm.json` already exists.
- `--skip-extract`: do not run `scripts/02_extract_scenario.py`; useful when you want to keep the cached `csv/nodes.csv`, `csv/roads.csv`, and `csv/junctions.csv`.

**Run steps individually**
- Fetch raw OSM (writes `raw_osm/raw_osm.json`):

```bash
python scripts/00_fetch_osm.py --bbox 47.4950,19.0380,47.5000,19.0520
```

- Parse & cache (reads `raw_osm/raw_osm.json`, writes `csv/cache_*.csv` and `csv/*.csv`):

```bash
python scripts/01_parse_osm.py
```

- Extract scenario (writes `csv/nodes.csv`, `csv/roads.csv`, `csv/junctions.csv`):

```bash
python scripts/02_extract_scenario.py --bbox 47.4950,19.0380,47.5000,19.0520
```

- Build graph models (reads `csv/*.csv`, writes `csv/model_a_*.csv`):

```bash
python scripts/02_build_models.py
```

- Convert to Refinery (reads `csv/model_a_*.csv`, writes `output/*.refinery`):

```bash
python scripts/03_to_refinery.py
```

**Primary outputs**
- Cached CSVs: [csv](csv)
- Final Refinery file: [output](output) (e.g. `model_a_roads_as_nodes.refinery`)

**Helpful links**
- Runner: [main.py](main.py)
- Scripts: [scripts/00_fetch_osm.py](scripts/00_fetch_osm.py), [scripts/01_parse_osm.py](scripts/01_parse_osm.py), [scripts/02_extract_scenario.py](scripts/02_extract_scenario.py), [scripts/02_build_models.py](scripts/02_build_models.py), [scripts/03_to_refinery.py](scripts/03_to_refinery.py)

If you'd like, I can also add a short example `venv` setup or a small convenience Makefile. 
