# 78dog · 四轮腿机器人

<p align="center">
  <img src="artifacts/png/整机CAD_定稿外观_20261201_0107.png" alt="78dog 四轮腿机器人整机 CAD 图" width="480">
</p>

## S45 Level 5 轴端负载

五种地形共 24 次仿真复跑，以 200 Hz 采集 16 轴力矩、转速和轴端机械功率。图解展示六个代表试次，按 22 N·m 对比各腿和各电机的高力矩时间占比。

- [16 轴负载图解 PDF](artifacts/pdf/78dog_S45Level5_16轴负载图解_20261211_2257.pdf?raw=1)
- [超阈时长、分档占比与超出量 CSV](artifacts/csv/78dog_S45Level5_22Nm超阈值逐轴统计_20261211_2202.csv)
- [逐轴均值、中位数与方差 CSV](artifacts/csv/78dog_MoE_16轴均值中位数方差_20261211_2154.csv)
- [48 次原始采样与统计 ZIP](artifacts/zip/78dog_MoE48次_原始采样与统计_20261211_2154.zip?raw=1) · [绘图脚本](script/report_s45_torque_duty.py)

## 基础运动演示

现行模型按 32.760 kg 装机质量标定，小腿 0.860 kg，大腿、小腿和车轮均可连续旋转。48 V 的 MuJoCo 起跳检查中，四轮同时腾空 **0.258 秒**，最低轮缘离地 **8.6 厘米**。下方视频和七项障碍回放摄于 38.292 kg 版。[模型参数与动作接口](docs/MODEL.md)

| 原地跳跃 | 75° 平滑滚动 | 823.7 rpm 前行 |
| :---: | :---: | :---: |
| [![原地跳跃动图](artifacts/gif/原地跳跃_净空8.01cm_20fps_20261201_0050.gif)](artifacts/mp4/原地跳跃_120fps_20261130_2353.mp4) | [![平滑滚动动图](artifacts/gif/滚动_膝角75度平滑启停_20fps_20261201_0050.gif)](artifacts/mp4/滚动_膝角75度平滑启停_120fps_20261130_2353.mp4) | [![目标轮速 823.7 rpm 前行动图](artifacts/gif/前行_膝角75度_目标轮速823.7rpm_20fps_20261201_0050.gif)](artifacts/mp4/前行_48V膝角75度_平地稳态70pct_轮速823.7rpm_120fps_20261201_0003.mp4) |

## 七项障碍回放

38.292 kg 版的七项独立 MuJoCo 试跑。视频按原速播放，左上角为仿真时间；轨迹记录机身和 16 个关节的位姿。

| 障碍 | GIF 预览 | MP4 · 25 fps | CSV · 50 Hz |
|---|---|---|---|
| 沟壑组合 | ![沟壑组合回放](artifacts/gif/78dog沟壑组合_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog沟壑组合_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog沟壑组合_fullObstacle虚拟485_独立越障回放_20261205_0410.csv) |
| 梅花桩 | ![梅花桩回放](artifacts/gif/78dog梅花桩_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog梅花桩_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog梅花桩_fullObstacle虚拟485_独立越障回放_20261205_0411.csv) |
| 单木桥 | ![单木桥回放](artifacts/gif/78dog单木桥_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog单木桥_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog单木桥_fullObstacle虚拟485_独立越障回放_20261205_0411.csv) |
| 限高框架 | ![限高框架回放](artifacts/gif/78dog限高框架_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog限高框架_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog限高框架_fullObstacle虚拟485_独立越障回放_20261205_0410.csv) |
| 高墙 | ![高墙回放](artifacts/gif/78dog高墙_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog高墙_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog高墙_fullObstacle虚拟485_独立越障回放_20261205_0410.csv) |
| 轮胎阵 | ![轮胎阵回放](artifacts/gif/78dog轮胎阵_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog轮胎阵_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog轮胎阵_fullObstacle虚拟485_独立越障回放_20261205_0411.csv) |
| 砖木坑 | ![砖木坑回放](artifacts/gif/78dog砖木坑_fullObstacle虚拟485_12.5fps越障回放_20261205_0443.gif) | [视频](artifacts/mp4/78dog砖木坑_fullObstacle虚拟485_25fps越障回放_20261205_0434.mp4?raw=1) | [轨迹](artifacts/csv/78dog砖木坑_fullObstacle虚拟485_独立越障回放_20261205_0411.csv) |

[下载七项试跑的 500 Hz 接触记录](artifacts/zip/78dog七项障碍_fullObstacle虚拟485_500Hz接触记录_20261205_0411.zip?raw=1)。在仓库根目录用以下命令打开交互回放，空格播放或暂停，J/K 逐帧查看。

```bash
.venv/bin/python script/replay_rc_ramp.py --trajectory artifacts/csv/78dog沟壑组合_fullObstacle虚拟485_独立越障回放_20261205_0410.csv
```

## 项目资料

[2027 足式机器人挑战赛规则 V2.0](docs/RC2027_RULES_V2.md) · [组委会规则 PDF](artifacts/pdf/RC2027足式机器人_V2.0_比赛规则原文_20261029_1525.pdf) · [障碍场 XML](model/courses/Robocon2027.xml)

[在线遥控演示](https://nhk-dot.github.io/78dog/) · [RC 2027 八障坐标](docs/RC.md#八障坐标) · [MID-360S 参考扫描与 D435i 高程图](docs/RC_PERCEPTION.md) · [CAD图纸](cad/最终狗定稿/) · [下载 URDF 和网格](artifacts/zip/78dog_32.760kg轮轴对中_URDF与场景_20261211_2241.zip?raw=1) · [物料清单（BOM）](docs/bom17000元/) · [功率报告](artifacts/pdf/功率报告_48V跳跃8.01cm与75度前行_含历史对照_20261201_0006.pdf) · [键盘与手柄遥控](docs/REMOTE.md) · [模型参数与重建](docs/MODEL.md) · [归档规则](AGENTS.md) · [历史版本](old/README.md)

打开 CAD 装配文件 `狗定稿.STEP`。

[MuJoCo 坡道回放和轨迹 CSV](docs/RC.md#坡道轨迹回放)可查看成功登坡全过程与 Isaac 失稳坐标。

双击桌面的 **78dog 障碍赛仪表盘**，可在一个原生窗口查看 MuJoCo 实时画面、RViz 中的 [URDF 整机模型](artifacts/png/78dog坡道_双视角与16轴功率_整机机械功率仪表盘_20261203_1127.png)、机头视场、双传感器点云、高程、回波密度、16 轴力矩与功率、整机净机械功率及资源占用。[安装与操作](docs/RC_PERCEPTION.md#原生桌面仪表盘)

## 跑起来

在仓库目录运行：

```bash
uv run --with-requirements requirements.txt python script/run_mujoco_remote.py
```

WASD 移动，左右方向键转向，上下方向键调俯仰，空格跳跃，P 导出曲线。自动演示可运行 `script/run_mujoco_jump.py` 或 `script/run_mujoco_demo.py`。
