"""
03_to_refinery.py
-----------------
Convert the generated graph model CSVs into a Refinery (.refinery) file.
"""

import csv
import math
import re
from pathlib import Path

from project_paths import CSV_DIR, OUTPUT_DIR

from sections.math_section import build_math_section
from sections.observation_section import build_observations_section
from sections.schema_section import build_schema_section

DATA_DIR = CSV_DIR
OUT_DIR = OUTPUT_DIR
OUT_DIR.mkdir(exist_ok=True)


def read_csv(
    path: Path,
) -> list[dict]:
    with open(path) as f:
        return list(csv.DictReader(f))


def safe_id(
    raw: str,
) -> str:
    """Turn an arbitrary string into a valid Refinery identifier."""
    s = re.sub(r"[^a-zA-Z0-9_]", "_", raw)
    if s and s[0].isdigit():
        s = "_" + s
    return s


def block(
    title: str,
    lines: list[str],
) -> str:
    sep = "/" * 60
    return f"\n{sep}\n// {title}\n{sep}\n" + "\n".join(lines) + "\n"


def escape_string(
    value: str,
) -> str:
    """Escape a string for use in Refinery string literals."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def parse_geometry_points(
    value: str,
) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for pair in value.split(";"):
        x_text, y_text = pair.split(",", 1)
        points.append((float(x_text), float(y_text)))
    return points


def format_interval(
    center: float,
    half_width: float,
) -> str:
    return f"{center - half_width:.3f}..{center + half_width:.3f}"


def road_geometry_summary(
    road: dict,
) -> dict[str, float]:
    points = parse_geometry_points(road["geometry"])
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    start_x, start_y = points[0]
    end_x, end_y = points[-1]
    dx = end_x - start_x
    dy = end_y - start_y
    length = math.hypot(dx, dy)
    if length == 0.0:
        dir_x, dir_y = 1.0, 0.0
    else:
        dir_x, dir_y = dx / length, dy / length
    return {
        "min_x": min(xs),
        "max_x": max(xs),
        "min_y": min(ys),
        "max_y": max(ys),
        "mid_x": sum(xs) / len(xs),
        "mid_y": sum(ys) / len(ys),
        "dir_x": dir_x,
        "dir_y": dir_y,
    }


def read_test_case_snippet(path: Path) -> list[str]:
    """Read a plain text snippet file and return its lines."""
    if not path.exists():
        raise FileNotFoundError(path)
    text = path.read_text(encoding="utf-8")
    return [line.rstrip() for line in text.splitlines()]


def convert_model_a(
    junctions: list[dict],
    roads: list[dict],
    edges: list[dict],
    extra_sections: list[tuple[str, list[str]]] | None = None,
) -> str:
    """Convert the requested Junction--Road--Junction model."""
    sections: list[str] = []

    schema_lines = build_schema_section().splitlines()
    sections.append(block("Schema section", schema_lines))

    junction_lines = []
    for j in junctions:
        jid = safe_id(j["node_id"])
        junction_lines.append(f"Junction({jid}).")
        junction_lines.append(f"    x({jid}): {j['x']}.")
        junction_lines.append(f"    y({jid}): {j['y']}.")
        junction_lines.append(f"    degree({jid}): {j['degree']}.")
        junction_lines.append("")
    sections.append(block("Junction instances", junction_lines))

    road_lines = []
    for road in roads:
        rid = safe_id(road["node_id"])
        road_lines.append(f"Road({rid}).")
        road_lines.append(
            f"    originalWayId({rid}): \"{escape_string(road['original_way_id'])}\"."
        )
        road_lines.append(f"    name({rid}): \"{escape_string(road['name'])}\".")
        road_lines.append(f"    highway({rid}): \"{escape_string(road['highway'])}\".")
        road_lines.append(f"    lanes({rid}): {road['lanes']}.")
        road_lines.append(f"    maxspeed({rid}): {road['maxspeed']}.")
        road_lines.append(f"    length({rid}): {road['length']}.")
        road_lines.append(f"    rx({rid}): {road['rx']}.")
        road_lines.append(f"    ry({rid}): {road['ry']}.")
        road_lines.append(f"    pointCount({rid}): {road['point_count']}.")
        road_lines.append(
            f"    geometry({rid}): \"{escape_string(road['geometry'])}\"."
        )
        road_lines.append("")
    sections.append(block("Road instances", road_lines))

    relation_lines = []
    for edge in edges:
        road_id = safe_id(edge["source"])
        junction_id = safe_id(edge["target"])
        relation_lines.append(f"{edge['kind']}({road_id}, {junction_id}).")
    relation_lines.append("")
    relation_lines.append("default !startsAt(*,*).")
    relation_lines.append("default !endsAt(*,*).")
    relation_lines.append("")
    sections.append(block("Road-junction relations", relation_lines))

    if extra_sections:
        for title, lines in extra_sections:
            sections.append(block(title, lines))

    observation_lines = build_observations_section().splitlines()
    sections.append(block("Observation rules", observation_lines))

    math_lines = build_math_section().splitlines()
    sections.append(block("Math section", math_lines))

    return "\n".join(sections)


def main():
    print("=== Step 4: Convert to Refinery ===")

    a_junctions = read_csv(DATA_DIR / "model_a_junctions.csv")
    a_roads = read_csv(DATA_DIR / "model_a_roads.csv")
    a_edges = read_csv(DATA_DIR / "model_a_edges.csv")
    a_text = convert_model_a(
        junctions=a_junctions,
        roads=a_roads,
        edges=a_edges,
    )
    output_dir = OUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    out_a = output_dir / "model_a_roads_as_nodes.refinery"
    out_a.write_text(a_text)
    print(f"  Wrote -> {out_a}")

    test_dir = Path(__file__).resolve().parent / "test_cases"
    cases = [
        (
            "model_a_test_case_RT1.refinery",
            "RT1-clear.txt",
            "Test case: clear observation",
        ),
        (
            "model_a_test_case_RT2.refinery",
            "RT2-collision_2_cars.txt",
            "Test case: collision on one lane",
        ),
        (
            "model_a_test_case_RT3.refinery",
            "RT3-collision_car_and_ego.txt",
            "Test case: collision between car and ego",
        ),
        (
            "model_a_test_case_RT4.refinery",
            "RT4-sign_conflict.txt",
            "Test case: conflicting sign classes",
        ),
        (
            "model_a_test_case_S1.refinery",
            "S1-2_signs_1_car.txt",
            "Test case: two signs observed by one car",
        ),
        (
            "model_a_test_case_S2.refinery",
            "S2-observation_OSM_mismatch.txt",
            "Test case: observation mismatch with OSM data",
        ),
        (
            "model_a_test_case_S3.refinery",
            "S3-car_observes_ts.txt",
            "Test case: car observes traffic sign",
        ),
        (
            "model_a_test_case_S4.refinery",
            "S4-just_car.txt",
            "Test case: just a car, no signs observed",
        ),
    ]

    for file_name, snippet_name, title in cases:
        snippet_path = test_dir / snippet_name
        try:
            snippet_lines = read_test_case_snippet(path=snippet_path)
        except FileNotFoundError:
            print(f"  Skipping {file_name}: missing snippet {snippet_path}")
            continue

        extra_sections = [(title, snippet_lines)]

        case_text = convert_model_a(
            junctions=a_junctions,
            roads=a_roads,
            edges=a_edges,
            extra_sections=extra_sections,
        )
        case_path = output_dir / file_name
        case_path.write_text(case_text)
        print(f"  Wrote -> {case_path}")


if __name__ == "__main__":
    main()
