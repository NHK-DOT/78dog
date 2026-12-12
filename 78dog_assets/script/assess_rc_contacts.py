"""Summarize physical contact evidence from one RC single-obstacle attempt."""

import argparse
from collections import defaultdict
import csv
import gzip
import json
from pathlib import Path


LEGS = ("FL", "FR", "RL", "RR")
WHEELS = dict(zip(("左前轮", "右前轮", "左后轮", "右后轮"), LEGS))
# World coordinates of the V2.0 layout in model/courses/Robocon2027.xml.
X_BOUNDS = {"stones": (2.825, 6.325), "bridge": (-3.50, -0.50), "tires": (-2.95, -0.75)}
TOP_Z = {"stepping_stones": 0.1, "platform_02": 0.1, "platform_03": 0.1,
         "platform_04": 0.1, "high_wall_00": 0.3, "platform_08": 0.36,
         "platform_09": 0.36, "stairs_07_01": 0.24, "stairs_07_00": 0.12}


def in_pit(x, y):
    return (-6.38 <= x <= -4.38 and 1.38 <= y <= 2.38
            or -6.38 <= x <= -5.38 and 0.38 <= y <= 1.38)


def in_traversal(stage, centers):
    # Conservative witness for a violation: ignore all mixed entry/exit steps.
    if stage in X_BOUNDS:
        lo, hi = X_BOUNDS[stage]
        return all(lo < x < hi for x, _, _ in centers)
    if stage == "pit":
        return all(x < -4.38 and y > 0.38 for x, y, _ in centers)
    return stage == "ravine"


def forbidden_floor(stage, x, y):
    if stage == "tires":
        return not (-2.95 <= x <= -0.75 and -2.38 <= y <= -1.28)
    if stage == "pit":
        return not in_pit(x, y)
    if stage == "ravine":
        return -5.58 < x < -5.22 and -2.37 < y < -1.57
    return stage in ("stones", "bridge")


def summarize(stage, path):
    first_touch = {}
    touched_by = defaultdict(set)
    top_wheels = defaultdict(set)
    planes = {"wall": [1.2], "gantry": [0.58, 1.0, 1.42]}.get(stage, [])
    crossings = {plane: {} for plane in planes}
    prev = None
    violation = None
    max_ground = 0
    max_peak = {}
    step = None
    last_t = None
    samples = 0
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            t = float(row["time_s"])
            if last_t is not None:
                if step is None:
                    step = t - last_t
                if abs(t - last_t - step) > 1e-7 or step <= 0:
                    raise ValueError(f"Nonuniform contact samples at {t}")
            last_t = t
            samples += 1
            centers = [[float(row[f"{leg}_{a}"]) for a in "xyz"] for leg in LEGS]
            for plane in planes:
                for i, (x, y, z) in enumerate(centers):
                    if prev and prev[i][0] < plane <= x and LEGS[i] not in crossings[plane]:
                        crossings[plane][LEGS[i]] = [t, y, z]
            prev = centers
            during = in_traversal(stage, centers)
            ground = {}
            for body, field, x, y, z, nx, ny, nz, force in json.loads(row["contacts_json"]):
                if force <= 0:
                    continue
                wheel = WHEELS.get(body)
                if field in ("arena", "ground"):
                    if wheel and during and forbidden_floor(stage, x, y):
                        ground[wheel] = [x, y, z]
                    continue
                if field.startswith(("wood_", "gravel_")):
                    field = field.split("_")[0]
                elif stage == "tires" and -2.95 <= x <= -0.75 and -2.38 <= y <= -1.28:
                    field = "tire_array"
                first_touch.setdefault(field, t)
                touched_by[field].add(wheel or body)
                max_peak[field] = max(force, max_peak.get(field, 0))
                target_z = TOP_Z.get("stepping_stones" if field.startswith("stepping_stones_") else field)
                # Require a near-vertical supporting normal and a point on the nominal top face.
                if wheel and target_z is not None and nz > 0.95 and abs(z - target_z) <= 0.005:
                    top_wheels[field].add(wheel)
            max_ground = max(max_ground, len(ground))
            if len(ground) >= 2 and violation is None:
                violation = {"time_s": t, "wheel_points": ground}
    return {"stage": stage, "samples": samples, "step_s": step, "last_time_s": last_t,
            "first_loaded_contact_s": first_touch,
            "touching_links": {k: sorted(v) for k, v in touched_by.items()},
            "wheel_top_faces": {k: sorted(v) for k, v in top_wheels.items()},
            "max_simultaneous_forbidden_ground_wheels_interior": max_ground,
            "first_two_wheels_on_forbidden_ground": violation,
            "first_forward_wheel_plane_crossing_t_y_z": crossings,
            "peak_single_contact_normal_N": max_peak}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stones", "wall", "bridge", "pit", "ravine", "tires", "gantry"))
    parser.add_argument("contacts", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.stage, args.contacts), ensure_ascii=False, indent=2))
