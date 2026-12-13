# 78dog 的 SuperMimic 训练与 CAD 验收

**[2026-12-14 RC2027 训练进度与停训记录](progress/2026-12-14-rc2027/README.md)** 记录了双卡 2,000 环境、分项成绩、八障全场测试和最后检查点。训练已停止，八障尚未通关。

这个包用 **SuperMimic 训练 32.760 kg、48 V 的 78dog**。平地和 RC2027 都从 MuJoCo 在线采样。双卡示例默认从随机参数开始。新实验通过 `--teacher` 启用 S45 动作引导，另可用 `--residual` 将冻结的 S45 保留在策略中学习动作修正。

原包里的 S-Dog 训练入口与 78dog 资产彼此分离。本版沿用 SuperMimic 算法核心，在主线使用的 xylsdog 环境内接入 78dog。训练用简化碰撞模型，另在现行 CAD 装配上独立跑闭环。实际成绩和限制见[训练记录与验收](TRAINING_PLAN.md)。

## 先跑通一张卡

把压缩包解到新目录。以下所有代码块均从 `78dog_supermimic_rc2027/` 根目录开始，使用 Linux、Bash、uv、Python 3.12 和支持 CUDA 13 的 NVIDIA 驱动。首次安装需要访问依赖源和 GitHub。锁文件中的可选组名沿用 `cu128`，Linux 实际解析到 PyTorch 2.14.1+cu130。可用 `nvidia-smi` 确认调度器分配的卡。

```bash
sha256sum -c SHA256SUMS
cd xylsdog
uv sync --frozen --extra cu128 --python 3.12
export MUJOCO_GL=egl
.venv/bin/python -B ../78dog_assets/script/check_bundle.py
.venv/bin/python -B tools/check_78dog.py
```

第一项模型检查可在 CPU 独立运行，依赖 MuJoCo 和 NumPy。第二项在一张可见 GPU 上分别启动平地和赛道，检查传感器、延迟滤波、部分重置、梯度、三组网络参数变化和恢复训练。测试权重随临时目录清理。

## 训练和续训

随包的 [sm78_000600.pt](checkpoints/sm78_000600.pt) 来自随机初始化的 600 轮平地训练。CAD 固定起点、两拍延迟下用时 3.86 秒完成 2 米。它尚未通过赛道验收。可直接用来继续平地训练，或把策略迁移到 RC2027。下面两条命令按需要分别运行。

```bash
cd xylsdog
export MUJOCO_GL=egl
.venv/bin/python -B tools/train_78dog.py --course flat --iterations 400 \
  --resume ../checkpoints/sm78_000600.pt --output runs/flat_more
.venv/bin/python -B tools/train_78dog.py --course rc2027 --iterations 3000 \
  --init-actor ../checkpoints/sm78_000600.pt --output runs/flat_to_rc
```

以下示例启动一个 RC2027 实验。输出目录必须是新路径。所有 `--iterations` 都表示本次新增轮数。用 `--course flat` 训练平地。小规模检查可改用 `--num-envs 10 --iterations 3 --smoke`，它会缩小世界模型并跳过预热。

```bash
cd xylsdog
export MUJOCO_GL=egl
.venv/bin/python -B tools/train_78dog.py --course rc2027 --seed 42 \
  --num-envs 100 --iterations 1000 --save-interval 250 --output runs/rc01
.venv/bin/python -B tools/train_78dog.py --course rc2027 --seed 42 \
  --num-envs 100 --iterations 500 --resume runs/rc01/sm78_001000.pt --output runs/rc02
```

- 每次保存先写临时文件，完成后改名为 `sm78_轮号.pt`。查看 `settings.json`、`metrics.jsonl` 和 TensorBoard 事件文件，核对世界模型、策略、价值网络的更新次数与损失。
- `--resume` 要求同一场景和训练配方，恢复网络、优化器、学习率缩放与计数。重新采集仿真和回放数据，随机状态及地形课程重新建立，无法逐步重现中断前的轨迹。
- `--init-actor` 只迁移 78dog SuperMimic 的策略及其归一化统计，适合平地转赛道。世界模型和价值网络从头训练。两种加载方式互斥。只使用可信来源的文件。
- 正式配置先用 100 轮拟合世界模型，再用 50 轮预热价值网络，从第 151 轮开始更新策略。前 150 轮策略参数未更新属于预期行为。

## 两张 A10 联合训练 RC2027

[默认任务表](deploy/jobs_example.conf)从随机参数训练一个 RC2027 策略，共 100 个环境、3000 轮，每 250 轮保存一次。两张卡分别用种子 42、43 运行 50 个环境。第一张卡还负责统一决策、经验回放、世界模型和策略更新。第二张卡通过进程间管道同步动作和状态。两边共享一套策略和检查点。

```bash
bash deploy/deploy_a10_server.sh
bash deploy/launch_2xa10.sh deploy/jobs_example.conf --dry-run
bash deploy/launch_2xa10.sh deploy/jobs_example.conf
```

部署脚本安装依赖并逐卡短测。已安装时可加 `--check-only`。启动器按 `CUDA_VISIBLE_DEVICES` 的顺序取前两张卡，未设置时取 0 和 1。分配卡号后可先运行下方短测，确认 `settings.json` 的两个设备 UUID 不同，`metrics.jsonl` 的两组 `joint/*_draws` 都增加。小模型检查点只用于相同配方的续训。

```bash
CUDA_VISIBLE_DEVICES=0,1 bash deploy/joint_rc.sh --seed 42 --num-envs 20 --smoke --iterations 3 --output runs/rc_joint_check
```

`--num-envs` 为两卡合计环境数，须为正偶数。续训时追加 `--resume runs/<会话名>/rc2027/sm78_000250.pt` 并指定新的输出目录。相对路径从 `xylsdog/` 计算。任务表里的 `joint` 行独占两张卡。自定义单卡任务仍可使用原有的 0 或 1 槽位。

在 `run_logs/<会话名>/` 查看 `joint_rc2027.log` 和 `joint_rc2027.exit`，正常退出码为 0。检查点在 `xylsdog/runs/<会话名>/rc2027/`。有 tmux 时默认使用 tmux，亦可指定 `--mode nohup`。实测环境和限制见[训练记录](TRAINING_PLAN.md)。

### 用 RC2027Strict 仿真奖励训练世界模型

可选的 `--strict-rewards` 让 SuperMimic 学习与 StrictMoE 同一套仿真环境的每步奖励和回合结束概率。两个采样器使用相同模式。策略在想象推演时采用预测得分和结束概率，同时保留机身高度与倾斜限制。未提供该参数时沿用原奖励。两种模式均不读取 MoE 权重。

在两张已分配的卡上运行下面的任务表。环境数为两卡合计，默认 200。先用 `--dry-run` 核对设备和输出目录。

```bash
CUDA_VISIBLE_DEVICES=1,3 DOG78_ENVS=400 DOG78_ITERATIONS=3000 bash deploy/launch_2xa10.sh deploy/jobs_rc_strict.conf --dry-run
```

正式启动时去掉 `--dry-run`。续训需要相同奖励模式，跨模式仅用 `--init-actor` 迁移策略。训练从回放中均匀抽取单步样本，标签包含到达终点、失败和超时。多步动力学继续排除跨重置转移。`dog78/reward_mae` 和 `dog78/end_brier` 记录新采样上的预测误差。结束概率包含超时，模型没有显式剩余时间输入，需结合各类终止次数检查误差。两项指标均不能代替通关测试。

单 A10 验证时，200 环境跑到第 165 轮，切换为 400 环境后从同一检查点续到第 195 轮。第 171 至 195 轮采集 25,200 个仿真样本，累计迭代时间 13.22 秒。仅验证采样与更新链路，尚未验证新模式的双卡吞吐和五赛道通过率。

## CAD 闭环

使用包内训练环境或另装 MuJoCo、PyTorch、NumPy 的 CPU 环境。下例用同一套 50 Hz 控制、0.40 m/s 指令和两拍延迟测试。两次输出各用一个新目录。

```bash
PY=xylsdog/.venv/bin/python
"$PY" -B 78dog_assets/script/run_supermimic.py \
  --checkpoint checkpoints/sm78_000600.pt --station flat --output eval/sm600
"$PY" -B 78dog_assets/script/run_rc2027_moe.py \
  --checkpoint comparison/ppo/*.pt --station flat --output eval/ppo
```

输出包括 `run.json`、轨迹、16 轴力矩与功率、动作、接触 CSV。平地达到 2 米时状态为 `flat_2m`。其他可选场景为 `ramp bridge wall stones tires gantry`，各场景独立初始化历史。越过出口平面仍需检查接触、稳定和比赛判据。地形来自仿真射线，尚未验证真机传感器或实机部署。

## 代码位置

| 要核查的内容 | 入口 |
| --- | --- |
| 训练配置和权重加载 | [train_78dog.py](xylsdog/tools/train_78dog.py) |
| 实际装载的机器人 | [dog.xml](xylsdog/dog/dog.xml) · [48 V 驱动](xylsdog/src/robot/motor_limits_48v.py) |
| 传感器、动作、重置 | [env78.py](xylsdog/agents/env78.py) |
| 可微动力学与奖励 | [dog78.py](xylsdog/agents/dog78.py) · [SuperMimic](xylsdog/agents/supermimic/runner.py) |
| 独立 CAD 仿真 | [装配说明](78dog_assets/docs/MODEL.md) · [导入用 URDF](78dog_assets/model/robot_fixed.urdf) · [场地](78dog_assets/model/courses/Robocon2027.xml) |
| 主线对照背景 | [历史部署记录](78dog_assets/docs/RC2027_MOE_DEPLOY.md) |

历史文档中的外部路径、照片和旧实验文件只用于追溯。以本页为当前包运行入口。
