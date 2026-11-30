# 78dog · 四轮腿机器人

四轮以 75° 膝角贴地滚动，也能一起蹬地起跳。在 48 V 的 MuJoCo 仿真中，四轮同时腾空 **0.244 秒**，最低轮缘离地 **8.01 厘米**。

[![78dog 原地跳跃的三个瞬间：下蹲、腾空、落地](artifacts/png/原地跳跃_动作三帧_20261201_0030.png)](artifacts/mp4/原地跳跃_120fps_20261130_2353.mp4)

[跳跃视频](artifacts/mp4/原地跳跃_120fps_20261130_2353.mp4) · [滚动视频](artifacts/mp4/滚动_膝角75度平滑启停_120fps_20261130_2353.mp4) · [下载 URDF 和网格](artifacts/zip/四轮机器人_48V腿34.4Nm轮9Nm_网格修复_20261130_2345.zip?raw=1) · [功率报告](artifacts/pdf/功率报告_48V跳跃8.01cm与75度前行_含历史对照_20261201_0006.pdf)

## 跑起来

在仓库目录运行：

```bash
uv run --with-requirements requirements.txt python run_mujoco_jump.py
```

按 `R` 重播。看滚动就把脚本换成 `run_mujoco_demo.py`。

[模型参数与重建](MODEL.md) · [归档规则](AGENTS.md) · [历史版本](old/README.md)
