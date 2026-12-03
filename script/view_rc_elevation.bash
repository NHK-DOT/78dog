#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
export ROS_DOMAIN_ID="${RC_DEMO_DOMAIN:-78}" OPENBLAS_NUM_THREADS=1
exec 9>"${XDG_RUNTIME_DIR:-/tmp}/rc78-dashboard-$UID-$ROS_DOMAIN_ID.lock"
if ! flock -n 9; then
    if command -v xdotool >/dev/null && [[ -n ${DISPLAY:-} ]]; then
        xdotool search --onlyvisible --name '^78dog 障碍赛仪表盘$' windowactivate 2>/dev/null || true
    fi
    exit 0
fi
source script/rc_sensor_env.bash
export FASTRTPS_DEFAULT_PROFILES_FILE="$PWD/script/rc_dashboard/fastdds.xml"
dashboard="$rc_sensor_ws/dashboard/bin/rc78-dashboard"
if [[ ! -x "$dashboard" ]]; then
    echo '先运行 bash script/install_rc_dashboard.bash 安装桌面仪表盘。' >&2
    exit 1
fi

supervisor_pid=$BASHPID
pids=()
cleanup() {
    for pid in "${pids[@]}"; do kill -TERM "$pid" 2>/dev/null || true; done
    wait || true
}
trap cleanup EXIT
trap 'exit 143' TERM HUP
trap 'exit 130' INT
env -u DISPLAY -u WAYLAND_DISPLAY /usr/bin/python3 script/rc_elevation.py --ros-args \
    -r /livox/lidar:=/rc/demo/lidar -r /camera/camera/depth/color/points:=/rc/demo/camera 9>&- &
pids+=("$!")
env -u DISPLAY -u WAYLAND_DISPLAY MUJOCO_GL=egl .venv/bin/python script/run_rc_sensor_dog.py 9>&- &
pids+=("$!")
RC_MAP_PID="${pids[0]}" RC_SIM_PID="${pids[1]}" RC_LAUNCH_PID="$supervisor_pid" "$dashboard" 9>&- &
pids+=("$!")
wait -n "${pids[@]}"
