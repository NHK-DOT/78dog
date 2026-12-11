# 16-DOF 轮足机器人 (`dog`, 38.3 kg) 实车与 Sim2Sim 独立部署包

本目录（`deploy_dog/`）为 **100% 独立自包含部署包**，**完全不依赖 `mjlab` 或 `rsl_rl` 训练框架**，可直接拷贝至车载工控机（x86 / Jetson Orin ARM64）运行。

---

## 1. 目录结构

```text
deploy_dog/
├── README.md                          # 部署说明、关节/轴向契约、MIT力控公式与实车上电SOP
├── configs/
│   ├── flat.yaml / .json              # Stage 1 平地全向巡航 (53维纯本体观测 -> 16维动作)
│   ├── rough.yaml / .json             # Stage 2A 复杂地形盲走 (53维纯本体观测 -> 16维动作，无雷达主力模式)
│   ├── crawl.yaml / .json             # Stage 2B 超低姿匍匐潜行 (53维纯本体观测，0.20m低姿默认角)
│   ├── stepstone.yaml / .json         # Stage 3 梅花桩感知通行 (326维 = 53本体 + 273地面高程图)
│   ├── full_obstacle.yaml / .json     # Stage 4 旗舰全障碍+限高+梅花桩 (347维 = 53本体 + 273地面高程 + 21顶部净空)
│   └── hardware_mapping.yaml          # 实车电机下标重排、轴向符号翻转、编码器零点偏置与急停保护配置
├── models/
│   ├── flat/                          # 每个模式均同时提供 4 种等价权重格式：
│   ├── rough/                         #   - policy.onnx           (ONNX Opset 17，支持 ONNXRuntime / TensorRT)
│   ├── crawl/                         #   - policy.jit.pt         (TorchScript，支持 LibTorch C++ / PyTorch)
│   ├── stepstone/                     #   - policy_weights.npz    (纯 NumPy 权重，仅需 numpy 即可 0.05ms 极速推理)
│   └── full_obstacle/                 #   - actor_state_dict.pt   (PyTorch 原始 Actor state_dict)
├── inference/
│   ├── controller.py                  # 核心推理控制器 DogDeploymentController & 硬件映射适配器 HardwareAdapter
│   └── real_robot_loop_template.py    # 50 Hz 实车控制主循环模板（填入电机SDK读写与IMU/雷达即可上车）
├── robot_model/
│   ├── dog_deploy.xml                 # 独立 MuJoCo 物理模型（16个执行器严格按策略顺序排列）
│   └── assets/*.stl                   # 19 个刚体二进制网格
└── verify_sim2sim.py                  # 纯独立 MuJoCo 闭环验证脚本（一键验证 5 套模型与 3 种推理后端）
```

---

## 2. 控制频率与核心物理契约（实车必读！）

### 2.1 控制时序
- **策略推理频率**：**`50 Hz`**（`policy_dt = 0.02 s`）。
- **底层电机驱动频率**：建议电机驱动器内部运行 **`500 ~ 1000 Hz`** MIT 阻抗控制（仿真对应 `0.005 s × decimation 4`）。

### 2.2 关节排列顺序（严格按 `FL, FR, RL, RR`！）
- **12 个腿部位置控制关节（`action[0:12]` / `joint_pos` / `joint_vel`）**：
  ```text
  [0] FL_hip_joint    [1] FL_thigh_joint   [2] FL_calf_joint
  [3] FR_hip_joint    [4] FR_thigh_joint   [5] FR_calf_joint
  [6] RL_hip_joint    [7] RL_thigh_joint   [8] RL_calf_joint
  [9] RR_hip_joint   [10] RR_thigh_joint  [11] RR_calf_joint
  ```
- **4 个轮部速度控制关节（`action[12:16]` / `wheel_vel`）**：
  ```text
  [0] FL_wheel_joint  [1] FR_wheel_joint   [2] RL_wheel_joint   [3] RR_wheel_joint
  ```
> **硬件顺序注意**：若实车 CAN 总线按 `FR, FL, RR, RL` 顺序排列，无需改动策略代码，直接在 `configs/hardware_mapping.yaml` 中将 `leg_motors_12.hw_indices` 改为 `[3,4,5, 0,1,2, 9,10,11, 6,7,8]`、`wheel_motors_4.hw_indices` 改为 `[1, 0, 3, 2]` 即可。

### 2.3 关节旋转轴向与名义站姿（膝内收 `><` X 构型）
- 机器人坐标系遵循右手 REP-103：**`+X` 朝前，`+Y` 朝左，`+Z` 朝上**。
- **默认名义关节角 `default_leg_joint_pos_rad`**：
  - `flat` / `rough` / `stepstone` / `full_obstacle`（标称站高 `0.47 m`）：
    `hip = 0.0 rad`, `thigh = +0.75 rad`, `calf = -1.50 rad`（四腿数值完全一致，呈前后对称膝内收 `><` 站姿）。
  - `crawl`（标称低姿高 `0.20 m`）：
    `FL/RL_hip = +0.35 rad`, `FR/RR_hip = -0.35 rad`, `thigh = +1.32 rad`, `calf = -2.45 rad`。
- **关键轴向提醒（后腿俯仰/膝关节轴向）**：
  - 模型中前腿 `FL/FR` 的 `thigh/calf` 旋转轴为 `(0, +1, 0)`，而后腿 `RL/RR` 的 `thigh/calf` 旋转轴为 **`(0, -1, 0)`**（这样 `+0.75 / -1.50` 在前后腿上都表示膝盖向机身中心内收 `><`）。
  - 如果实车后腿电机编码器定义绕 `+Y` 为正（即摆出 `><` 站姿时后腿读数为 `thigh = -0.75, calf = +1.50`），只需在 `configs/hardware_mapping.yaml` 中把 `RL/RR` 对应的 `axis_signs` 设为 `-1.0`！
  - 四个轮关节轴向统一为 `(0, +1, 0)`：**正角速度 `+dq` 均使车轮向前滚动（推动机身向 `+X` 运动）**。

---

## 3. 观测向量（Observation）逐维定义

所有网络均**不使用 RunningMeanStd 归一化**（`obs_normalization = False`），直接按下方缩放系数拼接为 `float32` 向量输入网络：

| 切片下标 | 名称 | 维度 | 计算公式与单位 |
| :--- | :--- | :---: | :--- |
| `[0:3]` | `base_ang_vel` | 3 | 机体系陀螺仪角速度 `[wx, wy, wz] (rad/s) * 0.25` |
| `[3:6]` | `projected_gravity` | 3 | 世界重力单位向量 `[0, 0, -1]` 投影到机体系（平放站立时为 `[0, 0, -1]`），缩放 `1.0` |
| `[6:9]` | `command` | 3 | 期望速度指令 `[vx (m/s), vy (m/s), wz (rad/s)]`，缩放 `1.0` |
| `[9:21]` | `joint_pos` | 12 | 12 个腿关节相对角度 `(q_leg - default_leg_pos) (rad) * 1.0` |
| `[21:33]` | `joint_vel` | 12 | 12 个腿关节角速度 `dq_leg (rad/s) * 0.05` |
| `[33:37]` | `wheel_vel` | 4 | 4 个轮关节角速度 `dq_wheel (rad/s) * 0.05` |
| `[37:53]` | `actions` | 16 | **上一拍策略输出的原始未滤波动作 `raw_action[t-1]`**（首拍全 `0`） |
| `[53:326]` | `height_scan` *(仅 `stepstone` & `full_obstacle`)* | 273 | 航向对齐（去除 Roll/Pitch）机体系下 `13×21` 地面高程图：`x ∈ [-0.80, +0.80] m`, `y ∈ [-0.50, +0.46] m`, 分辨率 `0.08 m`，展平顺序 `idx = row_y * 21 + col_x`，数值 `clip(z_base - z_ground, -1.0, +1.0)`，无效点填 `+1.0` |
| `[326:347]` | `ceiling_scan` *(仅 `full_obstacle`)* | 21 | 航向对齐机体系下 `3×7` 顶部限高净空图：`x ∈ [-0.25, +0.95] m`, `y ∈ [-0.20, +0.20] m`, 分辨率 `0.20 m`，展平顺序 `idx = row_y * 7 + col_x`，数值 `clip(z_ceiling - z_base, -0.35, +1.0)`，头顶无遮挡填 `+1.0` |

> `inference/controller.py` 内置了 `encode_pointcloud_scans(points_body_xyz, quat_wxyz)`，可直接将激光雷达/深度相机在 `base_link` 系下的原始三维点云 `(M, 3)` 自动去倾斜并编码为上述 `273` 维与 `21` 维向量。

---

## 4. 动作滤波与 MIT 电机控制律

每 `20 ms`（50 Hz）推理得到 `raw_action[0:16]` 后：

1. **双抽头低通滤波（与训练完全一致）**：
   - 腿部 5 Hz（`alpha_leg = 0.46651194`）：`a_leg_filt = 0.46651194 * a_leg_raw[t] + 0.53348806 * a_leg_raw[t-1]`
   - 轮部 15 Hz（`alpha_wheel = 0.84815596`）：`a_wheel_filt = 0.84815596 * a_wheel_raw[t] + 0.15184404 * a_wheel_raw[t-1]`
2. **目标位置与目标轮速换算**：
   - 外展髋关节（`FL_hip, FR_hip, RL_hip, RR_hip`）：`q_des = offset + 0.125 * a_leg_filt`
   - 俯仰大腿与膝关节（`*_thigh, *_calf`）：`q_des = offset + 0.25 * a_leg_filt`
   - 四轮期望转速（`*_wheel`）：`dq_des = 6.0 * a_wheel_filt`（`rad/s`）
3. **底层电机 MIT 阻抗控制参数**：
   - **髋/大腿电机（8个）**：`Kp = 120.0 N·m/rad`, `Kd = 3.5 N·m·s/rad`, `dq_des = 0`, `tau_ff = 0`, 峰值限幅 **`±60 N·m`**
   - **膝关节电机（4个）**：`Kp = 120.0 N·m/rad`, `Kd = 3.5 N·m·s/rad`, `dq_des = 0`, `tau_ff = 0`, 峰值限幅 **`±110 N·m`**
   - **轮电机（4个）**：`Kp = 0.0`, `Kd = 6.0 N·m·s/rad`, `q_des = 0`, `tau_ff = 0`, 峰值限幅 **`±28 N·m`**

---

## 5. 快速自检与实车上电流程

### 5.1 运行独立 Sim2Sim 闭环验证
```bash
python deploy_dog/verify_sim2sim.py
```

### 5.2 实车安全上电四步法
1. **悬空标零与方向核对**：将机器狗吊起或架空，运行传感器打印，确认机身前倾时 `projected_gravity[0] > 0`、左倾时 `projected_gravity[1] > 0`，手动摆成膝内收 `><` 站姿时 12 个关节读数接近 `[0, +0.75, -1.50] × 4`。
2. **低压柔顺缓起测试**：在 `configs/hardware_mapping.yaml` 中设 `kp_scale: 0.35`，运行 `inference/real_robot_loop_template.py`（`mode="flat"`，指令 `[0, 0, 0]`），确认 3 秒余弦平滑缓起不抽搐、车轮轻微正推时阻尼方向正确。
3. **平地盲走联调**：恢复 `kp_scale: 1.0`，落地运行 `mode="flat"` → `mode="rough"`，测试前后平移与原地差速转向，以及 `mode="crawl"` 低姿切换。
4. **接入点云全障碍运行**：将雷达去畸变局部点云转换到 `base_link` 坐标系传入 `pointcloud_body_xyz`，切换 `mode="stepstone"` 或旗舰 `mode="full_obstacle"`。
