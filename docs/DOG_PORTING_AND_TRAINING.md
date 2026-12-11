# 新 16-DOF 轮足机器人 (`dog`) 全流程适配、标定与渐进式 RL 训练报告

## 1. 模型替换与 MJCF 几何/动力学转换

- **原始 CAD 资源**：`C:\Users\Administrator\Downloads\dog`（已备份至本地忽略目录 `dog_raw/`，含 SolidWorks 导出的 `robot.urdf` 与 665 个部件级 STL 网格）。
- **转换脚本**：`tools/convert_dog_urdf_to_mjcf.py`
- **生成模型**：`dog/dog.xml` + `dog/assets/*.stl`（按刚体合并为 19 个二进制 STL，`base_link` 自动按 `<160,000` 三角面切分为 `base_link_0.stl` / `base_link_1.stl` 以满足 MuJoCo 200k 面片上限）。
- **坐标系与关节轴对齐**：
  - 原始 URDF 为 `+Y` 朝前、`+X` 朝右、`+Z` 朝上；通过精确绕 $Z$ 轴旋转 $-90^\circ$ 变换至 `mjlab` 标准右手系（`+X` 朝前、`+Y` 朝左、`+Z` 朝上）。
  - 四腿呈前后镜像膝内收 `><`（X 型）构型（轴距 `0.580 m`、轮距 `0.488 m`，四轮位于机身最外侧 `x = ±0.29 m`，上楼/越墙时轮子优先触碰台阶而非膝关节磕碰）。
  - 前腿 `FL/FR` 俯仰轴设为 `0 1 0`，后腿 `RL/RR` 俯仰轴设为 `0 -1 0`，四轮连续旋转轴统一为 `0 1 0`（偏航符号 `WHEEL_SIDE_SIGNS = (-1, +1, -1, +1)`），使四腿名义站姿与匍匐关节角完全对称统一。
  - 正运动学（FK）相对原始 URDF 误差： **`5.77e-8 m`**；整机总质量：**`38.2920 kg`**（机身 `14.0 kg`，单腿+轮约 `6.073 kg`，约为 `go2w` 的 `2.0` 倍）。

## 2. 工程标定参数汇总 (`src/robot/naming.py` & `src/robot/robot_cfg.py`)

| 参数项 | 标定值 | 说明 |
| :--- | :--- | :--- |
| 整机总质量 | `38.292 kg` | URDF 惯性张量精确继承 |
| 轮半径 `WHEEL_RADIUS` | `0.0705 m` | 轮胎网格外径实测 |
| 轮距 `WHEEL_TRACK` | `0.488 m` | 左右轮心间距（`y = ±0.244 m`） |
| 名义站姿 `STAND_JOINT_POS` | `hip=0.0, thigh=0.75, calf=-1.50` | 轮底离地余量 `+1.3 mm`，标称站高 `0.47 m` |
| 名义低姿 `CRAWL_JOINT_POS` | `hip=±0.35, thigh=1.32, calf=-2.45` | 标称匍匐基座高 `0.20 m`（顶高约 `0.32 m`） |
| 腿部 PD 增益 | `Kp = 120.0 N·m/rad`, `Kd = 3.5 N·m·s/rad` | 按 38.3 kg 整机质量工程匹配 |
| 轮速阻尼增益 | `Kd_wheel = 6.0 N·m·s/rad` | 匹配差速转向（skid-steer）横摆力矩需求 |
| 关节峰值力矩 | `hip/thigh = 60 Nm`, `calf = 110 Nm`, `wheel = 28 Nm` | 匹配中型轮足电驱规格 |

契约与冒烟测试验证：
- `tools/check_go2w_contract.py`：**40 / 40 项全部通过**。
- `tools/smoke_build_env.py`：**全部 9 个注册 `Robot-*` 环境 100 步零动作站立冒烟全部通过**（`terminations = 0`）。

## 3. `train-kline` 实时监控发现并修复的 4 处核心问题

实时监控服务：`tools/train-kline.pyz`（映射于 `http://127.0.0.1:8791/`，配套查询工具 `tools/kline_monitor.py`）。

1. **平地阶段 `stand_still` / `hip_deviation` 误罚连续轮转角**：
   - `src/robot/mdp/rewards.py` 中动态创建的 `SceneEntityCfg` 未调用 `.resolve()`，`joint_ids` 退化为 `slice(None)`，导致把无限累加的轮关节角度 `q_wheel` 计入静止关节偏差（K 线捕获 `stand_still = -0.435`）。修复显式索引解析后降至 `-0.0025`。
2. **低姿爬行阶段 `wheel_roll_tracking` 被误删与零截断锁死**：
   - `src/robot/config/env_cfgs.py` 中 `crawl_env_cfg` 在添加 `wheel_roll_tracking` 后又在尾部 `.pop()` 删除，叠加 `only_positive_rewards=True` 导致低姿初期奖励被截断为 0。修复后 `Crawl` 平均奖励从 `57.9` 跃升至 **`264.14`**，回合长度满额 `1500/1500`。
3. **梅花桩阶段 `wheel_slip` 索引错位与 `pit_contact` 负负得正**：
   - `src/robot/mdp/stepstone.py` 中 `wheel_slip` 同样因未解析 `joint_ids` 读到了前 4 个关节（含 `FL` 腿关节），且 `pit_contact` 的 `weight=-2.0` 与默认 `scale=-1.0` 相乘变成 `+2.0` 正向加分。全部修复并按 `0.488 m` 轮距对齐双排桩间距（`0.48 m`）与窄桥最窄宽度（`0.68 m`）。
4. **全障碍赛道 `anti_leg_dangling_penalty` 二次方悬空惩罚导致 Critic 爆炸**：
   - `s4_hard4tracks` 第 72 轮 K 线捕获 `Loss/value` 飙升至 `1972.5`：当单轮在窄桥或高墙边缘悬空超过 `1s` 时未截断二次项产生巨额负脉冲。对单轮超时项增加 `max=0.80` 限幅后，`Loss/value` 全程稳定在 `2.5 ~ 3.5`。

## 4. 全阶段从零渐进式训练结果与权重路径

| 阶段 | 任务 ID | 最终权重路径 | 核心收敛指标 |
| :--- | :--- | :--- | :--- |
| Stage 1 | `Robot-Flat-v0` | `logs/rsl_rl/dog_flat/2026-12-01_03-06-48_s1_tuned/model_199.pt` | `mean_reward = 141.42`, `ep_len = 992.9/1000`, `error_vel_xy = 0.321` |
| Stage 2A | `Robot-Rough-v0` | `logs/rsl_rl/dog_rough/2026-12-01_03-50-09_s2_rough_all/model_199.pt` | 8 类地形全开，`ep_len = 1000/1000`, 轮速跟踪比 `97.9%`, 楼梯/斜坡 `level > 2.3` |
| Stage 2B | `Robot-Crawl-v0` | `logs/rsl_rl/dog_crawl/2026-12-01_04-08-02_s2_crawl_tuned/model_159.pt` | `mean_reward = 264.14`, `ep_len = 1500/1500`, `crawl_height = 1.494/1.50` |
| Stage 3 | `Robot-StepStone-v0` | `logs/rsl_rl/dog_stepstone/2026-12-01_05-13-39_s3_stepstone_resume/model_498.pt` | `53->326` 维扩展热启，峰值推进 `6.66 m`, `stone_coverage` 峰值 `0.505` |
| Stage 4 | `Robot-FullObstacleStepStone-v0` | `logs/rsl_rl/dog_full_obstacle/2026-12-01_06-27-56_s4_hard4tracks_v4/model_797.pt` | `326->347` 维顶部雷达扩展 + 三轮课程精调，`terrain_levels/mean = 5.87/7.0`, **128 环境总通关率 `76.6%` (`Level 0~2: 100%`, `Level 3: 93.8%`, `Level 6: 87.5%`)** |

## 5. Stage 4（4 套真碰撞高难全障碍 + 深坑梅花桩赛道）128 环境纯 RL 基准对比

评测设置：`128` 并行环境（`8` 难度等级 × `4` 套不同障碍组合赛道，零脚本动作、100% 纯 RL 策略闭环输出，终点距离 `14.16 m`）：

| 难度 / 赛道 | Stage 4A (`model_299.pt`) | Stage 4B (`model_548.pt`) | Stage 4C (`model_797.pt`) |
| :--- | :---: | :---: | :---: |
| **总通关率 (Overall)** | `23.4%` (30/128) | `50.8%` (65/128) | **`76.6%` (98/128)** |
| **平均最大推进 (`mean_dx`)** | `7.25 m` | `10.98 m` | **`12.62 m` (中位数 `14.17 m`)** |
| Level 0 | 100.0% | 100.0% | **100.0%** (16/16) |
| Level 1 | 87.5% | 100.0% | **100.0%** (16/16) |
| Level 2 | 0.0% | 81.2% | **100.0%** (16/16) |
| Level 3 | 0.0% | 87.5% | **93.8%** (15/16) |
| Level 4 | 0.0% | 18.8% | **68.8%** (11/16) |
| Level 5 | 0.0% | 18.8% | **62.5%** (10/16) |
| Level 6 | 0.0% | 0.0% | **87.5%** (14/16) |
| Level 7 (极限超轮径墙) | 0.0% | 0.0% | `0.0%` (`avg_dx = 8.45 m`) |
| `combo0_classic_extreme` | 25.0% | 56.2% | **68.8%** (22/32) |
| `combo1_gap_wall_stairs` | 25.0% | 53.1% | **71.9%** (23/32) |
| `combo2_bridge_tilt_gantry` | 21.9% | 46.9% | **84.4%** (27/32) |
| `combo3_chaos_shuffled` | 21.9% | 46.9% | **81.2%** (26/32) |

## 6. 高难度 4 赛道组合纯 RL 全程通关高清演示视频

使用最终权重 `model_797.pt` 在高难度 **Level 6** 上连续一镜到底录制 4 套完全不同障碍组合赛道（`1280×720 @ 50 FPS`，共 `4240` 帧 / `84.8 s`），**4/4 赛道全部一次性满分冲线**：
- `Col 0 (combo0_classic_extreme)`：**PASSED**（`max_dx = 14.83 / 14.16 m`，`992` 帧）
- `Col 1 (combo1_gap_wall_stairs)`：**PASSED**（`max_dx = 14.79 / 14.16 m`，`1028` 帧）
- `Col 2 (combo2_bridge_tilt_gantry)`：**PASSED**（`max_dx = 14.74 / 14.16 m`，`1027` 帧）
- `Col 3 (combo3_chaos_shuffled)`：**PASSED**（`max_dx = 14.76 / 14.16 m`，`1133` 帧）

视频文件位置：
- 桌面直达：`C:\Users\Administrator\Desktop\新狗dog_纯RL真碰撞_4套高难全障碍与梅花桩_全程.mp4`
- 工程归档：`assets/videos/dog_pure_rl_4combos_hard.mp4`

