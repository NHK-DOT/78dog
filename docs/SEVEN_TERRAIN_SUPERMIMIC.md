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
