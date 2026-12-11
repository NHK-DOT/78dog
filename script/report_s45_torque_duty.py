"""Plot the S45 Level 5 motor traces and time above 22 N·m."""

import argparse
import csv
from dataclasses import dataclass
from io import TextIOWrapper
import json
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.font_manager import fontManager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator, PercentFormatter
import numpy as np


THRESHOLD = 22.0
BAND_BOUNDARIES = (THRESHOLD, 25.0, 30.0, np.inf)
BAND_LABELS = ("22 < |τ| ≤ 25", "25 < |τ| ≤ 30", "|τ| > 30")
BAND_COLORS = ("#3b819a", "#d29a36", "#ae4058")
DATASET = "S45_MjLab_Level5_200Hz"
CASES = {
    "0_bridge_200_pass": ("单木桥", "通过"),
    "1_stepstones_241_fail": ("梅花桩", "失去支撑"),
    "2_tires_283_pass": ("轮胎阵＋砖木坑", "通过"),
    "3_gantry_323_pass": ("限高架", "通过"),
    "4_high_wall_364_pass": ("高墙＋沟壑", "通过"),
    "2_tires_282_fail": ("轮胎阵＋砖木坑", "超时"),
}
LEGS = dict(FL="左前", FR="右前", RL="左后", RR="右后")
MOTORS = dict(hip="髋", thigh="大腿", calf="小腿", wheel="轮")
JOINTS = tuple(f"{leg}_{part}_joint" for leg in LEGS for part in MOTORS)
SIGNALS = (("torque_Nm", "力矩", "N·m"), ("speed_rpm", "转速", "rpm"), ("power_W", "机械功率", "W"))
REFERENCE = (("最高", "#a63c4f", "-."), ("平均", "#62528c", "--"), ("最低", "#3d6a98", ":"))
REFERENCE_SHORT = ("高", "均", "低")
PAGE_SIZE = (16.54, 11.69)  # A3 landscape
PAGE_COUNT = 1 + 3 * len(CASES)
INK = "#193342"
MUTED = "#516673"
GRID = "#dce5e9"
TRACE = "#197068"


@dataclass
class Trial:
    track: str
    seed: int
    status: str
    dt: float
    time: np.ndarray
    signals: np.ndarray
    joints: dict
    combined: dict
    leg_pct: np.ndarray

    @property
    def duration(self):
        return len(self.time) * self.dt

    @property
    def most_loaded(self):
        return max(self.joints, key=lambda name: self.joints[name]["over_samples"])


def longest_streak(active):
    edges = np.diff(np.r_[False, active, False].astype(np.int8))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    return (ends - starts).max(initial=0)


def summarize(magnitude, dt):
    active = magnitude > THRESHOLD
    count = int(active.sum())
    bands = tuple(
        int(np.count_nonzero((magnitude > lo) & (magnitude <= hi)))
        for lo, hi in zip(BAND_BOUNDARIES, BAND_BOUNDARIES[1:])
    )
    excess = magnitude[active] - THRESHOLD
    return {
        "samples": len(magnitude),
        "total_s": len(magnitude) * dt,
        "over_samples": count,
        "over_s": count * dt,
        "over_pct": 100 * count / len(magnitude),
        "band_samples": bands,
        "band_pct": tuple(100 * n / len(magnitude) for n in bands),
        "mean_excess_Nm": float(excess.mean()) if count else None,
        "max_excess_Nm": float(excess.max(initial=0.0)),
        "longest_s": longest_streak(active) * dt,
        "peak_abs_torque_Nm": float(magnitude.max()),
    }


def load_runs(archive):
    results = {}
    with ZipFile(archive) as source:
        meta = json.loads(source.read(f"{DATASET}/runs.json"))
        names = meta["joint_names"]
        if len(names) != len(JOINTS) or set(names) != set(JOINTS):
            raise ValueError("Expected the 16 named 78dog joints")
        dt = float(meta["physics_step_s"])
        if not np.isfinite(dt) or dt <= 0:
            raise ValueError("Invalid sampling period")
        for record in meta["attempts"]:
            trial = record["trial"]
            with source.open(f"{DATASET}/{trial}/shafts.csv") as raw, TextIOWrapper(raw, encoding="utf-8-sig") as stream:
                header = next(csv.reader(stream))
                columns = [header.index("time_s")]
                columns.extend(header.index(f"{name}.{signal}") for name in JOINTS for signal, _, _ in SIGNALS)
                values = np.loadtxt(stream, delimiter=",", usecols=columns, ndmin=2)
            if len(values) != record["samples"] or not len(values) or not np.isfinite(values).all():
                raise ValueError(f"Invalid samples in {trial}")
            time = values[:, 0]
            if not np.allclose(time, np.arange(len(time)) * dt, rtol=0, atol=1e-7):
                raise ValueError(f"Nonuniform sampling in {trial}")
            signals = values[:, 1:].reshape(len(time), len(JOINTS), len(SIGNALS))
            torque, rpm, power = np.moveaxis(signals, -1, 0)
            if not np.allclose(power, torque * rpm * (np.pi / 30), rtol=0, atol=1e-6):
                raise ValueError(f"Mechanical power disagrees with torque and speed in {trial}")
            magnitude = np.abs(torque)
            joints = {name: summarize(values, dt) for name, values in zip(JOINTS, magnitude.T)}
            leg_active = (magnitude > THRESHOLD).reshape(len(time), len(LEGS), len(MOTORS)).any(axis=2)
            results[trial] = Trial(
                record["track"], record["seed"], record["status"], dt, time, signals, joints,
                summarize(magnitude.max(axis=1), dt), 100 * leg_active.mean(axis=0),
            )
    return results, dt


def export_csv(path, results, dt):
    with path.open("x", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow((
            "trial", "track", "seed", "outcome", "axis", "threshold_Nm", "dt_s",
            "total_samples", "total_s", "over_samples", "over_s", "over_pct",
            "22_to_25_pct", "25_to_30_pct", "over_30_pct",
            "mean_excess_Nm", "max_excess_Nm", "longest_over_s", "peak_abs_torque_Nm",
        ))
        for trial, data in results.items():
            for name, stats in (*data.joints.items(), ("any_axis_max", data.combined)):
                writer.writerow((
                    trial, data.track, data.seed, data.status, name, THRESHOLD, dt,
                    stats["samples"], stats["total_s"], stats["over_samples"], stats["over_s"], stats["over_pct"],
                    *stats["band_pct"], stats["mean_excess_Nm"], stats["max_excess_Nm"],
                    stats["longest_s"], stats["peak_abs_torque_Nm"],
                ))


def joint_label(name):
    leg, motor, _ = name.split("_")
    return LEGS[leg] + MOTORS[motor]


def case_caption(data, outcome):
    return f"{outcome} · 种子 {data.seed} · {data.duration:.3f} s · {len(data.time):,} 个物理采样"


def header(title, subtitle, page):
    fig = plt.figure(figsize=PAGE_SIZE)
    fig.text(.055, .946, title, fontsize=23, weight="bold")
    fig.text(.055, .910, subtitle, fontsize=11, color=MUTED)
    fig.add_artist(Line2D((.055, .945), (.888, .888), transform=fig.transFigure, color=GRID, lw=.75))
    fig.add_artist(Line2D((.055, .945), (.055, .055), transform=fig.transFigure, color=GRID, lw=.75))
    fig.text(.055, .029, "78dog  ·  S45 Level 5  ·  MuJoCo 复跑", fontsize=9, color=MUTED)
    fig.text(.945, .029, f"{page} / {PAGE_COUNT}", fontsize=9, color=MUTED, ha="right")
    return fig


def heatmap(ax, matrix, labels, *, show_trials=False):
    cmap = LinearSegmentedColormap.from_list(
        "duty", ("#f4f7f8", "#c8e0e4", "#82b7bf", "#397c92", "#184453")
    )
    image = ax.imshow(matrix, cmap=cmap, vmin=0, vmax=100, aspect="auto", interpolation="nearest")
    ax.set_xticks(np.arange(len(labels)), labels)
    ax.set_xticks(np.arange(-.5, len(labels), 1), minor=True)
    ax.set_yticks(np.arange(len(CASES)), [f"{place} · {state}" for place, state in CASES.values()] if show_trials else [])
    ax.set_yticks(np.arange(-.5, len(CASES), 1), minor=True)
    ax.tick_params(axis="both", which="both", length=0, labelsize=10, pad=8)
    ax.grid(visible=True, which="minor", color="white", lw=1.2)
    ax.spines[["bottom", "left"]].set_visible(False)
    for row, values in enumerate(matrix):
        for col, value in enumerate(values):
            shade = "white" if value >= 68 else MUTED if value == 0 else INK
            ax.text(col, row, f"{value:.1f}", va="center", ha="center", fontsize=9.3, color=shade)
    return image


def plot_overview(results, dt):
    fig = header(
        "16 轴电机负载｜五条赛道",
        f"S45 Level 5 · 六个代表试次 · {1 / dt:g} Hz 原始仿真采样 · 力矩参考值 22 N·m",
        1,
    )
    axis_rates = np.array([[data.joints[name]["over_pct"] for name in JOINTS] for data in results.values()])
    leg_rates = np.array([data.leg_pct for data in results.values()])
    ax = fig.add_axes([.192, .538, .544, .244])
    image = heatmap(ax, axis_rates, tuple(MOTORS.values()) * len(LEGS), show_trials=True)
    for leg, label in enumerate(LEGS.values()):
        ax.text((leg + .5) / len(LEGS), 1.05, label, transform=ax.transAxes,
                ha="center", fontsize=11, weight="bold")
    for column in (3.5, 7.5, 11.5):
        ax.axvline(column, color="white", lw=3)
    ax_leg = fig.add_axes([.770, .538, .175, .244])
    heatmap(ax_leg, leg_rates, tuple(LEGS.values()))
    fig.text(.192, .838, "各电机超阈值时间占比 (%)", fontsize=14, weight="bold")
    fig.text(.770, .838, "各腿任一轴超阈值 (%)", fontsize=13, weight="bold")
    fig.text(.192, .461, "力矩绝对值严格超过 22 N·m。每格分母为该试次全程时长。", fontsize=9.6, color=MUTED)
    fig.text(.770, .461, "同腿多轴同时超阈，按一个时刻计。", fontsize=9.2, color=MUTED)
    cbar = fig.colorbar(image, cax=fig.add_axes([.570, .459, .153, .012]), orientation="horizontal",
                        ticks=[0, 25, 50, 75, 100], format=PercentFormatter(100, decimals=0))
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(labelsize=8, length=0, pad=4)

    fig.text(.055, .395, "各试次负载摘要", fontsize=14, weight="bold")
    ax = fig.add_axes([.055, .130, .890, .232])
    ax.axis("off")
    rows = []
    for index, (trial, (place, state)) in enumerate(CASES.items()):
        data = results[trial]
        name = data.most_loaded
        duty = data.joints[name]
        mean = duty["mean_excess_Nm"]
        rows.append([
            f"{place} · {state}", joint_label(name), f"{duty['over_s']:.3f} / {duty['over_pct']:.2f}%",
            f"{mean:.2f}" if mean is not None else "-",
            f"{duty['max_excess_Nm']:.2f}", f"{duty['longest_s']:.3f}",
            f"{index + 2} / {8 + index * 2}–{9 + index * 2}",
        ])
    table = ax.table(
        cellText=rows,
        colLabels=("试次", "占比最高的轴", "超阈时长 (s) / 占比", "超阈时平均超出 (N·m)",
                   "最大超出 (N·m)", "最长连续 (s)", "主图 / 全轴页"),
        colWidths=(.193, .121, .158, .164, .119, .108, .137),
        cellLoc="center", bbox=[0, 0, 1, 1],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    for (row, col), cell in table.get_celld().items():
        cell.set_facecolor("#e7eff1" if row == 0 else "#f6f8f9" if row % 2 == 0 else "white")
        cell.set_edgecolor("white")
        if col == 0:
            cell.get_text().set_ha("left")
    fig.text(.055, .081, "轴端机械功率按同一物理步的力矩 × 角速度计算。逐轴均值、中位数、方差及 24 次超阈统计见配套 CSV。",
             fontsize=10, color=MUTED)
    return fig


def plot_duty(fig, data):
    groups = np.arange(len(JOINTS)).reshape(4, 4) + np.arange(4)[:, None] * .85
    positions = groups.ravel()
    ax = fig.add_axes([.115, .181, .286, .605])
    ax.set_xlim(0, 100)
    ax.set_ylim(positions[-1] + .62, -.62)
    ax.set_yticks(positions, tuple(MOTORS.values()) * len(LEGS))
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.tick_params(axis="y", length=0, pad=8)
    ax.tick_params(axis="x", length=0, pad=7)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=.65)
    ax.set_xlabel("超过 22 N·m 的时间 / 全程", labelpad=8)

    bands = np.array([data.joints[name]["band_pct"] for name in JOINTS])
    left = np.c_[np.zeros(len(bands)), bands.cumsum(axis=1)[:, :-1]]
    for band, color in enumerate(BAND_COLORS):
        ax.barh(positions, bands[:, band], left=left[:, band], color=color, height=.63)
    for position, leg, rate in zip(groups.mean(axis=1), LEGS.values(), data.leg_pct):
        ax.text(-.204, position, f"{leg}\n{rate:.1f}%", transform=ax.get_yaxis_transform(),
                ha="left", va="center", fontsize=10, weight="bold", linespacing=1.35, clip_on=False)
    for boundary in (groups[:-1, -1] + groups[1:, 0]) / 2:
        ax.axhline(boundary, color=GRID, lw=.65)

    values = fig.add_axes([.416, .181, .074, .605], sharey=ax)
    values.axis("off")
    values.set_xlim(0, 1)
    values.text(.92, 1.016, "占比 / 秒", transform=values.transAxes, ha="right", fontsize=9, color=MUTED)
    for position, (name, stats) in zip(positions, data.joints.items()):
        weight = "bold" if name == data.most_loaded else "normal"
        values.text(.92, position, f"{stats['over_pct']:.1f}% / {stats['over_s']:.2f}",
                    ha="right", va="center", fontsize=9, weight=weight)
    handles = [Patch(facecolor=color, label=label) for color, label in zip(BAND_COLORS, BAND_LABELS)]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.109, .118), frameon=False,
               ncols=3, fontsize=9, handlelength=1.4, columnspacing=1.55)


def number(value):
    precision = 3 if 0 < abs(value) < .05 else 1
    return f"{value:+,.{precision}f}" if value else "0.0"


def trace(ax, data, values, *, axis_kind=None, detailed=False, show_time=False):
    hi = int(np.argmax(values))
    lo = int(np.argmin(values))
    avg = float(np.mean(values))
    ax.set_xlim(0, data.duration)
    if detailed:
        ax.set_yticks([])
    else:
        ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.grid(axis="y", color=GRID, linewidth=.6)
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.grid(axis="x", color=GRID, linewidth=.55)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=4, labelsize=8, labelbottom=show_time)
    if show_time and not detailed:
        ax.set_xlabel("仿真时间 (s)", fontsize=9, labelpad=4)
    if axis_kind == "torque_Nm":
        for threshold in (-THRESHOLD, THRESHOLD):
            ax.axhline(threshold, color="#90754c", linestyle=(0, (2, 3)), linewidth=.65, zorder=1)
        ax.fill_between(data.time, THRESHOLD, values, where=values > THRESHOLD, color="#e6b344",
                        alpha=.21, interpolate=True, zorder=1)
        ax.fill_between(data.time, -THRESHOLD, values, where=values < -THRESHOLD, color="#e6b344",
                        alpha=.21, interpolate=True, zorder=1)

    for index, ((label, color, style), value) in enumerate(zip(REFERENCE, (values[hi], avg, values[lo]))):
        ax.axhline(value, color=color, linestyle=style, lw=.75, alpha=.81, zorder=2)
        # Fixed label rows keep close extrema and averages from overlapping.
        label_y = .82 - .32 * index
        ax.plot([1.024, 1.073], [label_y, label_y], transform=ax.transAxes, clip_on=False,
                color=color, linestyle=style, lw=1.1)
        ax.text(1.087, label_y, f"{REFERENCE_SHORT[index] if detailed else label} {number(value)}",
                transform=ax.transAxes, va="center", fontsize=8.2 if detailed else 10, color=color)
    ax.plot(data.time, values, color=TRACE, lw=.66 if detailed else .91, zorder=3)
    ax.scatter(data.time[[hi, lo]], values[[hi, lo]], color=[REFERENCE[i][1] for i in (0, 2)],
               s=13 if detailed else 26, edgecolors="white", linewidth=.4, zorder=4)
    low, high = float(values[lo]), float(values[hi])
    if axis_kind == "torque_Nm":
        low, high = min(low, -THRESHOLD), max(high, THRESHOLD)
    margin = max((high - low) * .09, 0.05)
    ax.set_ylim(low - margin, high + margin)


def plot_case(place, outcome, data, index):
    page = index + 2
    detail_page = 8 + index * 2
    fig = header(place, case_caption(data, outcome) + f" · 全轴曲线见第 {detail_page}–{detail_page + 1} 页", page)
    name = data.most_loaded
    shaft = JOINTS.index(name)
    duty = data.joints[name]
    fig.text(.055, .841, "各腿及 16 个电机的高力矩占比", fontsize=15, weight="bold")
    fig.text(.055, .813, f"整机任一轴超阈值   {data.combined['over_pct']:.2f}%  ·  {data.combined['over_s']:.3f} s",
             fontsize=10.5, color=MUTED)
    fig.text(.525, .841, joint_label(name) + "｜占比最高的轴", fontsize=15, weight="bold")
    mean = duty["mean_excess_Nm"]
    if mean is not None:
        fig.text(.525, .813,
                 f"平均超出 {mean:.2f} N·m  ·  最大超出 {duty['max_excess_Nm']:.2f} N·m  ·  "
                 f"最长连续 {duty['longest_s']:.3f} s", fontsize=10.5, color=MUTED)
    plot_duty(fig, data)

    net_power = data.signals[:, :, 2].sum(axis=1)
    values = (*data.signals[:, shaft, :].T, net_power)
    labels = (*(f"{label} ({unit})" for _, label, unit in SIGNALS), "整机净机械功率 (W)")
    for metric, (sequence, label, bottom) in enumerate(zip(values, labels, (.658, .484, .310, .136))):
        ax = fig.add_axes([.549, bottom, .319, .126])
        kind = SIGNALS[metric][0] if metric < len(SIGNALS) else None
        trace(ax, data, sequence, axis_kind=kind, show_time=metric == 3)
        ax.set_title(label, fontsize=11, loc="left", pad=5, weight="bold")
        ax.set_title(f"中位数 {number(float(np.median(sequence)))}  ·  总体方差 {np.var(sequence):.3g}",
                     fontsize=8.6, loc="right", pad=5, color=MUTED)

    total_p = data.signals[:, :, 2]
    peak_drive = np.maximum(total_p, 0).sum(axis=1).max()
    peak_brake = np.minimum(total_p, 0).sum(axis=1).min()
    fig.text(.055, .080, "柱段按力矩绝对值分档。同腿任一轴超阈，计入该腿的超阈时间。", fontsize=9, color=MUTED)
    fig.text(.525, .080, f"整机正、负功率峰值分别为 {peak_drive:,.0f} W、{peak_brake:,.0f} W。"
             "力矩图浅色区域为 |τ| > 22 N·m 的采样段。", fontsize=9, color=MUTED)
    return fig


def plot_joint_curves(place, outcome, data, page, front):
    side = "前腿" if front else "后腿"
    fig = header(f"{place}｜{side} 8 轴时序", case_caption(data, outcome), page)
    start = 0 if front else 8
    column_centres = (.110, .396, .682)
    for x, (_, label, unit) in zip(column_centres, SIGNALS):
        fig.text(x, .853, f"{label} ({unit})", fontsize=13, weight="bold")

    bottoms = (.747, .657, .567, .477, .364, .274, .184, .094)
    for row, (name, bottom) in enumerate(zip(JOINTS[start:start + 8], bottoms)):
        fig.text(.055, bottom + .035, joint_label(name), va="center", fontsize=10, weight="bold")
        for metric, (left, (signal, _, _)) in enumerate(zip(column_centres, SIGNALS)):
            ax = fig.add_axes([left, bottom, .222, .069])
            trace(ax, data, data.signals[:, start + row, metric], detailed=True, show_time=row == 7)
    fig.add_artist(Line2D((.055, .945), (.450, .450), transform=fig.transFigure, color=GRID, lw=.85))
    fig.text(.055, .066, "高、均、低为该轴该物理量的最高值、时间均值、最低值。圆点标出极值第一次出现的位置。",
             fontsize=8.8, color=MUTED)
    fig.text(.945, .066, "横轴为仿真时间 (s)", fontsize=8.8, color=MUTED, ha="right")
    return fig


def write_report(path, results, dt):
    cases = {trial: results[trial] for trial in CASES}
    with PdfPages(path, metadata={"Title": "78dog S45 Level 5 | 16 轴负载与 22 N·m 占比"}) as report:
        fig = plot_overview(cases, dt)
        report.savefig(fig)
        plt.close(fig)
        for index, (trial, (place, outcome)) in enumerate(CASES.items()):
            fig = plot_case(place, outcome, cases[trial], index)
            report.savefig(fig)
            plt.close(fig)
        for index, (trial, (place, outcome)) in enumerate(CASES.items()):
            for offset, front in enumerate((True, False)):
                fig = plot_joint_curves(place, outcome, cases[trial], 8 + index * 2 + offset, front)
                report.savefig(fig)
                plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="Archive containing the S45 shaft CSVs")
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--csv", type=Path, help="Optional export for all S45 trials")
    args = parser.parse_args()
    if args.pdf.exists() or (args.csv and args.csv.exists()):
        parser.error("Use new output paths")

    fontManager.addfont("/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf")
    plt.rcParams.update({
        "font.family": ["DejaVu Sans", "Droid Sans Fallback"],
        "font.size": 9.5, "axes.unicode_minus": False, "pdf.fonttype": 42,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#9dafb8", "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    })
    results, dt = load_runs(args.archive)
    write_report(args.pdf, results, dt)
    if args.csv:
        export_csv(args.csv, results, dt)
    print(f"{PAGE_COUNT} pages from {len(CASES)} representative trials; {len(results)} trials loaded")


if __name__ == "__main__":
    main()
