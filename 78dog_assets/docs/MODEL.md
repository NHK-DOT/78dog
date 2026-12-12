# 78dog 模型与仿真说明

本文描述交接包的 CAD 验证模型。命令均从解压后的包根目录执行，环境与 PPO 训练入口见 [交接说明](../../README.md)。控制演示不是训练策略。

## 当前模型和文件

导入 [robot_fixed.urdf](../model/robot_fixed.urdf) 或带自由底座和地面的 [scene.xml](../model/scene.xml)，保留同级 `meshes/` 目录。两者各引用 665 个 STL；另有 5 份修复前的薄片供 [原始 URDF](../model/robot.urdf) 使用。模型坐标为 +Y 朝前、+X 朝右、+Z 朝上。

| URDF 项目 | 当前值 |
| --- | --- |
| 结构 | 17 个连杆，16 个转动关节，装机质量估值合计 32.760 kg。每个 STL 分别用于外观与碰撞。 |
| 髋、大腿、小腿，共 12 轴 | 每轴 `effort=34.4` N·m，`velocity=43.36` rad/s。34.4 为制动峰值，驱动峰值 31.7 N·m 在控制器中设置。48 V 空载速度由厂家 60 V 数据估算。 |
| H55 轮，共 4 轴 | 每轴 `effort=9.0` N·m，`velocity=124.09291` rad/s，对应厂家 48 V 空载 1185 rpm。 |
| 关节 | 四髋、四大腿、四小腿和四轮均为 `continuous`。`scene.xml` 的 16 个铰链没有角度硬限位，另有一个自由底座。控制目标裁剪与物理限位是两件事。 |
| 阻尼与转子惯量 | 腿部和轮的仿真粘滞阻尼分别为 0.05、0.01 N·m·s/rad，干摩擦为 0。场景的输出轴 armature 分别为 0.0072、0.0005 kg·m²。 |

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

基础自检用的 [RemoteRobot.step_policy](../script/remote_control.py) 每次推进一个 2 ms 物理步。该接口将从 URDF 零位起算的 `1.45 × action` 弧度裁剪到 ±125°，不能直接输入 MoE 原始动作。S45、S47、S48 用 [独立部署入口](../script/run_rc2027_moe.py)，按训练站姿叠加腿角增量，单独解码轮速，并执行坐标映射、延迟、滤波和 48 V 限矩。

IM6014 按 535 g、Φ65×60 mm、减速比 38/3 建模。输出端转子惯量取 4.5×10⁻⁵ × (38/3)² ≈ 0.0072 kg·m²，电机侧惯量为尺寸估值。DM-H55 轮本体绕转轴的惯量约 0.00425 kg·m²，场景只追加 0.0005 kg·m²。本仓库的 48 V 力矩包络在 `script/motor_limits.py`，铜损系数 R/Kt² 尚无可复核的数值来源。

## 无窗口运行

```bash
python 78dog_assets/script/check_bundle.py
python 78dog_assets/script/run_mujoco_demo.py --check
python 78dog_assets/script/run_mujoco_jump.py --check
python 78dog_assets/script/run_rc_course.py --check --route ramp
```

第一条检查模型、站姿和自碰。其余为已有控制器的往返滚动、原地跳跃和坡道航点检查。跳跃分别报告最低轮缘净空与机身升高。`scene.xml` 本身没有执行器，直接打开只会被动落地。演示程序保留车轮外观，在运行时将胎面碰撞几何改为半径 70.4 mm 的圆柱。

有图形桌面时可运行 `python 78dog_assets/script/run_rc_course.py --manual` 进入遥控模式。导出曲线另需 Matplotlib，输出在 `78dog_assets/artifacts/` 下。

## 机头数据

包内 `78dog_assets/vendor/mid360s-reference/` 仅含深度内参、相机与雷达的相对变换、扫描角序列和射线周期。默认按脚本位置读取，不依赖原机器的主目录；显式设置 `RC_SENSOR_WS` 时改读该目录下的 `vendor/mid360s-reference/`。模拟深度图需要可用的 OpenGL 渲染环境。传感器原点默认为机身前方 205 mm、上方 185 mm，不能当作低位机头试验的 335 mm、100 mm。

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

本包使用已生成的模型。原始 CAD、修复与重建工具仍由主工作区维护，不在交接包内。
