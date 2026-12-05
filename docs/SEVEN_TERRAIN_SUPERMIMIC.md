# 78dog 七地形 SuperMimic 联合训练

一套策略在现行 RC 场地的七项障碍入口分别采集轨迹、联合训练。每种地形采集 16 段，共 112 段、44,544 个 20 ms 状态转移。动作仍为 12 腿轴目标和 4 轮速度目标。七地形任务将腿角相对标称站姿的动作范围扩大至 ±0.85 rad，保留关节行程和 48 V 电机限矩。[训练权重](../model/policies/78dog_seven_terrain_supermimic.pt?raw=1) · [任务定义](../script/seven_terrain_task.py) · [逐次闭环对照 CSV](../artifacts/csv/78dog七地形_SuperMimic三起点_42次冻结闭环对照_20261205_2329.csv)

## 训练条件

采用一个种子 73。上层导航按场地航点给出机身速度和偏航指令，同时提供已知的障碍类别。策略读取 10 帧本体历史、162 个地面高程和 21 个上方净空采样。高程来自碰撞几何；限高梁按水平投影查询梁底高度，查询有 5 cm 的覆盖余量。输入依赖仿真真值。

采集器在 CPU MuJoCo 中从带随机横移和偏航的独立入口起步，探索贴地滚动、对角抬轮和前摆，限高架尝试四腿收缩。每段最多 8 秒；有限探索范围限制了可学习的成功动作。训练不将参考动作视作已通过障碍的示范。RTX A2000、PyTorch 2.14.0+cu130 上对七类等概率采样，完成 2,200 次监督更新和 650 次可微推演更新。每次推演 8 步。奖励评价机身速度误差、偏离路线、姿态失稳、动作变化和限高区身高。赛事踩桩及逐级台阶接触条件用于闭环验收，尚未作为独立奖励项。

首次实验的价值估计超出了全惩罚奖励的合理范围，因此在同一采集数据上重新训练，将价值输出约束在 −100 到 0。此页的数据来自修正后的冻结权重。采集和验收使用 CPU 求解物理，神经网络训练使用 GPU；部署推理在 CPU 上验证。

## 闭环验收

从名义位姿以及横移 ±4.5 cm、相应偏航 ∓0.07 rad 的两个独立位姿启动，每项每策略跑 3 次，最多 15 秒。每个 2 ms 物理步记录轮与场地的有效接触，按整车碰撞包络判断越过出口，再核查逐地形条件。判据是仿真证据筛查，不能替代比赛裁判。有限时长、单训练种子，同一套场地布局。

| 地形 | 训练转移 | 新策略三次平均最大路线进度 | 原滚动策略三次平均最大路线进度 | 新策略完整通过 |
|---|---:|---:|---:|---:|
| 沟壑组合 | 6,335 | 1.050 m | 1.943 m | 0/3 |
| 梅花桩 | 6,400 | 0.608 m | 0.240 m | 0/3 |
| 单木桥 | 6,209 | 1.102 m | 2.885 m | 0/3 |
| 限高框架 | 6,400 | 0.435 m | 0.390 m | 0/3 |
| 高墙 | 6,400 | 0.823 m | 1.104 m | 0/3 |
| 轮胎阵 | 6,400 | 0.307 m | 0.706 m | 0/3 |
| 砖木坑 | 6,400 | 0.366 m | 0.706 m | 0/3 |

路线进度按机身中心投影到当前航段计算。新策略的 21 次均超时，完整通过 0/21。梅花桩的进度超过原策略，但未记录到小桩顶面承重。原滚动策略在单木桥两次驶过出口，两次均出现四轮同时触及桥侧地面，桥面无轮顶面支撑记录；这两次也未通过。原策略的完整通过合计同为 0/21。首页的三项视频对应之前的滚动实验。

## 重跑

从 SuperMimic 分支根目录执行。上游源码检出 `b06b009c264973fad992402e5631a9192a0ee53c`，本机训练环境为 Python 3.12、CUDA 版 PyTorch 2.14.0、MuJoCo 3.11.0。采集数据较大，可以用下列命令重新生成。测试已发布的权重只需运行最后一行。

```bash
export PYTHONPATH="$HOME/supermimic_ws/sdog_supermimic"
export OPENBLAS_NUM_THREADS=1
runner="$HOME/supermimic_ws/78dog-cuda/bin/python"
"$runner" script/run_seven_terrain.py collect --dataset /tmp/78dog_seven_terrain_data.pt
"$runner" script/run_seven_terrain.py train --device cuda --dataset /tmp/78dog_seven_terrain_data.pt --checkpoint /tmp/78dog_seven_retrained.pt
"$runner" script/run_seven_terrain.py evaluate --checkpoint model/policies/78dog_seven_terrain_supermimic.pt --csv /tmp/78dog_seven_eval.csv
```

## 限高架整机净空专项

旧 GIF 执行手写的连续策略。每 20 ms，`features` 根据车头、车尾和框架的距离连续混合站姿和低姿，`targets` 用两行几何控制参数生成腿轴目标和轮速。代码中没有离散动作阶段或定时切换。训练先在 MuJoCo 中搜索参数，再通过上游 SuperMimic 的 `WorldModel` 做小幅梯度优化。冻结回放只加载 `weights`。发布的训练前权重与最终检查点内的 `actor.prior` 一致。[执行源码](../script/train_gantry_clearance.py) · [世界模型训练](../script/fit_gantry_world_model.py) · [训练前参数](../model/policies/78dog_gantry_clearance_search_prior.pt?raw=1) · [上游世界模型源码](https://github.com/Lain-Ego0/sdog_supermimic/blob/b06b009c264973fad992402e5631a9192a0ee53c/agents/supermimic/world_model.py)

这次单独训练了限高架策略，采用低位机头外壳、URDF 腿轴行程和 48 V 电机限矩。每 20 ms 给出 12 轴关节目标和 4 路轮速。策略直接读取仿真中的整机外形和框架位置。前后腿的低姿目标分别参与搜索，两侧共享镜像参数。收腿方向只作为轨迹诊断。此项训练使用独立权重。[冻结权重](../model/policies/78dog_gantry_clearance_supermimic.pt?raw=1) · [逐次验收 CSV](../artifacts/csv/78dog限高架_SuperMimic整机净空_六起点冻结验收_20261206_0044.csv)

梁底离地 290 mm。只要整机的前后范围与框架通道重叠，每个 2 ms 物理步都要求整机最高点低于梁底、左右外缘在立柱内沿以内，并单独统计与所有横梁和立柱的实际接触。外形包括 CAD 网格、轮子和机头外壳。整机最高点可能落在横梁水平投影以外，净空越界与实际接触分别记录。整机出框要求车尾越过出口平面。起身停稳要求从架外连续 1 s 保持四轮承重、站姿关节误差小于 0.16 rad、机身线速度小于 0.02 m/s、角速度小于 0.06 rad/s。

以先前的专项权重为起点，先在三个训练位姿下搜索三代，每代 12 组参数。随后以当前策略采集两轮各 4,000 个 MuJoCo 状态转移，在 GPU 上拟合 SuperMimic 世界模型并优化策略。训练损失使用 8 mm 净空与侧距余量，另计出框后的站姿误差和运动速度。冻结策略在六组起点实测如下。

| 起始 x (m) | 横移 (mm) | 偏航 (rad) | 最小顶部净空 (mm) | 最小侧距 (mm) | 架体接触 | 整机出框 (s) |
|---:|---:|---:|---:|---:|---|---:|
| −0.30 | 0 | 0 | −4.7 | 35.5 | 入口梁 | 12.738 |
| −0.30 | −15 | 0.020 | −8.2 | 3.4 | 入口梁 | 13.220 |
| −0.30 | 15 | −0.020 | −8.1 | 5.0 | 入口梁 | 12.862 |
| −0.35 | −30 | 0.035 | 10.1 | −7.6 | 无 | 12.294 |
| −0.35 | 30 | −0.035 | −4.6 | 40.4 | 入口梁 | 12.834 |
| −0.05 | 0 | 0 | −5.4 | 17.7 | 入口梁 | 12.048 |

第 4 组是六次中唯一全程未接触架体的一次，顶部最小净空为 10.1 mm。整机在 12.294 s 出框，侧向最大越界 7.6 mm，23 s 内未站稳，完整验收未通过。按同一起点和冻结权重复跑后，各项验收读数与 CSV 一致。动图按原速播放，每秒 10 帧。[观看完整 23 秒 GIF](../artifacts/gif/78dog限高架_SuperMimic顶部净空10.1mm_无碰架出框回放_20261206_0050.gif)

六次均曾整机出框，五次碰到入口梁，一次在保持顶部净空时超出通道侧界。23 s 内六次均未达到连续站稳条件。中心线试跑入架前整机最高点约 294.7 mm，仍收到向前的轮速指令。此前的向内收腿试跑还记录到同侧前后小腿相互接触，回站时前大腿顶到机身。训练损失中的边界惩罚尚不足以使当前策略在这组起点上可靠通过。

使用上节的 Python 环境复核冻结权重。

```bash
"$runner" script/train_gantry_clearance.py evaluate \
  --checkpoint model/policies/78dog_gantry_clearance_supermimic.pt \
  --csv /tmp/78dog_gantry_clearance_eval.csv
```

## 侧视向下折叠

这版历史实验检查了机身下降、侧视前后膝相向和前后轮保持顺序。按机身前向投影髋轴、膝轴和轮心，每个 2 ms 物理步检查膝的折向和两侧轮序。原判据漏检了膝轴中心和轮心相对于地面的位移。该平地下蹲策略未通过固定位置复核。另一个限高架 GIF 在 23 s 内有 22.152 s 至少一侧轮序颠倒或重合，最小有符号轴距为 −0.4444 m。[几何与回放检查源码](../script/check_gantry_fold.py)

独立的平地下蹲实验在同一模型上采集 32 段候选动作，共 7,680 个 20 ms 转移。先用实测的下降幅度、膝部余量和稳定性选取示范，再训练 49 输入、64 隐藏单元、16 输出的神经策略，使用上游 SuperMimic 世界模型做八步可微预测。执行时每 20 ms 由冻结网络读取本体观测与伺服目标，直接输出 12 个腿轴目标和四个轮速。采集用的示范关节目标只在训练期间使用。仿真使用低位机头外壳和 ±1.57 rad 腿轴行程。[训练与复跑源码](../script/train_downward_fold.py) · [训练权重](../model/policies/78dog_downward_fold_supermimic.pt?raw=1) · [5 秒侧视 GIF](../artifacts/gif/78dog平地下蹲_前后膝相向轮序保持_侧视折叠回放_20261206_0104.gif)

| 起始偏航 (rad) | 机身下降 (mm) | 全程最小前后轴距 (mm) | 全程最小膝部折向余量 (mm) | 最后一秒整机顶部高度 (mm) | 结束时承重轮数 |
|---:|---:|---:|---:|---:|---:|
| 0 | 74.8 | 578.8 | 45.1 | 545.2–545.7 | 4 |
| −0.035 | 74.8 | 578.8 | 45.3 | 545.3–545.7 | 4 |
| +0.035 | 74.8 | 578.8 | 45.2 | 545.2–545.6 | 4 |

这三次在平地完成侧视折叠，整机仍高于 290 mm 梁底。另作静态几何筛查，限定水平机身、前后镜像、四轮最低点高度差不超过 2 mm、侧向宽度不超过 800 mm，其他部件允许至多 2 mm 的落地误差。髋侧摆为零的 100×100 网格中，符合折向及上述几何条件的最低整机高度约 538 mm；加入 41 档对称髋侧摆的 41×40×40 网格中约为 542 mm。这里给出的是离散采样结果，尚未覆盖非对称、机身倾斜和动态过架动作。

在上节 Python 环境中运行下列命令。录 GIF 须安装 Pillow；旧限高架 GIF 录制还使用 imageio-ffmpeg。字库默认使用 Noto Sans CJK，可用 `--font` 指定路径。

```bash
"$runner" script/train_downward_fold.py evaluate --checkpoint model/policies/78dog_downward_fold_supermimic.pt
"$runner" script/train_downward_fold.py train --checkpoint /tmp/78dog_downward_fold.pt
MUJOCO_GL=egl "$runner" script/train_downward_fold.py evaluate --checkpoint model/policies/78dog_downward_fold_supermimic.pt --gif /tmp/78dog-downward.gif
gantry_csv=artifacts/csv/78dog限高架_SuperMimic整机净空_六起点冻结验收_20261206_0044.csv
gantry_weights=model/policies/78dog_gantry_clearance_supermimic.pt
"$runner" script/check_gantry_fold.py --checkpoint "$gantry_weights" --csv "$gantry_csv"
MUJOCO_GL=egl "$runner" script/record_gantry_clearance.py --checkpoint "$gantry_weights" --csv "$gantry_csv" --output /tmp/78dog-gantry.gif
"$runner" script/fit_gantry_world_model.py --initial model/policies/78dog_gantry_clearance_search_prior.pt --checkpoint /tmp/78dog_gantry_retrained.pt
```

## 膝轴与轮心固定

机身向下折叠期间，四个膝轴中心和四个轮心各自保持起始时的地面坐标，关节夹角可以改变。以旧平地下蹲 GIF 的同一冻结权重、同一起点重跑 5 s，每 2 ms 计算这八个点相对于各自起点的三维位移，并记录峰值。正向起点结果如下，两组 ±0.035 rad 起始偏航也都出现膝轴和轮心位移。

| 正向起点的峰值位移 (mm) | 左前 | 右前 | 左后 | 右后 |
|---|---:|---:|---:|---:|
| 膝轴中心 | 181.6 | 177.0 | 163.9 | 165.5 |
| 轮心 | 226.2 | 216.6 | 195.3 | 204.1 |

从该站姿做水平、同侧平面内的对称下蹲，固定膝轴后，每个髋轴必须沿以膝轴为圆心、大腿长度为半径的圆弧运动。机身下降 5 mm 时，前后髋轴所需间距为 572.11 mm，刚性机身上的实际间距为 561.71 mm。下降 74.8 mm 时所需间距为 668.26 mm。该姿态没有符合固定位置要求的水平侧视下蹲路径。

进一步放开机身水平平移、三轴转动和全部 12 个腿轴。起始姿态八点的平移雅可比矩阵秩为 17（18 个速度自由度，轮自转不改变轮心位置），其零空间内机身竖直速度分量在数值精度内为零。分别指定下降 5 mm 和 74.8 mm，每个高度取 9 组逆运动学初值，按八点位移平方和选出的最优解仍有 3.46 mm 和 74.10 mm 的最大单点误差。这两项是局部数值搜索结果。现有实验尚未得到满足八点固定条件的下蹲策略或 GIF。

使用上节环境执行 `"$runner" script/check_fixed_fold.py` 可复现几何检查。使用 `train_downward_fold.py evaluate` 可复核旧权重在三个朝向的逐点峰值位移。[固定八点的运动学检查](../script/check_fixed_fold.py) · [旧策略位移测量](../script/train_downward_fold.py)
