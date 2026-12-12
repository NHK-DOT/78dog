# 78dog 的 SuperMimic 训练与 CAD 验收

这个包用 **SuperMimic 训练 32.760 kg、48 V 的 78dog**。平地和 RC2027 都从 MuJoCo 在线采样。双卡示例默认从随机参数开始。主线 S45、S47、S48 只供 CAD 对照，不参与初始化、采集、动作接管或模仿学习。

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

## 两张 A10

```bash
bash deploy/deploy_a10_server.sh
bash deploy/launch_2xa10.sh deploy/jobs_example.conf --dry-run
bash deploy/launch_2xa10.sh deploy/jobs_example.conf
```

部署脚本安装依赖并逐卡短测。已安装时可加 `--check-only`。启动器按已有 `CUDA_VISIBLE_DEVICES` 顺序分配两张卡，进程各自使用逻辑 `cuda:0`。[任务表](deploy/jobs_example.conf)默认一张跑平地、另一张跑 RC2027，各 100 个环境、3000 轮，分别保存参数，两路不交换梯度。

在 `run_logs/<会话名>/` 查看每路的 `.log` 和 `.exit`，正常退出码为 0。检查点在 `xylsdog/runs/<会话名>/`。环境有 tmux 时默认使用 tmux，亦可指定 `--mode nohup`。显存不足可先降低环境数。双 A10 的实际显存与速度需在目标机测定。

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
