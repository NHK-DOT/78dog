# Source in a bash shell to enable the locally installed ROS sensor drivers.
source /opt/ros/humble/setup.bash
rc_sensor_ws="${RC_SENSOR_WS:-$HOME/rc78_perception_ws}"
source "$rc_sensor_ws/install/local_setup.bash"
rc_rs_prefix="$rc_sensor_ws/vendor/realsense/opt/ros/humble"
export AMENT_PREFIX_PATH="$rc_rs_prefix:$AMENT_PREFIX_PATH"
export LD_LIBRARY_PATH="$rc_rs_prefix/lib:$rc_rs_prefix/lib/x86_64-linux-gnu:$rc_sensor_ws/sdk/lib:$rc_sensor_ws/vendor/realsense/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export PYTHONPATH="$rc_rs_prefix/local/lib/python3.10/dist-packages:${PYTHONPATH:-}"
export PATH="$rc_rs_prefix/bin:$PATH"
