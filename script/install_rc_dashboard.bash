#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source script/rc_sensor_env.bash
reference="$rc_sensor_ws/vendor/mid360s-reference"
mkdir -p "$reference"
fetch_reference() {
    local name="$1" checksum="$2" url="$3" temp
    if (cd "$reference" && printf '%s  %s\n' "$checksum" "$name" | sha256sum --check --status); then return; fi
    temp=$(mktemp "$reference/.download.XXXXXX")
    if curl -fLsS --retry 2 "$url" -o "$temp" && printf '%s  %s\n' "$checksum" "$temp" | sha256sum --check --status; then
        mv "$temp" "$reference/$name"
    else
        rm -f "$temp"
        return 1
    fi
}
wheelmo=https://raw.githubusercontent.com/Shoukozumi/Wheelmo/b53afc3a4a129b03bfaa84ee87bb2aa7bf365de5/Modeling/livox_mid360s/livox_mid360s/data
rig=https://raw.githubusercontent.com/KaiFeng-Frank/lidar-camera-imu-calibration/bcd8814c31432b9018ac314347ea1f0a24c9a78d/results
fetch_reference mid360s_recorded_pattern.npz f47471c275b1f99f944f064498cb9df4809adbd3c6d1fd7390cfa4e6e81b0ced "$wheelmo/mid360s_recorded_pattern.npz"
fetch_reference rc78-camera-factory.json c4f2abc759a3d0e7233f3336825f2b9e66aa236ca3144a712fef8dcc678cf249 "$rig/factory_params.json"
fetch_reference rc78-pair-calib.json 70b9dae19eb3400b657969f16abaca8018ce8f71aad19a89324ce67cc757cf89 "$rig/mid360s_d435i_extrinsic.local.json"
build_dir="$rc_sensor_ws/build/rc78-dashboard"
cmake -S script/rc_dashboard -B "$build_dir" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$rc_sensor_ws/dashboard" -DPython3_EXECUTABLE=/usr/bin/python3
cmake --build "$build_dir" --parallel 2
cmake --install "$build_dir"

app_dir="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$app_dir"
entry="$app_dir/rc78-dashboard.desktop"
cat > "$entry" <<EOF
[Desktop Entry]
Type=Application
Name=78dog 障碍赛仪表盘
Exec=/bin/bash "$PWD/script/view_rc_elevation.bash"
Icon=utilities-system-monitor
Terminal=false
Categories=Science;Robotics;
StartupWMClass=rc78-dashboard
EOF
desktop_dir=$(xdg-user-dir DESKTOP)
if [[ -d "$desktop_dir" && "$desktop_dir" != "$HOME" ]]; then
    install -m 755 "$entry" "$desktop_dir/rc78-dashboard.desktop"
    gio set "$desktop_dir/rc78-dashboard.desktop" metadata::trusted true || true
fi
printf '%s\n' "$entry"
