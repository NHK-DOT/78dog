# 78dog 模型与仿真说明

用于验证 `定稿狗.zip` 里的四轮腿式机器人模型。工作空间内的 `.venv` 使用 MuJoCo 3.11.0。

## 当前模型和文件

[最新 URDF 发布包，模型版本 20261130_2345](../artifacts/zip/四轮机器人_48V腿34.4Nm轮9Nm_网格修复_20261130_2345.zip) 包含可独立导入的 URDF、实际引用的 665 个 STL 和参数说明。实时仿真、重建脚本继续使用 `model/` 内的固定路径。

| URDF 项目 | 当前值 |
| --- | --- |
| 结构 | 17 个连杆，16 个转动关节，连杆质量合计 38.292 kg。URDF 含各连杆质量、质心、惯量、关节坐标和转轴，以及外观和碰撞网格的相对路径。 |
| 髋、大腿、小腿，共 12 轴 | 每轴 `effort=34.4` N·m，`velocity=43.36` rad/s。34.4 为制动峰值，驱动峰值 31.7 N·m 在控制器中设置。48 V 空载速度由厂家 60 V 数据估算。 |
| H55 轮，共 4 轴 | 每轴 `effort=9.0` N·m，`velocity=124.09291` rad/s，对应厂家 48 V 空载 1185 rpm。 |
| 角度与阻尼 | 16 轴的 URDF 角度范围均为 ±1.57 rad，`damping` 与 `friction` 均为 0。75° 是演示的站姿膝夹角。运行时演示放开车轮转动，并把膝关节限位设为 ±125°。 |

发布文件按 [PDF](../artifacts/pdf/)、[CSV](../artifacts/csv/)、[MP4](../artifacts/mp4/)、[PNG](../artifacts/png/) 和 [ZIP](../artifacts/zip/) 分类。现行可导入 URDF 为 [robot_fixed.urdf](../model/robot_fixed.urdf)，[robot.urdf](../model/robot.urdf) 是具有相同电机限值、用于重建网格修复版的输入。

文件名采用 `对象_参数或改动_结果或用途_YYYYMMDD_HHMM`，时间用北京时间。例如 `跳跃_48V驱动31.7Nm制动34.4Nm_净空8.01cm_16关节采样_20261130_2346.csv`。验证新版后把被替代的模型和数据移入 `old/<类型>/`，记录版本时间、归档时间、变更及继任版本。维护步骤见 [工程规则](../AGENTS.md)，历史文件见 [归档记录](../old/README.md)。

本地 Git 基线标签为 `model-48v-20261130-2345`，对应上述 URDF 模型版本。用 `git log --oneline -- model/robot_fixed.urdf` 查看以后的模型变更，用 `git diff model-48v-20261130-2345 -- model/ script/motor_limits.py` 对照基线。源码历史随提交保存，`old/urdf/` 保存迁移前的原始快照。

## 运行

```bash
cd ~/wheeled_robot_mujoco_ws
.venv/bin/python script/check_simulation.py
.venv/bin/python -m mujoco.viewer --mjcf=model/scene.xml
```

`model/scene.xml` 是带地面和自由底座的 MJCF。零关节角下，最低处离地 1 cm。这个场景用于被动落地和接触检查，电机控制尚未配置，施加重力后关节会弯曲。四个轮关节仍使用原始 URDF 的 `revolute` 类型和 `±1.57 rad` 限位。

要在另一台电脑直接导入 URDF，把 `model/robot_fixed.urdf` 和同目录的 `meshes/` 一起复制。要导入带地面的版本，把 `model/scene.xml` 与 `meshes/` 一起复制。

## 原地跳跃

在工程目录运行以下命令。图形窗口会循环演示下蹲、蹬地、腾空收腿、落地缓冲和站稳，按 `R` 可随时回到初始站姿。

```bash
cd ~/wheeled_robot_mujoco_ws
.venv/bin/python script/run_mujoco_jump.py
```

运行 `.venv/bin/python script/run_mujoco_jump.py --check` 可无窗口验证一次跳跃。全机 48 V 模型在 MuJoCo 3.11.0 中连续腾空 0.244 秒，最低轮缘最高离地 8.0 厘米，机身相对站姿最高上升 15.0 厘米，落地后恢复四轮站姿。

跳跃由腿部力矩和地面反作用力产生，按轮地接触判断离地和着地。初始站姿膝关节夹角为 75°，轮胎使用圆柱形碰撞体，演示的膝关节限位为 ±125°。每 2 ms 同步记录 16 个关节的仿真施加力矩和积分前的输出轴转速，正负方向沿各自的 URDF 关节轴。图用阴影标出四轮腾空区间，CSV 同时包含 rpm 和 rad/s。

| 相同跳跃动作 | 力矩、转速随时间 | 完整采样 |
| --- | --- | --- |
| 原固定 34.4 N·m，轮缘净空 8.48 cm | [历史主图](../old/png/跳跃_固定限幅34.4Nm_净空8.48cm_主图_20261130_2358.png) | [历史 CSV](../old/csv/跳跃_固定限幅34.4Nm_净空8.48cm_16关节采样_20261130_2341.csv) |
| 全机 48 V 电机模型，轮缘净空 8.01 cm | [主图](../artifacts/png/跳跃_48V驱动31.7Nm制动34.4Nm_净空8.01cm_主图_20261130_2358.png) | [CSV](../artifacts/csv/跳跃_48V驱动31.7Nm制动34.4Nm_净空8.01cm_16关节采样_20261130_2346.csv) |

整机功率汇总在第 1–2 页，48 V 跳跃关节曲线在第 3–7 页，固定限幅对照曲线在第 8–12 页。[跳跃与75度前行功率报告](../artifacts/pdf/功率报告_48V跳跃8.01cm与75度前行_含历史对照_20261201_0006.pdf)

可用 `.venv/bin/python script/plot_jump_trace.py record` 重新采集当前模型，命令会打印带参数和时间的 CSV 路径。用 `/usr/bin/python3 script/plot_jump_trace.py plot <CSV路径> --title '全机 48 V'` 作图，绘图环境需安装 Matplotlib 和中文字体。项目内已分类的 CSV 会把 PDF 与 PNG 分别输出到相应类型目录。

## 电机与供电

全机按 48 V 建模。URDF 的 `effort` 记录绝对峰值力矩，`velocity` 记录空载角速度，单位分别为 N·m 和 rad/s。滚动和跳跃控制器在写入 `qfrc_applied` 前调用 `script/motor_limits.py`，根据转速大小以及力矩与转速是否同向决定当步可施加的力矩。

- **12 个腿部关节用宇树 IM6014（N6014B-12.6）。** 宇树给出的输出轴驱动峰值为 31.7 N·m，制动峰值为 34.4 N·m，60 V 空载转速为 54.2 rad/s。未找到厂家的 48 V 输出轴曲线。按空载转速与电压成正比，工程将 48 V 空载转速估为 43.36 rad/s（约 414 rpm）。URDF 使用 `effort="34.4"` 和 `velocity="43.36"`。[宇树产品参数](https://www.unitree.com/cn/IM6014)
- **IM6014 驱动曲线的近似。** 读取 25 ℃、60 V 官方 FOC 图中蓝线的转速和力矩，以 6620 rpm 对应整机 54.2 rad/s，以 2.61 N·m 对应整机 31.7 N·m。假设相同力矩时绕组压降相近，将各转速减去 10.84 rad/s 得到 48 V 估算曲线。在图未覆盖的低速段（约 25.2 rad/s 以下），假设电流环能短时维持 31.7 N·m。制动使用 34.4 N·m 峰值近似。厂家没有将这张图定义为完整四象限极限图。[官方 FOC 图](https://www.unitree.com/images/a55054ff97bf4ade9dc99ecc1e4d17a4_950x600.jpg)
- **4 个轮关节用达妙 DM-H55。** 手册第 5 页给出额定 3.5 N·m、峰值 9.0 N·m、48 V 空载 1185 rpm（124.09 rad/s）。驱动限幅读取第 7 页图 3 的 48 V 蓝线。在实测末点 8.5 N·m、约 791 rpm 以下，沿最后一段斜率外推到 9 N·m，再使用峰值平台。制动以 9 N·m 限幅。两种电机均按单次跳跃的峰值能力建模，未模拟电池内阻压降和热降额。[达妙官方手册](https://github.com/dmBots/DM-H55/tree/master/manual)

## 导入故障和修改

ROS 2 Humble 的 `check_urdf` 能解析原始 URDF。MuJoCo 会对用于碰撞的 STL 求三维凸包，以下五个网格在一个轴上的厚度为零，且同时出现在 `机身` 的 `visual` 和 `collision` 中。[MuJoCo 碰撞检测文档](https://mujoco.readthedocs.io/en/stable/computation/index.html#checking)

| 零厚度轴 | STL |
| --- | --- |
| Z | `part_326_surface_shell_326.stl`、`part_327_surface_shell_327.stl`、`part_339_surface_shell_339.stl` |
| X | `part_367_surface_shell_367.stl`、`part_368_surface_shell_368.stl` |

修复时沿零厚度轴从原面向两侧各偏移 0.5 mm，并封闭外缘和孔边。`robot_fixed.urdf` 的外观和碰撞引用都指向这五个新 STL，保留原设定的网格坐标、毫米到米的缩放、关节坐标和惯量。1 mm 是用于导入验证的仿真假设。源 ZIP 保留最初导出的 URDF，工程内的两份 URDF 均已更新电机限值。

碰撞几何也可以使用薄盒。如果这五片在实际结构中只是装饰，可以省略对应的碰撞几何。实测仅删除这五条碰撞引用后，MuJoCo 3.11.0 在 `discardvisual="false"` 下仍会检查留下的外观网格体积并报 `mesh volume is too small`。MJCF 可以通过 `inertia="shell"` 显式将外观网格声明为薄壳。[MuJoCo 网格文档](https://mujoco.readthedocs.io/en/3.11.0/XMLreference.html#asset-mesh)

原始 URDF 在本机的 MuJoCo 3.11.0、3.17.0 和 4.0.1 复现了共面报错。三个版本的本地 Python 引擎都能导入修复版的 17 个连杆、16 个关节和 665 个网格，也都通过了 MJCF 场景的 1,000 步（2 秒）接触测试。四轮均接触过地面，且没有数值警告。

## 重新生成

工作空间已经装好。复制到新机器后如果需要重建 Python 环境，可使用 `uv` 安装依赖。

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

从工作空间的 `model/robot.urdf` 与网格重新生成修复版和场景。

```bash
.venv/bin/python script/repair_urdf.py
.venv/bin/python script/build_scene.py
.venv/bin/python script/check_simulation.py
```
