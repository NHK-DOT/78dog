"""Record one MuJoCo jump, or plot a previously recorded CSV.

    .venv/bin/python script/plot_jump_trace.py record
    /usr/bin/python3 script/plot_jump_trace.py plot <recorded.csv> --title "IM6014"
"""

import argparse
import csv
from datetime import datetime
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo


LEGS = ("左前", "右前", "左后", "右后")
JOINTS = ("髋", "大腿", "小腿", "轮")
SIGNALS = ("torque_Nm", "speed_rad_s", "speed_rpm")
ROOT = Path(__file__).resolve().parents[1]


def publish(source, base, label, timestamp):
    directory = base / source.suffix[1:]
    directory.mkdir(parents=True, exist_ok=True)
    revision = 1
    while True:
        suffix = "" if revision == 1 else f"_r{revision:02d}"
        target = directory / f"{label}{suffix}_{timestamp}{source.suffix}"
        try:
            os.link(source, target)
            return target
        except FileExistsError:
            revision += 1


def record(path):
    import numpy as np
    from run_mujoco_jump import JUMP_SECONDS, JumpDemo

    demo = JumpDemo()
    model, data = demo.model, demo.data
    names = [leg + joint + "_joint" for leg in LEGS for joint in JOINTS]
    dofs = [model.joint(name).dofadr[0] for name in names]
    fields = ["time_s", "phase", "support_wheels", "tread_clearance_m", "chassis_z_m"]
    fields += [f"{name}.{unit}" for name in names for unit in SIGNALS]
    path.parent.mkdir(parents=True, exist_ok=True)
    count = round(JUMP_SECONDS / model.opt.timestep)
    peak_clearance = 0.0
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(fields)
        for _ in range(count):
            t = data.time
            # mj_step2 integrates qvel. The new torque acted on the pre-step velocity.
            speed = data.qvel[dofs].copy()
            demo.step()
            if demo.phase == "Airborne":
                peak_clearance = max(peak_clearance, demo.wheel_clearance())
            torque = data.qfrc_applied[dofs] + data.qfrc_actuator[dofs]
            values = np.column_stack((torque, speed, speed * (30 / math.pi)))
            if not np.isfinite(values).all() or np.any(data.warning.number):
                raise RuntimeError(f"Invalid simulation state at {t:.3f} s")
            # The derived contact and geometry state still belongs to mj_step1 at time t.
            writer.writerow([f"{t:.6f}", demo.phase, len(demo.support), demo.wheel_clearance(),
                             data.xpos[demo.chassis, 2], *values.flat])
    return 100 * peak_clearance


def plot(path, title, output=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.ticker import MaxNLocator

    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    def column(name):
        return np.array([float(row[name]) for row in rows])

    t = column("time_s")
    phase = np.array([row["phase"] for row in rows])
    flight = np.flatnonzero(phase == "Airborne")
    if not len(flight):
        raise ValueError("The CSV contains no airborne phase")
    lift = t[flight[0]]
    land = t[np.flatnonzero((phase == "Landing") & (t > lift))[0]]
    dt_ms = np.median(np.diff(t)) * 1000
    clearance = column("tread_clearance_m") * 100
    apex = flight[np.argmax(clearance[flight])]
    signals = {}
    for leg in LEGS:
        for joint in JOINTS:
            prefix = leg + joint + "_joint."
            torque = column(prefix + "torque_Nm")
            signals[leg, joint] = (torque, column(prefix + "speed_rpm"), torque * column(prefix + "speed_rad_s"))

    labels = ("力矩 (N·m)", "转速 (rpm)", "机械功率 (W)")
    units = ("N·m", "rpm", "W")
    teal, red, grey, band = "#175e71", "#aa402b", "#63727a", "#eaf0f3"
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"],
        "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "axes.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#424a4e",
        "axes.unicode_minus": False, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.width": .55, "ytick.major.width": .55,
        "pdf.fonttype": 3, "path.simplify": False, "savefig.facecolor": "white",
    })

    def panel_label(ax, letter, heading):
        ax.text(0, 1.12, letter, transform=ax.transAxes, weight="bold", fontsize=11, va="bottom")
        ax.text(.075, 1.12, heading, transform=ax.transAxes, fontsize=8, va="bottom")

    def phase_background(ax, left, right):
        ax.axvspan(left, right, color=band, lw=0, zorder=0)
        ax.axhline(0, color="#bcc5c8", lw=.55, zorder=.5)

    knee = signals["左前", "小腿"]
    push = np.flatnonzero(phase == "Push-off")
    landing = np.flatnonzero(phase == "Landing")
    peaks = (push[np.argmax(knee[2][push])], landing[np.argmin(knee[2][landing])])
    output = output or path
    with PdfPages(output.with_suffix(".pdf"), metadata={"Title": title + " | 关节时间曲线"}) as pdf:
        fig = plt.figure(figsize=(7.8, 8.8))
        fig.subplots_adjust(left=.104, right=.974, bottom=.035, top=.907)
        fig.text(.043, .965, f"{title}   |   单次跳跃", fontsize=12, weight="bold")
        fig.text(.974, .968, f"MuJoCo   /   Δt = {dt_ms:g} ms", ha="right", color=grey)
        grid = fig.add_gridspec(3, 1, height_ratios=[1.0, 2.95, 1.62], hspace=.56)
        overview = fig.add_subplot(grid[0])
        phase_background(overview, lift, land)
        overview.plot(t, clearance, color=teal, lw=1.15)
        overview.set(xlim=(lift-.18, land+.18), ylabel="最低轮缘净空 (cm)", xlabel="仿真时间 (s)")
        overview.set_ylim(min(-1.1, clearance.min()*1.1), clearance[apex]*1.30)
        panel_label(overview, "a", "轮缘离地高度")
        overview.text((lift+land)/2, .94, f"腾空 {(land-lift)*1000:.0f} ms",
                      transform=overview.get_xaxis_transform(), ha="center", va="top", fontsize=7.4)
        for event, name, align in ((lift, "离地", "right"), (land, "触地", "left")):
            overview.axvline(event, color=grey, ls=":", lw=.65)
            offset = -3 if align == "right" else 3
            overview.annotate(f"{name} {event:.3f} s", (event, .91), xycoords=overview.get_xaxis_transform(),
                              xytext=(offset, 0), textcoords="offset points", ha=align, va="top", fontsize=7.2)
        overview.plot(t[apex], clearance[apex], "o", ms=3.6, color=red)
        overview.annotate(f"{clearance[apex]:.2f} cm", (t[apex], clearance[apex]),
                          xytext=(0, -14), textcoords="offset points", ha="center", color=red, fontsize=8)
        detail = grid[1].subgridspec(3, 2, wspace=.19, hspace=.45)
        for col, (anchor, peak, span, letter, heading, xlabel) in enumerate(zip(
                (lift, land), peaks, ((-120, 40), (-40, 120)), ("b", "c"),
                ("左前膝 · 蹬地功率峰值", "左前膝 · 落地制动功率峰值"), ("相对离地时间 (ms)", "相对触地时间 (ms)"))):
            relative = (t - anchor) * 1000
            for row, (series, label, unit) in enumerate(zip(knee, labels, units)):
                ax = fig.add_subplot(detail[row, col])
                phase_background(ax, 0 if not col else span[0], span[1] if not col else 0)
                ax.plot(relative, series, color=teal, lw=1.05)
                ax.axvline(relative[peak], color=red, lw=.65, ls=":")
                ax.plot(relative[peak], series[peak], "o", ms=3.6, color=red, zorder=4)
                ax.set_xlim(span)
                # Identical ordinate scales across push-off and landing.
                both = ((t >= lift-.121) & (t <= lift+.041)) | ((t >= land-.041) & (t <= land+.121))
                low, high = min(0, series[both].min()), max(0, series[both].max())
                margin = max((high-low)*.10, .01)
                ax.set_ylim(low-margin, high+margin)
                ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
                ax.set_xticks(np.arange(span[0], span[1]+1, 40))
                if row == 0:
                    panel_label(ax, letter, heading)
                if col == 0:
                    ax.set_ylabel(label)
                else:
                    ax.tick_params(labelleft=False)
                if row == 2:
                    ax.set_xlabel(xlabel)
                else:
                    ax.tick_params(labelbottom=False)
                ax.text(.985, 1.02, f"{series[peak]:+.1f} {unit}", transform=ax.transAxes,
                        ha="right", va="bottom", color=red, fontsize=8)
                if row == 2:
                    ax.annotate(f"{relative[peak]:+.0f} ms", (relative[peak], series[peak]),
                                xytext=(-6, -11) if col == 0 else (5, 7), textcoords="offset points",
                                ha="right" if col == 0 else "left", color=red, fontsize=7)
        events = [
            ("蹬地开始", push[0]), ("蹬地功率峰值", peaks[0]), ("四轮离地", flight[0]),
            ("轮缘最高点", apex), ("首次触地", landing[0]), ("落地制动功率峰值", peaks[1]),
        ]
        table_ax = fig.add_subplot(grid[2])
        table_ax.axis("off")
        table_ax.set_title("d    左前膝同步采样", loc="left", weight="bold", pad=3)
        event_rows = [[name, f"{t[i]:.3f}", f"{clearance[i]:.2f}", f"{knee[0][i]:+.2f}",
                       f"{knee[1][i]:+.2f}", f"{knee[2][i]:+.2f}"] for name, i in events]
        table = table_ax.table(
            cellText=event_rows, colLabels=["采样点", "时间 (s)", "轮缘高度 (cm)", *labels],
            bbox=(0, .005, 1, .945), colWidths=[.225, .135, .16, .16, .16, .16], cellLoc="right",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.3)
        for (row, col), cell in table.get_celld().items():
            cell.visible_edges = "B"
            cell.set_edgecolor("#bac5ca" if row == 0 else "#dee4e5")
            cell.set_linewidth(.65 if row == 0 else .4)
            if col == 0:
                cell.get_text().set_ha("left")
            elif row == 0:
                cell.get_text().set_ha("right")
            if row in (2, 6):
                cell.get_text().set_color(red)
        fig.savefig(output.with_suffix(".png"), dpi=300)
        pdf.savefig(fig)
        plt.close(fig)

        ranges = {}
        for joint in JOINTS:
            for col in range(3):
                values = np.array([signals[leg, joint][col] for leg in LEGS])
                low, high = min(0, values.min()), max(0, values.max())
                margin = max((high-low)*.08, .01)
                ranges[joint, col] = (low-margin, high+margin)

        for leg in LEGS:
            fig, axes = plt.subplots(4, 3, sharex=True, figsize=(8.0, 6.9))
            fig.subplots_adjust(left=.185, right=.975, bottom=.092, top=.812, hspace=.60, wspace=.30)
            fig.text(.038, .945, f"{title}   |   {leg}腿", fontsize=12, weight="bold")
            fig.text(.974, .948, f"腾空 {lift:.3f}–{land:.3f} s   /   Δt = {dt_ms:g} ms",
                     ha="right", color=grey, fontsize=8)
            fig.text(.038, .897, "各关节阶段内 |机械功率| 最大的采样点", fontsize=8.2)
            markers = [("o", teal), ("^", red)]
            for x, text, (marker, color) in zip((.48, .64), ("蹬地", "落地"), markers):
                fig.add_artist(plt.Line2D([x], [.903], transform=fig.transFigure, linestyle="none",
                                          marker=marker, color=color, markersize=4.3))
                fig.text(x+.013, .897, text, color=color, fontsize=8.2)
            for row, (joint, joint_label) in enumerate(zip(JOINTS, ("髋", "大腿", "膝", "轮"))):
                joint_signals = signals[leg, joint]
                sample_indices = [indices[np.argmax(np.abs(joint_signals[2][indices]))]
                                  for indices in (push, landing)]
                y = axes[row, 0].get_position().y0 + .075
                fig.text(.038, y+.035, joint_label + "关节", weight="bold", fontsize=9.5)
                for k, (i, (marker, color)) in enumerate(zip(sample_indices, markers)):
                    line_y = y+.009-k*.030
                    fig.add_artist(plt.Line2D([.043], [line_y], transform=fig.transFigure, linestyle="none",
                                              marker=marker, color=color, markersize=4))
                    fig.text(.053, line_y, f"{t[i]:.3f} s", color=color, va="center", fontsize=8)
                for col, series in enumerate(joint_signals):
                    ax = axes[row, col]
                    phase_background(ax, lift, land)
                    ax.plot(t, series, color=teal, lw=.8)
                    ax.set(xlim=(t[0], t[-1]), ylim=ranges[joint, col])
                    for x, i, (marker, color) in zip((.035, .56), sample_indices, markers):
                        ax.plot(t[i], series[i], marker=marker, color=color, ms=4.2, mec="white", mew=.4)
                        ax.plot(x, 1.078, marker=marker, color=color, ms=3.8, transform=ax.transAxes, clip_on=False)
                        ax.text(x+.045, 1.078, f"{series[i]:+.2f}", transform=ax.transAxes,
                                va="center", fontsize=8.5, color=color)
                    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
                    if row == 0:
                        ax.set_title(labels[col], y=1.21, pad=2, weight="bold")
                    if row == 3:
                        ax.set_xlabel("仿真时间 (s)")
            fig.savefig(output.with_name(f"{output.stem}_{leg}.png"), dpi=300)
            pdf.savefig(fig)
            plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("record").add_argument("csv", type=Path, nargs="?")
    drawing = commands.add_parser("plot")
    drawing.add_argument("csv", type=Path)
    drawing.add_argument("--title", required=True, help="motor configuration shown in the figure")
    args = parser.parse_args()
    timestamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d_%H%M")
    if args.command == "record" and args.csv is None:
        from motor_limits import BUS_VOLTAGE, IM6014_BRAKE_PEAK, IM6014_DRIVE_PEAK
        with TemporaryDirectory(dir=ROOT, prefix=".publish-") as tmp:
            draft = Path(tmp) / "jump.csv"
            height = record(draft)
            label = (f"跳跃_{BUS_VOLTAGE:g}V驱动{IM6014_DRIVE_PEAK:g}Nm制动{IM6014_BRAKE_PEAK:g}Nm"
                     f"_净空{height:.2f}cm_16关节采样")
            print(publish(draft, ROOT / "artifacts", label, timestamp))
    elif args.command == "record":
        record(args.csv)
        print(args.csv)
    elif args.csv.resolve().parent in (ROOT / "artifacts/csv", ROOT / "old/csv"):
        source = args.csv.resolve()
        base = source.parent.parent
        label = source.stem.split("_16关节采样")[0]
        with TemporaryDirectory(dir=ROOT, prefix=".publish-") as tmp:
            plot(source, args.title, Path(tmp) / "jump.csv")
            for draft in sorted(Path(tmp).iterdir()):
                kind = draft.stem.removeprefix("jump_") if "_" in draft.stem else (
                    "主图" if draft.suffix == ".png" else "16关节曲线")
                print(publish(draft, base, f"{label}_{kind}", timestamp))
    else:
        plot(args.csv, args.title)
        print(args.csv.with_suffix(".png"), args.csv.with_suffix(".pdf"))
