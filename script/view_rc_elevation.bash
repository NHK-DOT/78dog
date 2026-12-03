#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source script/rc_sensor_env.bash
export ROS_DOMAIN_ID="${RC_DEMO_DOMAIN:-78}" OPENBLAS_NUM_THREADS=1
cache=$(mktemp -d)
pids=()
cleanup() {
    for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
    rm -rf -- "$cache"
}
trap cleanup EXIT
.venv/bin/python script/sample_rc_clouds.py "$cache/views.npz"
/usr/bin/python3 script/rc_elevation.py --ros-args -r /livox/lidar:=/rc/demo/lidar -r /camera/camera/depth/color/points:=/rc/demo/camera &
pids+=("$!")
/usr/bin/python3 script/publish_rc_clouds.py "$cache/views.npz" &
pids+=("$!")
rviz2 -d model/courses/rc_elevation.rviz
