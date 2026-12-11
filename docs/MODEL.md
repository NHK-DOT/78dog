# 78dog 模型与仿真说明

用于验证 `定稿狗.zip` 里的四轮腿式机器人模型。工作空间内的 `.venv` 使用 MuJoCo 3.11.0。

## 当前模型和文件

[轮轴对中模型包，20261211_2241](../artifacts/zip/78dog_32.760kg轮轴对中_URDF与场景_20261211_2241.zip) 包含可独立导入的 URDF、MuJoCo 场景、实际引用的 665 个 STL 和参数说明。模型坐标为 +Y 朝前、+X 朝右、+Z 朝上。

| URDF 项目 | 当前值 |
| --- | --- |
| 结构 | 17 个连杆，16 个转动关节，装机质量估值合计 32.760 kg。每个 STL 分别用于外观与碰撞。 |
| 髋、大腿、小腿，共 12 轴 | 每轴 `effort=34.4` N·m，`velocity=43.36` rad/s。34.4 为制动峰值，驱动峰值 31.7 N·m 在控制器中设置。48 V 空载速度由厂家 60 V 数据估算。 |
| H55 轮，共 4 轴 | 每轴 `effort=9.0` N·m，`velocity=124.09291` rad/s，对应厂家 48 V 空载 1185 rpm。 |
| 关节 | 4 个髋关节内收 8°、外展 210°。同一 CAD 转轴正向对应左髋外展、右髋内收，URDF 用左 [−8°, +210°]、右 [−210°, +8°]。大腿、小腿、轮共 12 个关节为 continuous。前后腿通过 MuJoCo 自碰撞处理。 |
| 阻尼与转子惯量 | 腿部和轮的仿真粘滞阻尼分别为 0.05、0.01 N·m·s/rad，干摩擦为 0。场景的输出轴 armature 分别为 0.0072、0.0005 kg·m²。 |

H55 原厂侧视图标注胎宽 39.30 mm、本体跨距 64.9 mm、外径 141 ± 2 mm。滚动演示以 17 mm 宽的圆柱近似胎冠接触带。右前和左后轮关节轴已对齐轮缘几何中心，并对轮局部外观、碰撞与质心作逆向平移以保持零位装配。 [达妙原厂二维图](https://github.com/dmBots/DM-H55/tree/main/drawings/2d)

### 装机质量与惯量换算

整机标定为 32.760 kg，机身 10.800 kg，单腿含轮 5.490 kg。各连杆沿用原 CAD 质心。惯量倍率以 ρ=1200 kg/m³ 的初始导出为基准。

| 连杆 | 数量 | 单件质量（kg） | 质心处六个惯量分量的倍率 |
|---|---:|---:|---:|
| 机身 | 1 | 10.800 | 1.48616 |
| 髋 | 4 | 1.080 | 1.61017–1.69530 |
| 大腿 | 4 | 1.450 | 1.22231–1.22273 |
| 小腿 | 4 | 0.860 | 2.35000 |
| 轮 | 4 | 2.100 | 2.47733–2.47743 |

对左前小腿主体七个 STL（part_259 至 part_265）做有符号四面体积分，以 7075 铝的 2810 kg/m³ 折算。体积 276.005 cm³，质量 0.77557 kg，绕这七件组合质心的惯量迹是原完整小腿的 2.04305 倍。按装机紧固件标定，四条小腿均取 0.860 kg，各自原六分量统一乘 2.35。其余连杆按各自 CAD 导出体积 V 乘 m/(1200 V)。逐件倍率见 `model/user_model.json` 的 `mass_properties.inertia_scale_from_1200`。

策略接口 `RemoteRobot.step_policy(leg_action, wheel_velocity)` 每次推进一个 MuJoCo 物理步。12 个腿动作按左前、右前、左后、右后排列，每条腿依次为髋、大腿、小腿，使用上述 CAD 正向。腿目标从 URDF 零位起算，先将 `1.45 × action` 限制到 ±125°，再应用各髋的机械限位。输入 ±1 对应 ±83.08°，幅值约 1.505 达到 125°；大腿和小腿的目标摆程为 250°。轮速目标单位为 rad/s。已训练策略的部署包各自定义动作、零位和滤波，接入时须按其训练配置解码。

IM6014 按 535 g、Φ65×60 mm、减速比 38/3 建模。输出端转子惯量取 4.5×10⁻⁵ × (38/3)² ≈ 0.0072 kg·m²，电机侧惯量为尺寸估值。DM-H55 轮本体绕转轴的惯量约 0.00425 kg·m²，场景只追加 0.0005 kg·m²。本仓库的 48 V 力矩包络在 `script/motor_limits.py`，铜损系数 R/Kt² 尚无可复核的数值来源。

发布文件按 [PDF](../artifacts/pdf/)、[CSV](../artifacts/csv/)、[MP4](../artifacts/mp4/)、[PNG](../artifacts/png/) 和 [ZIP](../artifacts/zip/) 分类。现行可导入 URDF 为 [robot_fixed.urdf](../model/robot_fixed.urdf)，[robot.urdf](../model/robot.urdf) 是具有相同电机限值、用于重建网格修复版的输入。

文件名采用 `对象_参数或改动_结果或用途_YYYYMMDD_HHMM`，时间用北京时间。例如 `跳跃_48V驱动31.7Nm制动34.4Nm_净空8.01cm_16关节采样_20261130_2346.csv`。验证新版后把被替代的模型和数据移入 `old/<类型>/`，记录版本时间、归档时间、变更及继任版本。维护步骤见 [工程规则](../AGENTS.md)，历史文件见 [归档记录](../old/README.md)。

本版 Git 标签为 `model-h55-axis-20261211-2241`。旧模型及其网格见 [URDF 归档](../old/urdf/)。

## 运行

```bash
cd ~/wheeled_robot_mujoco_ws
.venv/bin/python script/check_simulation.py
.venv/bin/python -m mujoco.viewer --mjcf=model/scene.xml
```

`model/scene.xml` 是带地面和自由底座的 MJCF。零关节角下，最低处离地 1 cm。这个场景用于被动落地和接触检查，电机控制尚未配置，施加重力后关节会弯曲。四个轮轴支持连续旋转。

要在另一台电脑直接导入 URDF，把 `model/robot_fixed.urdf` 和同目录的 `meshes/` 一起复制。要导入带地面的版本，把 `model/scene.xml` 与 `meshes/` 一起复制。

## 原地跳跃

在工程目录运行以下命令。图形窗口会循环演示下蹲、蹬地、腾空收腿、落地缓冲和站稳，按 `R` 可随时回到初始站姿。

```bash
cd ~/wheeled_robot_mujoco_ws
.venv/bin/python script/run_mujoco_jump.py
```

运行 `.venv/bin/python script/run_mujoco_jump.py --check` 可无窗口验证一次跳跃。32.760 kg 版在 MuJoCo 3.11.0 中连续腾空 0.258 秒，最低轮缘最高离地 8.6 厘米，机身相对站姿最高上升 15.8 厘米，落地后恢复四轮站姿。下表和功率报告为质量修订前的数据。

跳跃由腿部力矩和地面反作用力产生，按轮地接触判断离地和着地。初始站姿膝关节夹角为 75°，轮胎使用圆柱形碰撞体，膝关节连续旋转。每 2 ms 同步记录 16 个关节的仿真施加力矩和积分前的输出轴转速，正负方向沿各自的 URDF 关节轴。图用阴影标出四轮腾空区间，CSV 同时包含 rpm 和 rad/s。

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
