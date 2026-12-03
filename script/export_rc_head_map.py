"""Save the observed heights, sensor-specific hit counts and path from a live ROS map."""

from datetime import datetime
from pathlib import Path
import time
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib import font_manager
import numpy as np
import rclpy
from nav_msgs.msg import Path as RobotPath
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py.point_cloud2 import read_points

ROOT = Path(__file__).resolve().parents[1]


def main():
    rclpy.init()
    node = rclpy.create_node("export_head_map")
    messages = {}
    qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    for name, kind in (("elevation", PointCloud2), ("path", RobotPath)):
        node.create_subscription(kind, "/rc/" + name, lambda msg, n=name: messages.update({n: msg}), qos)
    deadline = time.monotonic() + 10
    while len(messages) < 2 and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.2)
    if len(messages) != 2:
        raise RuntimeError("Live elevation and robot path are both required")
    points = read_points(messages["elevation"])
    hits = points["lidar_hits"].astype(float) + points["camera_hits"]
    if hits.min() < 1 or not points["lidar_hits"].any() or not points["camera_hits"].any():
        raise ValueError("The snapshot must contain returns from both sensors")
    iy = np.floor((points["y"] + 3) / 0.05).astype(int)
    ix = np.floor((points["x"] + 7) / 0.05).astype(int)
    height = np.full((120, 280), np.nan)
    density = height.copy()
    height[iy, ix], density[iy, ix] = points["z"], hits
    positions = [p.pose.position for p in messages["path"].poses]
    xy = np.array([(p.x, p.y) for p in positions])
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d_%H%M")
    stem = "78dog坡道_MID360L前倾30度D435i_机载高程与回波"
    for rev in range(1, 100):
        suffix = "" if rev == 1 else f"_r{rev:02}"
        name = f"{stem}{suffix}_{stamp}"
        csv = ROOT / "artifacts/csv" / (name + ".csv")
        png = ROOT / "artifacts/png" / (name + ".png")
        if not csv.exists() and not png.exists():
            break
    with csv.open("x", encoding="utf-8") as file:
        np.savetxt(file, np.column_stack([points[n] for n in points.dtype.names]),
                   header="x_m,y_m,observed_top_z_m,lidar_hits,camera_hits", comments="",
                   delimiter=",", fmt=["%.3f", "%.3f", "%.5f", "%d", "%d"])
    font = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    font_manager.fontManager.addfont(font)
    plt.rcParams.update({"font.family": font_manager.FontProperties(fname=font).get_name(),
                         "axes.unicode_minus": False})
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 8.7), layout="constrained")
    for ax, grid, title, cmap, norm in zip(axes, (height, density),
            ("最高可见表面", "累计回波密度"), ("viridis", "inferno"),
            (plt.Normalize(0, 0.36), LogNorm(1, hits.max()))):
        ax.set_facecolor("#d1d5d9")
        img = ax.imshow(grid, origin="lower", extent=(-7, 7, -3, 3), interpolation="nearest", cmap=cmap, norm=norm)
        ax.plot(*xy.T, color="#ffffff", linewidth=1.6)
        ax.plot(*xy[0], "o", ms=4, color="white", markeredgecolor="#20252a")
        ax.set(title=title, xlabel="场地 x (m)", ylabel="场地 y (m)")
        fig.colorbar(img, ax=ax, shrink=0.8, label="高程 (m)" if grid is height else "回波数 / 格（对数）")
    fig.suptitle(f"78dog 坡道往返  ·  机载 MID-360L 前倾 30° + D435i\n"
                 f"白线为机器人轨迹  |  灰色未观测  |  5 cm 网格覆盖 {len(points)/33600:.1%}", fontsize=14)
    fig.savefig(png, dpi=125)
    print(png, csv, len(points), points["lidar_hits"].sum(), points["camera_hits"].sum(), flush=True)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
