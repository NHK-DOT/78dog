# 障碍场地形感知

78dog 在 MuJoCo 里上坡、停稳并倒车下坡。Livox MID-360L 与 RealSense D435i 固连在机头，视场线框、射线原点和 ROS 外参共用同一变换。建图使用 MuJoCo 的实时机身位姿作为定位真值。

![机头雷达前倾 30° 时的坡道高程和累计回波密度](../artifacts/png/78dog坡道_MID360L前倾30度D435i_机载高程与回波_20261203_1009.png)

## 已验证的结果

- 机身坐标采用前、左、上，单位 m。MID-360L 暂置于 (0.205, 0, 0.185)，从竖直轴向前倾 30°；D435i 暂置于 (0.245, 0, 0.125)，光轴向前下俯 15°。安装坐标和相机俯角是演示假设。激光水平视场 360°，垂直 −10° 至 +34°，对应水平机身正前方 −40° 至 +4°。D435i 使用深度视场 87° × 58°。[MID-360L 规格](https://www.livoxtech.com/mid-360l/specs) · [D435i 规格](https://www.realsenseai.com/products/depth-camera-d435i/)
- 两路按仿真时间 10 Hz 采样。每帧激光发射 10,000 条方向随帧变化的射线，相机使用 100 × 64 像素中心，光轴深度截取 0.3–3 m。每条射线求机器人与场地最近交点，命中机器人自身时丢弃。显卡窗口里的线框长度仅用于看方向。该模型近似 LiDAR 扫描分布和理想深度，未模拟逐点运动畸变、材质、立体匹配空洞和测量噪声。[安装与采样代码](../script/rc_head_sensors.py)
- 14 × 6 m 场地按 5 cm 分格，分别累计两路回波数，保存最高可见 z。该次坡道快照共覆盖 13,200 / 33,600 格（39.3%），激光与相机入图回波分别为 175,447 与 280,503。回波数依赖路程、停留时间与仿真采样配置。[高程与分传感器计数 CSV](../artifacts/csv/78dog坡道_MID360L前倾30度D435i_机载高程与回波_20261203_1009.csv)
- 这是静态表面上包络。限高框架同一格可同时有地面与横梁，高程图只保留较高的回波；桥下净空、过门净高须用原始三维点云判断。坡缘的空格也可能来自遮挡。真实移动采集需连续定位、时间同步、机身与离群点过滤；本次尚未测量实机精度。

## 本机打开 RViz

### 浏览器仪表盘

从项目根目录执行下面的命令，同时启动坡道往返仿真、RViz、建图节点和本机页面。在浏览器打开 [78dog 障碍场观测台](http://127.0.0.1:8765/)。运行环境为 ROS 2 Humble、X11 和带 Composite 扩展的本机桌面。窗口画面按进程 ID 从原生客户端读取，最小化或关闭原生窗口可能导致该路画面暂不可用。

```bash
bash script/view_rc_elevation.bash --board
```

页首显示当前工况、仿真时间、机身俯仰及两路单帧回波数。地图显示全场 33,600 格中已观测的数量，可以分别查看累计激光和深度命中数。“仅 1–2 次命中”为两路合计；鼠标移到网格可读出米制坐标、高程和两路计数。下载按钮导出当前网格 CSV。

电机区通过 `/rc/joint_states` 接收 16 个输出轴读数，每 0.1 秒仿真时间取样一次，时间窗显示最近 20 秒墙钟采样。力矩取该物理步的施加力矩与执行器力矩之和，转速取积分前的关节角速度并换算为 rpm。两条曲线独立定标，左轴为 N·m，右轴为 rpm。此采样率适合观察趋势，逐物理步峰值以 2 ms 原始遥测为准。

本机已安装窗口采集依赖。重新部署时可执行：

```bash
uv pip install --python /usr/bin/python3 --target ~/rc78_perception_ws/vendor/board-python python-xlib==0.33
npm --prefix web ci
```

从项目根目录运行，同时打开 MuJoCo 和 RViz。MuJoCo 的青色上下圆环是雷达视场边界，橙色四棱锥是深度视场。左上角显示机身俯仰、运动状态及两路本帧有效回波数。空格暂停或继续。示例使用独立 ROS domain 78。

```bash
bash script/view_rc_elevation.bash
```

RViz 同时显示当前激光和相机点云、白色机身轨迹及累计高程；可在左栏单独开关。节点按采样时间查 TF，短暂未到的变换可等待 0.5 s。要保存当前地图，在另一终端从项目根目录执行：

```bash
source script/rc_sensor_env.bash
ROS_DOMAIN_ID=78 /usr/bin/python3 script/export_rc_head_map.py
```

## 连接实物

本机用户目录 `~/rc78_perception_ws` 已编译 Livox-SDK2（c0796f0）及 livox_ros_driver2（2144554），并安装用户目录版 librealsense 2.59.2 与 realsense2_camera 4.59.2。D435i 驱动已启动检查，当前未发现 USB 设备。雷达端实物数据尚未验证。[Livox-SDK2](https://github.com/Livox-SDK/Livox-SDK2) · [Livox ROS 2 驱动](https://github.com/Livox-SDK/livox_ros_driver2) · [RealSense ROS](https://github.com/realsenseai/realsense-ros)

在每个实物终端先运行以下命令。

```bash
cd ~/wheeled_robot_mujoco_ws
source script/rc_sensor_env.bash
```

首次接雷达时，从 L 型模板生成本机配置，再按实物填写 `host_ip` 和 `lidar_configs[].ip`。雷达与主机有线接口须在可达网段。驱动采用 `xfer_format=0` 发布标准 PointCloud2。

```bash
cp -n "$rc_sensor_ws/src/livox_ros_driver2/config/MID360l_config.json" "$rc_sensor_ws/MID360l_field.json"
# 填入本机网口和雷达的实际 IP 后启动
ros2 run livox_ros_driver2 livox_ros_driver2_node --ros-args \
  -p user_config_path:="$rc_sensor_ws/MID360l_field.json" -p xfer_format:=0 -p frame_id:=livox_frame
```

另一个终端启动 D435i 深度点云。

```bash
ros2 launch realsense2_camera rs_launch.py pointcloud.enable:=true pointcloud.allow_no_texture_points:=true
```

建图使用 `/livox/lidar` 和 `/camera/camera/depth/color/points`。若设备命名空间改变，用 ROS remap 接入实际话题。场地中心为 map 原点，z 轴朝上。移动机器人需由定位系统提供 `map → base_link`，安装标定提供 `base_link → livox_frame` 及 `base_link → camera_link`，相机驱动补齐相机光学坐标变换。此处不设置虚构的实物外参。在两个终端分别运行节点与 RViz。

```bash
/usr/bin/python3 script/rc_elevation.py
rviz2 -d model/courses/rc_elevation.rviz
```
