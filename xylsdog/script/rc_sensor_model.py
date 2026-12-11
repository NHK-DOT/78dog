"""Keep CAD compilation allocations out of the steady-state perception process."""

import hashlib
import os
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET

import mujoco

from run_rc_course import COURSE, CourseRobot
from run_mujoco_demo import SCENE


def cached_ramp_robot():
    here = Path(__file__).parent
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "rc78-dashboard"
    cache.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(mujoco.__version__.encode())
    inputs = [Path(__file__), here / "run_mujoco_demo.py", here / "run_rc_course.py", SCENE, COURSE]
    for xml in (SCENE, COURSE):
        inputs.extend(xml.parent / node.attrib["file"] for node in ET.parse(xml).iter() if "file" in node.attrib)
    for path in inputs:
        digest.update(path.read_bytes())
    snapshot = cache / ("ramp-" + digest.hexdigest() + ".mjb")
    if snapshot.exists():
        try:
            model = mujoco.MjModel.from_binary_path(str(snapshot))
        except ValueError:
            snapshot.unlink(missing_ok=True)
        else:
            return CourseRobot("ramp", compiled_model=model)
    robot = CourseRobot("ramp", parallel_meshes=False)
    with tempfile.NamedTemporaryFile(dir=cache, suffix=".mjb") as tmp:
        mujoco.mj_saveModel(robot.model, tmp.name)
        # Publish a complete inode and let NamedTemporaryFile remove its staging link.
        try:
            os.link(tmp.name, snapshot)
        except FileExistsError:
            pass
    for previous in cache.glob("ramp-*.mjb"):
        if previous != snapshot:
            previous.unlink(missing_ok=True)
    # Re-exec under the same supervisor PID; the OS frees all compiler arenas.
    os.execv(sys.executable, [sys.executable, *sys.argv])
