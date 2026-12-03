# 障碍场地形感知

78dog 的定稿传感器组合为头部 Livox MID-360L 和 Intel RealSense D435i。安装位置、倾角、外参和头部机械模型待定。此试验在 ROS 2 Humble 上验证两路 PointCloud2 按采样时刻经 TF 转入场地坐标系、合成高程图并由 RViz 显示的过程。

![虚拟激光和深度两路点云生成的障碍场高程图，灰色表示未观测](../artifacts/png/RC障碍场_双视角50mm_高程图_20261203_0950.png)

## 已验证的结果

- 以现行障碍 XML 在八个观测位置发射激光方向和针孔相机像素射线，取最近的可见表面。虚拟高度、视场、方向和距离截断只用于接口实验；实测设备的反射、深度噪声、非重复扫描和运动畸变均未标定。[采样代码](../script/sample_rc_clouds.py)
- 矩形地图覆盖 14 × 6 m，每格 50 × 50 mm。每格保留有效回波的最高 z，输入高度范围 −0.02 至 0.60 m，空格保持未知。八站合计观测 17,104 / 33,600 格（50.9%）。从 ROS 输出抽查，平台、墙、梅花桩和单木桥的观测顶高分别为 0.360、0.300、0.100、0.100 m。[实测节点输出 CSV](../artifacts/csv/RC障碍场_双视角50mm_地形高程_20261203_0950.csv)
- 这是静态表面上包络。限高框架同一格可同时有地面与横梁，高程图只保留较高的回波；桥下净空、过门净高须用原始三维点云判断。坡缘的空格也可能来自遮挡。真实移动采集需连续定位、时间同步、机身与离群点过滤；本次尚未测量实机精度。

## 本机打开 RViz

从项目根目录运行。窗口关闭后示例发布器和建图节点会随之退出。示例使用独立 ROS domain 78。

```bash
bash script/view_rc_elevation.bash
```

RViz 的固定坐标为 `map`，高程话题为 `/rc/elevation`。模拟激光与相机原始点云分别在 `/rc/demo/lidar`、`/rc/demo/camera`；可在 RViz 另加 PointCloud2 显示查看。节点根据各消息的 frame_id 和采样时间查 TF，缺失变换时跳过该帧。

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
