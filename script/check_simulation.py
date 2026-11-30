"""Check the repaired import and run a passive ground-contact smoke test."""

from pathlib import Path

import mujoco
import numpy as np


MODEL_DIR = Path(__file__).resolve().parents[1] / "model"
WHEELS = {"左前轮", "右前轮", "左后轮", "右后轮"}
STEPS = 1000


def main() -> None:
    repaired = mujoco.MjModel.from_xml_path(str(MODEL_DIR / "robot_fixed.urdf"))
    robot_counts = (repaired.nbody - 1, repaired.njnt, repaired.nmesh)
    if robot_counts != (17, 16, 665):
        raise RuntimeError(f"Unexpected import counts (links, joints, meshes): {robot_counts}")
    print(f"MuJoCo {mujoco.__version__}: 17 links, 16 joints, 665 meshes imported")

    model = mujoco.MjModel.from_xml_path(str(MODEL_DIR / "scene.xml"))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    if data.ncon:
        raise RuntimeError(f"Unexpected contacts at reset: {data.ncon}")
    ground = model.geom("ground").id
    touched_wheels = set()
    for step in range(STEPS):
        mujoco.mj_step(model, data)
        if not (np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()):
            raise RuntimeError(f"Non-finite state at step {step + 1}")
        for contact in data.contact:
            geom1, geom2 = contact.geom
            if ground in (geom1, geom2):
                robot_geom = geom2 if geom1 == ground else geom1
                body = model.body(model.geom_bodyid[robot_geom]).name
                if body in WHEELS:
                    touched_wheels.add(body)

    expected_time = STEPS * model.opt.timestep
    if not np.isclose(data.time, expected_time) or np.any(data.warning.number):
        raise RuntimeError(f"Simulation reset or raised a warning at t={data.time:.3f}")
    if touched_wheels != WHEELS:
        raise RuntimeError(f"No floor contact for {', '.join(sorted(WHEELS - touched_wheels))}")
    print(f"PASS: {STEPS} steps ({data.time:.3f} s), all four wheels contacted the floor")


if __name__ == "__main__":
    main()
