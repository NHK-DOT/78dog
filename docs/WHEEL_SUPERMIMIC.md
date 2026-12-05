# 78dog 的 SuperMimic 轮腿速度跟踪试验

首页动图展示 78dog 冻结策略权重后的三次 MuJoCo 闭环试跑。画面显示速度指令、机体前进速度和仿真时间，各段末尾定格一秒显示三个起点的验收结果。[78dog 实测 MP4](../artifacts/mp4/78dogSuperMimic_16轴冻结策略_平地起伏路与坡顶停车_20261205_2218.mp4?raw=1)

对照视频的前 15 秒来自 Lain-Ego0/sdog_supermimic 发布的 S-Dog V2.01 旧版盲策略动图，后半段为本次 78dog 试跑。[对照视频](../artifacts/mp4/Sdog与78dog_盲策略演示与轮腿跟速_坡顶停车对照_20261205_2207.mp4?raw=1) · [原项目及动图](https://github.com/Lain-Ego0/sdog_supermimic/blob/b06b009c264973fad992402e5631a9192a0ee53c/README_zh.md) · [原项目许可](licenses/sdog_supermimic.txt)

## 控制分层

| 层 | S-Dog | 本分支的 78dog |
|---|---|---|
| 指令 | 机身前进、侧移和偏航目标速度 | 平地测试给定前进速度及左右转向序列，坡道由航点产生指令。本次侧移指令为零。 |
| 观测与策略 | 编码最近 10 帧本体状态和当前 162 个地面高度，50 Hz 输出 12 个腿角目标 | 每帧 53 维，含四轮速度与上一轮 16 维动作。沿用上游双编码器，训练出速度指令到轮速的线性映射，再由策略网络对腿角和轮速作有界修正。 |
| 电机 | 腿部位置控制 | 12 个腿角目标经阻抗控制，4 个轮速目标经速度环，500 Hz 按项目的 48 V IM6014 和 H55 曲线限矩。 |
| 训练 | 学习动力学世界模型，在模型内推演，结合价值网络训练策略 | 使用上游的策略、世界模型、可微推演和价值网络类，按 78dog 的状态与动作训练。部署时每 20 ms 做一次策略前向。 |

本试验在平地、独立训练起伏路和赛场坡道上采集 24 段轨迹，共 7,304 个 20 ms 状态转移。动作标签来自带探索扰动的采集过程中使用的无噪声滚动参考。先拟合参考动作和一步动力学，再用 8 步（0.16 秒）推演更新策略 180 次；上游默认推演 32 步。此次仅用一个训练种子 37。高程来自静态碰撞几何，测试涵盖平地、4 至 25 mm 方块和约 20° 坡道。机头传感器闭环、横移和 Parkour 专项尚待验证。

## 48 次闭环测试

每个条件使用 3 个起点，包括名义位姿，以及横向偏移 ±4 cm、航向反向偏移 ∓0.06 rad 的两组位姿。平地前进指令 0.55 m/s，依次给出 +0.28 和 −0.28 rad/s 偏航指令，再停车。起伏路测试使用另一组独立生成的方块。通过要求四轮都触过测试方块，行驶中在道内，且最终四轮均已越过末端。坡顶停车要求到达末航点后观察至少 1 秒，末帧四轮在平台顶面承重，最后 10 个采样中至少 8 个满足四轮支撑，最终机身速率低于 0.05 m/s。

| 控制 | 平地前进 RMSE（m/s） | 平地偏航 RMSE（rad/s） | 起伏路通过 | 坡顶停稳，末航点半径 16 cm | 坡顶停稳，末航点半径 4 cm |
|---|---:|---:|---:|---:|---:|
| 项目原遥控器 | 0.1473 | 0.3350 | 3/3 | 2/3 | 0/3 |
| 训练用滚动参考 | 0.0509 | 0.1839 | 3/3 | 0/3 | 3/3 |
| 冻结后的 78dog 策略 | 0.0528 | 0.1868 | 3/3 | 0/3 | 2/3 |
| 同一策略关闭高程输入 | 0.0528 | 0.1865 | 3/3 | 0/3 | 3/3 |

视频选用名义起点和 4 cm 停车半径。策略在 4.50 s 到达坡顶末航点，5.52 s 时四轮停稳，机身速率 0.00117 m/s。正向偏移 4 cm 的一组在 13.22 s 触发倾倒阈值。滚动参考也通过了起伏路并在小半径工况三次停稳；这批数据尚未显示学习或高程输入带来额外通过率收益。第一版无界动作网络在名义平地工况只前进约 4 cm，促使本次发布使用有界修正。[48 次逐次结果](../artifacts/csv/78dog滚动策略_三起点两档停车半径_48次闭环对照_20261205_2156.csv)

## 本机运行

从本分支的工作目录运行。上游检出提交 `b06b009c264973fad992402e5631a9192a0ee53c`。本机环境为 Python 3.12.14、PyTorch 2.14.0 CPU、MuJoCo 3.11.0。策略权重已包含在本分支。交互窗口使用 Mesa 软件渲染，可把 `ramp` 换成 `flat` 或 `rough_test`。

```bash
export PYTHONPATH="$HOME/supermimic_ws/sdog_supermimic"
export OPENBLAS_NUM_THREADS=1
policy_python="$HOME/supermimic_ws/78dog-env/bin/python"
checkpoint=model/policies/78dog_rolling_supermimic.pt
__GLX_VENDOR_LIBRARY_NAME=mesa LIBGL_ALWAYS_SOFTWARE=1 "$policy_python" script/run_wheel_mimic.py view --course ramp --checkpoint "$checkpoint"
```

在其他 Linux 机器上，可用 `git clone` 获取上述 S-Dog 提交并将检出目录设为 `PYTHONPATH`，使用独立 Python 环境安装 `torch==2.14.0+cpu`、`mujoco==3.11.0` 和 NumPy 2.x。重新训练与逐次测试用以下命令：

```bash
"$policy_python" script/run_wheel_mimic.py train --checkpoint /tmp/78dog-retrained.pt
"$policy_python" script/run_wheel_mimic.py evaluate --checkpoint "$checkpoint" --csv /tmp/78dog-evaluation.csv
```

录像使用 Pillow、imageio-ffmpeg 和 Noto Sans CJK 字体。默认录制 78dog 三项试跑，编码为 H.264，每秒 25 帧。添加 `--upstream "$PYTHONPATH"` 会在片头加入署名的 S-Dog 对照片段。

```bash
MUJOCO_GL=egl PYOPENGL_PLATFORM=egl EGL_PLATFORM=surfaceless "$policy_python" script/record_wheel_mimic.py \
  --checkpoint "$checkpoint" --output /tmp/78dog-demo.mp4
```
