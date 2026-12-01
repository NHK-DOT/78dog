# 78dog 平地直行策略

Isaac Sim 5.1.0、Isaac Lab 2.3.2、RSL-RL 5.0.1。训练使用 RTX A2000 6 GB，64 环境、PPO 80 轮、163840 个环境步，随机种子 42。[下载策略和评估数据](../artifacts/zip/78dog平地滚动_48V_PPO80轮_前进0.802倒车0.792mps_20261201_2016.zip?raw=1)

| 连续指令 | 目标速度 (m/s) | 机身实际前向速度 (m/s) |
| --- | ---: | ---: |
| 前进 | +0.8 | +0.802 |
| 停车 | 0 | +0.008 |
| 倒车 | −0.8 | −0.792 |
| 停车 | 0 | −0.006 |

各指令持续 3 秒，速度取后 1.5 秒均值。64 个同模型平地环境完成序列，跌倒终止次数为 0。另从磁盘加载权重，在 8 个环境复测，四项速度按上表精度一致。评估范围为仿真平地直行，地形、摩擦和载荷固定。

## 回放

在本机仓库根目录运行。窗口循环播放前进、停车、倒车、停车，关闭窗口可退出。

```bash
unzip -o artifacts/zip/78dog平地滚动_48V_PPO80轮_前进0.802倒车0.792mps_20261201_2016.zip -d ~/IsaacLab/logs/rsl_rl/78dog_replay
~/isaacsim/python.sh script/train_isaac_rolling.py --play \
  --checkpoint ~/IsaacLab/logs/rsl_rl/78dog_replay/model_79.pt \
  --kit_args="--/persistent/isaac/asset_root/cloud=$HOME/isaacsim_assets/Assets/Isaac/5.1"
```

## 训练

```bash
~/isaacsim/python.sh script/train_isaac_rolling.py --headless --num_envs 64 --iterations 80 \
  --kit_args="--/persistent/isaac/asset_root/cloud=$HOME/isaacsim_assets/Assets/Isaac/5.1"
```

每次训练在 `~/IsaacLab/logs/rsl_rl/78dog_flat/` 下创建独立目录，保存权重、TensorBoard 日志、转换模型和最终评估。

训练副本从现行 URDF 导入 17 个刚体和 16 个关节，整机质量 38.292 kg。四轮改为连续转动，胎面用半径 70.4 mm 的圆柱，其他刚体各用一个碰撞凸包，并关闭自碰撞。腿部使用原 URDF 关节限位。大腿和膝关节的初始角度绝对值分别为 0.73、1.46 rad，前后腿镜像。

策略以 50 Hz 读取目标速度和机身、关节状态，输出一个四轮共享目标轮速和前后两对腿的四项关节角修正。髋关节维持站姿。底层每 4 ms 用轮速 P 环和腿部 PD 环计算力矩，并应用 48 V 下 H55、IM6014 的转速–力矩限幅。奖励按机身坐标系 +Y 方向的实际速度计算。
