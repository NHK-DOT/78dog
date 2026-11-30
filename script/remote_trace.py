"""Rolling, physics-rate telemetry for an interactive drive."""

import csv
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import numpy as np

from plot_jump_trace import JOINTS, LEGS, ROOT, publish


class DriveTrace:
    def __init__(self, robot, seconds=60):
        self.names = [leg + joint + "_joint" for leg in LEGS for joint in JOINTS]
        self.dofs = [robot.model.joint(name).dofadr[0] for name in self.names]
        self.rows = np.empty((round(seconds / robot.model.opt.timestep), 1 + 2 * len(self.names)))
        self.count = 0

    def step(self, robot, target, jump):
        row = self.rows[self.count % len(self.rows)]
        row[0] = robot.data.time
        row[1:17] = robot.data.qvel[self.dofs]
        robot.drive(target, jump)
        row[17:] = robot.data.qfrc_applied[self.dofs] + robot.data.qfrc_actuator[self.dofs]
        self.count += 1

    def snapshot(self):
        end = self.count % len(self.rows)
        if self.count < len(self.rows):
            return self.rows[:end].copy()
        return np.concatenate((self.rows[end:], self.rows[:end]))


def export_trace(rows, names, base=None):
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure

    base = Path(base) if base is not None else ROOT / "artifacts"
    base.mkdir(parents=True, exist_ok=True)
    t, speed, torque = rows[:, 0], rows[:, 1:17], rows[:, 17:]
    rpm = speed * (30 / np.pi)
    power = speed * torque
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d_%H%M")
    label = "遥控_48V_16关节仿真曲线"
    with TemporaryDirectory(dir=base, prefix=".publish-") as tmp:
        csv_file = Path(tmp) / "drive.csv"
        with csv_file.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["time_s", *[f"{name}.{unit}" for name in names
                                        for unit in ("torque_Nm", "speed_rpm", "power_W")]])
            values = np.stack((torque, rpm, power), axis=2).reshape(len(t), -1)
            writer.writerows(np.column_stack((t, values)))
        pdf_file = Path(tmp) / "drive.pdf"
        with PdfPages(pdf_file) as pdf:
            fig = Figure(figsize=(8.3, 6), layout="constrained")
            fig.suptitle(f"78dog  /  Mechanical shaft power     |     {len(t)} samples")
            totals = (np.maximum(power, 0).sum(axis=1), power.sum(axis=1))
            for ax, series, title in zip(fig.subplots(2, 1, sharex=True), totals, ("Positive output", "Net output")):
                peak = np.argmax(series)
                ax.plot(t, series, lw=.9)
                ax.plot(t[peak], series[peak], "o", ms=4)
                ax.set_title(f"{title}: mean {series.mean():.2f} W, peak {series[peak]:.2f} W at {t[peak]:.3f} s")
                ax.set_ylabel("Power (W)")
                ax.grid(axis="y", alpha=.22)
            ax.set_xlabel("Simulation time (s)")
            pdf.savefig(fig)
            for leg, name in enumerate(("Front left", "Front right", "Rear left", "Rear right")):
                fig = Figure(figsize=(8.3, 7), layout="constrained")
                axes = fig.subplots(3, 1, sharex=True)
                fig.suptitle(f"78dog  /  {name}     |     {t[0]:.3f} - {t[-1]:.3f} s")
                for ax, series, unit in zip(axes, (torque, rpm, power),
                                            ("Torque (N m)", "Shaft speed (rpm)", "Mechanical power (W)")):
                    for j, joint in enumerate(("Hip", "Thigh", "Knee", "Wheel")):
                        data = series[:, leg * 4 + j]
                        peak = np.argmax(np.abs(data))
                        line, = ax.plot(t, data, lw=.9, label=f"{joint}: {data[peak]:+.2f}")
                        ax.plot(t[peak], data[peak], ".", color=line.get_color(), ms=4)
                    ax.set_ylabel(unit)
                    ax.grid(axis="y", alpha=.22)
                    ax.legend(ncol=4, fontsize=8, loc="upper left",
                              bbox_to_anchor=(0, 1.19), frameon=False)
                axes[-1].set_xlabel("Simulation time (s)")
                pdf.savefig(fig)
        csv_path = publish(csv_file, base, label, stamp)
        try:
            pdf_path = publish(pdf_file, base, label, stamp)
        except OSError:
            csv_path.unlink()
            raise
        return csv_path, pdf_path
