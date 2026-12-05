"""Reproduce the gantry GIF from the frozen actor and the matching evaluation CSV."""

import argparse
import csv
from pathlib import Path
import subprocess

from imageio_ffmpeg import get_ffmpeg_exe
import mujoco
from PIL import Image, ImageDraw, ImageFont
import torch

from train_gantry_clearance import Gantry, rollout


class RecordingRobot(Gantry):
    def reset_trial(self, *args):
        super().reset_trial(*args)
        self.samples = [(self.data.time, self.data.qpos.copy())]
        self.steps = 0

    def drive_targets(self, *args):
        super().drive_targets(*args)
        self.steps += 1
        if self.steps % 5 == 0:
            self.samples.append((self.data.time, self.data.qpos.copy()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--font", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8") as stream:
        best = max(csv.DictReader(stream), key=lambda row: (
            -int(row["frame_contact_steps"]), float(row["min_clearance_m"])))
    robot = RecordingRobot()
    weights = torch.load(args.checkpoint, weights_only=True, map_location="cpu")["weights"].numpy()
    pose = (float(best["offset_m"]), float(best["yaw_rad"]), float(best["start_x_m"]))
    _, result = rollout(robot, weights, *pose, audit=True)
    for key, value in result.items():
        if str(value) != best[key]:
            raise ValueError(f"Replay disagrees with the evaluation CSV at {key}: {value} / {best[key]}")

    width, height = 800, 324
    robot.model.vis.global_.offwidth = width
    robot.model.vis.global_.offheight = height
    font = ImageFont.truetype(args.font, 19)
    title = ImageFont.truetype(args.font, 22)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [.98, robot.centre, .19]
    camera.elevation, camera.azimuth, camera.distance = -15, 84, 2.40
    opts = mujoco.MjvOption()
    opts.flags[mujoco.mjtVisFlag.mjVIS_TRANSPARENT] = False
    palette = "[0:v]split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3"
    cmd = [get_ffmpeg_exe(), "-loglevel", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{width}x{height+88}", "-r", "10", "-i", "-", "-filter_complex", palette,
           "-loop", "0", str(args.output)]
    verdict = "验收通过" if result["passed"] else "验收未通过"
    contact = "全程无碰架" if result["frame_contact_steps"] == 0 else "有架体接触"
    side_mm = result["min_side_m"] * 1000
    side = f"侧向越界 {-side_mm:.1f} mm" if side_mm < 0 else f"最小侧距 {side_mm:.1f} mm"
    rest = "已站稳" if result["rest_s"] >= 1 else f"{result['end_s']:g} s 内未站稳"
    with mujoco.Renderer(robot.model, height=height, width=width) as renderer, subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for time, qpos in robot.samples:
            robot.data.qpos[:] = qpos
            mujoco.mj_forward(robot.model, robot.data)
            renderer.update_scene(robot.data, camera=camera, scene_option=opts)
            canvas = Image.new("RGB", (width, height+88), "#182227")
            canvas.paste(Image.fromarray(renderer.render()), (0, 42))
            draw = ImageDraw.Draw(canvas)
            draw.text((16, 19), "78dog SuperMimic  ·  限高架", font=title, anchor="lm", fill="white")
            draw.text((width-16, 19), f"MuJoCo     {time:04.1f} s", font=font, anchor="rm", fill="#d5e9e3")
            lo, hi = robot.envelope(exact=True)
            if time >= result["end_s"] - 2 - 1e-8:
                line = f"{verdict}     {contact}  ·  {side}  ·  {rest}"
            elif hi[0] < robot.entry:
                line = f"入架前     梁底高度 {robot.ceiling*1000:.0f} mm"
            elif lo[0] <= robot.exit:
                margin = min(lo[1] - robot.side_min, robot.side_max - hi[1])
                line = f"架内     顶部净空 {(robot.ceiling-hi[2])*1000:+.1f} mm     侧距 {margin*1000:+.1f} mm"
            else:
                line = f"已出框     出框时间 {result['exit_s']:.3f} s"
            draw.text((16, height+64), line, font=font, anchor="lm", fill="white")
            encoder.stdin.write(canvas.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("GIF encoding failed")


if __name__ == "__main__":
    main()
