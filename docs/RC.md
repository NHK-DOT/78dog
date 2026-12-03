# RC 2027 障碍赛场

[比赛规则 V2.0 摘编、原版 PDF 与场地图](RC2027_RULES_V2.md)给出八种障碍的尺寸、进出路线、接触判据与得分。当前 XML 的梅花桩及两端平台高 200 mm，V2.0 规定为 100 mm。

场地按项目提供的 XML 复现，长 14 m、宽 6 m，共 1,084 个几何体。包括绕桩区、轮胎、碎石与木料、平衡木、梅花桩、矮门、墙、台阶和坡道。中央启动区在 `(0, 0)`，另一启动区位于 `(-6.2, -2.0)` 的 36 cm 平台上。[场地 XML](../model/courses/Robocon2027.xml)

`xyls999/27rc-dog-race` 提供一张障碍场和另一张 4 × 6 m 搬运场，后者有可移动方箱与 U 形架。仓库还包括 Go2-W 模型、ONNX 策略及 MuJoCo 驱动示例。其障碍布局含估计值，轮胎碰撞建模与本项目收到的 XML 有差异。[上游建模说明](https://github.com/xyls999/27rc-dog-race/blob/a8f13a6e3e8378a0ce855ab37d9ff1d21505e1d4/docs/modeling.md)

## 实测路线

| 路线 | MuJoCo 3.11 | Isaac Sim 5.1 / PhysX |
| --- | --- | --- |
| 中央启动区 → L 形桩旁，4 个航点 | 18.62 s，6.50 m | 28.82 s，6.79 m |
| 坡脚 → 36 cm 平台，3 个航点 | 5.06 s，最低轮缘 35.9 cm | 5.69 s，最低轮缘 35.7 cm |

时间为到达最后航点的仿真时间。路程为机身在水平面上的累计位移，轮缘高度取停车 1 秒后的四轮最低值。坡道水平长 98.9 cm，坡度约 20°。这两段覆盖场内滚动、转向、爬坡和平台停车，完整障碍赛仍待验证。

两端共用 78dog 的遥控器。航点控制根据机身位置和朝向给出前进速度与转向角速度，底层以 500 Hz 计算 16 个关节的力矩，按 48 V 电机曲线限幅。两端独立求解接触与运动。在 Isaac 中，MuJoCo 只计算控制器所需的运动学与偏置力，状态取自 PhysX。Isaac 保留场地碰撞开关和滑动摩擦，机器人非轮部件按每个刚体一个凸包近似。场外背景用纯色，接触求解与 MuJoCo 有差异。

## 坡道轨迹回放

在项目根目录运行以下命令。空格播放或暂停，J/K 后退或前进一帧，R 回到起点，T 跳到 4.08 秒。只看事故位置时加 `--incident-only`。

```bash
.venv/bin/python script/replay_rc_ramp.py
```

红色立柱标记 12 月 3 日 04:29 的 Isaac 报错位置。原始记录只有仿真时间 4.08 秒和机身平面坐标 (−6.2131, −2.4646) m。立柱底部按平台顶面高度绘制。事故时的机身高度、朝向和关节角未知。[原事故坐标 CSV](../artifacts/csv/78dog坡道_Isaac失稳4.08秒_机身平面坐标_20261203_0429.csv)

窗口中的机器人播放当天 08:36 用单个 CPU MuJoCo 实例新录的成功上坡对照。使用本项目的坡道航点和 48 V 控制器，物理步长 2 ms，每 20 ms 保存机身位置、四元数和 16 个关节角，并保留停车验收的最后一步。全程 305 帧、6.062 秒，5.06 秒到达最后航点，末帧四轮支撑。[成功上坡位姿 CSV](../artifacts/csv/78dog坡道_MuJoCo50Hz_成功上坡位姿回放_20261203_0836.csv)

## 本机运行

在仓库根目录运行。默认路线为中央启动区到绕桩区，`--route ramp` 从坡脚开始。

```bash
.venv/bin/python script/run_rc_course.py
~/isaacsim/python.sh script/run_isaac_rc.py --route ramp
```

MuJoCo 加 `--manual` 可进入跟随视角遥控。Isaac 可随时用 WASD 接管，Q/E 转向，上下箭头调俯仰，空格起跳，R 回到起点，M 重置并切换自动与手动。Xbox 左摇杆移动，右摇杆控制转向及俯仰，A 起跳，Y 导出，Menu 重置。P 将最近最多 60 秒的关节力矩、转速及机械功率导出为 CSV 和 PDF。[遥控说明](REMOTE.md)

```bash
.venv/bin/python script/run_rc_course.py --check --route ramp
~/isaacsim/python.sh script/run_isaac_rc.py --headless --check --route ramp
~/isaacsim/python.sh script/run_isaac_rc.py --headless --check-actions
```

Isaac 使用已安装 Isaac Lab 2.3.2 的解释器，另需安装 `mujoco==3.11.0`、`glfw` 和项目的绘图依赖。
