# 障碍场地形感知

坡道往返使用 **MID-360S 实测扫描方向 + D435i 公开支架标定**。狗头雷达顶轴向前倾 30°。建图使用 MuJoCo 机身位姿真值，栅格记录经过滤的最高可见表面。

## 数据依据

- Livox MID-360S 的水平视场为 360°，典型垂直视场为 −7° 至 +52°，首回波点率为 200,000 点/s，典型帧率为 10 Hz。近端盲区 0.1 m，100 klx、10% 反射率下典型探测距离 40 m，截止距离 100 m。当前模拟以几何首交点及盲区和截止距离生成回波。材质反射率、天气与测量噪声仍须实机验证。[官方规格](https://www.livoxtech.com/mid-360s/specs)
- Wheelmo 发布了一台 MID-360S 的球坐标记录，作者识别出四束非重复扫描。记录包含 800,000 个依发射顺序排列的方位角和天顶角，角度分辨单位 0.01°，时间间隔 5 µs。这里按 2 ms 物理步追踪 400 束并做运动补偿，每 0.1 s 仿真时间封装 20,000 束的有效回波。4 s 后从原表起点循环。记录用于决定发射方向，点的距离由本次赛场与移动机器人决定。[实机采集与分析](https://github.com/Shoukozumi/Wheelmo/tree/b53afc3a4a129b03bfaa84ee87bb2aa7bf365de5/Modeling/livox_mid360s#our-unit-measured-2026-12-01)
- D435i 使用公开设备的 848 × 480 深度内参，fx = fy = 423.462982 px，cx = 419.711578 px，cy = 243.499680 px。MuJoCo 在完整栅格渲染理想光轴深度，按几何 ID 滤掉自遮挡；沿用本工程 0.3–3 m 入图距离窗。相机点云以仿真 10 Hz 输出。玻璃、低纹理立体匹配空洞和实机深度噪声待验证。[设备出厂内参](https://github.com/KaiFeng-Frank/lidar-camera-imu-calibration/blob/bcd8814c31432b9018ac314347ea1f0a24c9a78d/results/factory_params.json)
- 仿真安装采用你确认的参考姿态。机身轴为前、左、上。雷达原点在 (205, 0, 185) mm，顶轴前倾 30°，支架绕雷达竖轴转至相机面向机器人前方。组合后深度光心为 (225.1, 17.0, 94.0) mm、光轴下俯 15.50°。这些是参考安装的模型坐标。两传感器使用参考支架的 `T_depth_lidar_raw_alignment`，将其求逆后组合至雷达安装坐标。上游报告五个静态场景均参与拟合，点云配准内点残差中位数 10.0 mm、P90 16.9 mm，没有独立留出验收。该结果属于公开支架，狗头安装精度需要单独测量。[支架标定结果](https://github.com/KaiFeng-Frank/lidar-camera-imu-calibration/blob/bcd8814c31432b9018ac314347ea1f0a24c9a78d/results/mid360s_d435i_extrinsic.local.json)
- 20261203_1009 的旧 L 型演示可作历史对照。它使用 10,000 条近似射线和 100 × 64 相机采样，采样密度与现行 S 型不同。[历史快照](../artifacts/png/78dog坡道_MID360L前倾30度D435i_机载高程与回波_20261203_1009.png) · [历史网格](../artifacts/csv/78dog坡道_MID360L前倾30度D435i_机载高程与回波_20261203_1009.csv)

## 原生桌面仪表盘

双击桌面或应用菜单里的 **78dog 障碍赛仪表盘**。一个 Qt 5 窗口展示全部数据，MuJoCo 物理和高程建图各在一个无头进程中运行。重复启动会复用当前会话。关窗结束三个进程。默认使用 ROS 2 Humble 的 domain 78。

| 区域 | 数据与操作 |
| --- | --- |
| MuJoCo 实时渲染 | MuJoCo EGL 离屏渲染真实 CAD、场地材质与传感器视场到 800 × 450 RGB。独立渲染线程读取最新物理姿态，目标 30 fps，窗口显示滚动实收帧率。直接订阅 `/rc/mujoco/image`。在左上画面按住左键拖动旋转观察角度，滚轮缩放，仿真暂停时也可调整。 |
| RViz | 右上嵌入 RViz RenderPanel。RobotModel 加载现行 URDF 的 17 个连杆、665 个可视网格，机身和车轮按 MuJoCo 的实际位姿运动。青色为 MID-360S，橙色为 D435i。独立开关两路点云及参考安装视场，鼠标旋转、平移和缩放场景。 |
| 地形图 | 全场 14 × 6 m，5 cm 一格。下拉选择最高可见高程或单个传感器累计命中数，白线为行驶轨迹。移入一格可读场地坐标、米制高程和两路计数。保存图标导出点击时刻的网格 CSV。 |
| 电机曲线 | 髋、大腿、小腿、轮四组同时显示，各组上图为四条腿的力矩（N·m），下图为对应轴的机械功率（W）。图例开关单条腿，横轴为最近 20 秒。最右显示整机净机械功率曲线和当前值，统计始终包含全部 16 轴。 |
| 建图与占用 | 实时显示覆盖格数、百分比、两路累计入图点数和相邻地图消息接收间隔的倒数。每秒从 Linux 读仪表盘、MuJoCo、建图的 PSS；合计包含启动器，CPU 以单核 100% 计。显存独立于 PSS。 |
| 工况 | 显示上坡、平台停车或倒车下坡、仿真时间、机身俯仰与位置。空格或右上按钮暂停和继续整个仿真。 |

桌面进程直接订阅 RViz 使用的 ROS 2 消息。两路 `PointCloud2` 按采样时间从传感器坐标变换到 `map`，全量有效点用于绘图。高程和轨迹分别来自 `/rc/elevation` 和 `/rc/path`。`/robot_description` 发布可供 RViz 加载的 URDF，`/tf` 同步 16 个关节的父子位姿。`base_link` 通过固定变换连接 CAD 机身坐标。`/rc/scene_reference` 补充障碍轮廓和随头部运动的传感器视场。桌面入口仅启动仪表盘、仿真和建图。

电机按仿真时间 10 Hz 采样。力矩取该步施加力矩与执行器力矩之和，轴功率用力矩乘同一步积分前的关节角速度（rad/s），整机净机械功率为 16 轴功率的代数和。正值表示驱动输出，负值表示制动吸收。电源输入功率需另测电压、电流。历史曲线横轴按采样时间戳显示墙钟秒。2 ms 物理步内的力矩尖峰可能落在两个采样点之间。

本机连续 6 s 收到 120 帧 MuJoCo 图像、30 帧雷达、31 帧深度和 30 组电机遥测。旧线框版本的窗口快照 PSS 为仪表盘 199 MiB、整套 765 MiB。首次接入 URDF 的版本截图时分别为 459 MiB、1,026 MiB。同期导出的另一时刻地图覆盖 12,880 / 33,600 格，两路累计入图点数为 344,016 与 29,919,683。[窗口实拍](../artifacts/png/78dog坡道_双视角与16轴功率_整机机械功率仪表盘_20261203_1127.png) · [高程与密度图](../artifacts/png/78dog坡道_MID360S前倾30度D435i_机载高程与回波_20261203_1105.png) · [逐格 CSV](../artifacts/csv/78dog坡道_MID360S前倾30度D435i_机载高程与回波_20261203_1105.csv)

### 安装与启动

本机已安装桌面入口。重新构建需要项目 MuJoCo 虚拟环境、ROS 2 Humble、Qt 5 Widgets、rviz_common、rviz_rendering 和 rviz_default_plugins 开发与运行包、CMake、可用的 EGL 和用于下载固定版本参考文件的 curl。从工程根目录执行：

```bash
bash script/install_rc_dashboard.bash
bash script/view_rc_elevation.bash
```

安装脚本把可执行文件写到 `~/rc78_perception_ws/dashboard/bin/rc78-dashboard`。首次启动或场地、机器人网格、模型构建代码、MuJoCo 版本变化时会编译模型，在 `~/.cache/rc78-dashboard/` 保存约 150 MiB 的 MJB，再释放编译进程内存。同一缓存供之后的桌面启动复用。只订阅已运行的演示可在加载 `script/rc_sensor_env.bash` 后单独启动可执行文件，并设置相同的 `ROS_DOMAIN_ID`。

现行回路只走坡道。控制器触发失稳或越界保护时冻结现场，保留画面、工况与地图。ROS domain 78 的运行核验中，同时从两路点云、移动机身、16 轴电机和高程话题收到了连续样本。地图 PNG 和 CSV 也可在仪表盘运行时用现有导出工具保存：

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
