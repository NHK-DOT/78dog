#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source script/rc_sensor_env.bash
export ROS_DOMAIN_ID="${RC_DEMO_DOMAIN:-78}" OPENBLAS_NUM_THREADS=1
if [[ ${1:-} == --board ]]; then
    export PYTHONPATH="$rc_sensor_ws/vendor/board-python:${PYTHONPATH:-}"
    /usr/bin/python3 -c 'import Xlib' || { echo 'Install python-xlib as described in docs/RC_PERCEPTION.md'; exit 1; }
fi
pids=()
cleanup() {
    for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
}
trap cleanup EXIT
/usr/bin/python3 script/rc_elevation.py --ros-args -r /livox/lidar:=/rc/demo/lidar -r /camera/camera/depth/color/points:=/rc/demo/camera &
pids+=("$!")
.venv/bin/python script/run_rc_sensor_dog.py &
mujoco_pid=$!
pids+=("$mujoco_pid")
rviz2 -d model/courses/rc_elevation.rviz &
rviz_pid=$!
pids+=("$rviz_pid")
if [[ ${1:-} == --board ]]; then
    /usr/bin/python3 script/rc_board_server.py --mujoco-pid "$mujoco_pid" --rviz-pid "$rviz_pid" &
    pids+=("$!")
fi
wait -n "${pids[@]}"
