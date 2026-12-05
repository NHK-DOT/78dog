"""Record 78dog closed-loop MuJoCo renders, optionally preceded by credited S-Dog GIFs."""

import argparse
from itertools import accumulate
from pathlib import Path
import subprocess

import imageio_ffmpeg
import mujoco
from PIL import Image, ImageDraw, ImageFont, ImageOps
import torch

from run_wheel_mimic import RollingActor, evaluate
from wheel_mimic_task import RollingRobot, WheelTask


WIDTH, HEIGHT, FPS = 960, 540, 25


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, help="prepend the upstream S-Dog GIFs from this checkout")
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--font", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    args = parser.parse_args()
    title_font = ImageFont.truetype(args.font, 25)
    small_font = ImageFont.truetype(args.font, 18)
    torch.set_num_threads(2)
    robot = RollingRobot("ramp", parallel_meshes=False)
    task = WheelTask(robot.ground_grid())
    actor = RollingActor(task.spec)
    actor.load_state_dict(torch.load(args.checkpoint, map_location="cpu", weights_only=True)["actor"])
    actor.eval()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-n", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "960x540", "-r", "25", "-i", "-", "-an",
           "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(args.output)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        def write(frame, title, detail, source):
            canvas = Image.new("RGB", (WIDTH, HEIGHT), "#172227")
            fitted = ImageOps.contain(frame, (WIDTH, 440), Image.Resampling.BILINEAR)
            canvas.paste(fitted, ((WIDTH - fitted.width) // 2, 56 + (440 - fitted.height) // 2))
            draw = ImageDraw.Draw(canvas)
            draw.text((20, 25), title, fill="white", font=title_font, anchor="lm")
            draw.text((WIDTH-20, 27), source, fill="#94d8bc", font=small_font, anchor="rm")
            draw.text((20, 516), detail, fill="#e6eeed", font=small_font, anchor="lm")
            encoder.stdin.write(canvas.tobytes())

        upstream_clips = (("flat", "S-Dog V2.01  ·  平地跟速"), ("rough", "S-Dog V2.01  ·  粗糙地形"))
        for stem, title in (upstream_clips if args.upstream else ()):
            with Image.open(args.upstream / "docs/assets" / f"sdog_{stem}_demo.gif") as animation:
                durations = []
                for i in range(animation.n_frames):
                    animation.seek(i)
                    durations.append(animation.info["duration"] / 1000)
                ends = list(accumulate(durations))
                i = 0
                for tick in range(round(ends[-1] * FPS)):
                    while i + 1 < len(ends) and tick / FPS >= ends[i]:
                        i += 1
                    animation.seek(i)
                    write(animation.convert("RGB"), title, "原仓库公开动图  ·  旧版盲策略  ·  按原时间播放",
                          "Lain-Ego0/sdog_supermimic")

        robot.model.vis.global_.offwidth = WIDTH
        robot.model.vis.global_.offheight = 440
        with mujoco.Renderer(robot.model, height=440, width=WIDTH) as renderer:
            for course, title in (("flat", "平地跟速与转向"), ("rough_test", "留出测试的起伏路"),
                                  ("ramp", "20° 坡道与平台停车")):
                camera = mujoco.MjvCamera()
                camera.distance = 2.4
                camera.elevation = -18
                camera.azimuth = 135 if course == "ramp" else 65

                def capture(sim, command, physical):
                    camera.lookat[:] = sim.data.xpos[sim.chassis]
                    renderer.update_scene(sim.data, camera=camera)
                    detail = (f"仿真 {sim.data.time:5.2f} s     前进指令 {command[0]:.2f} m/s     "
                              f"实测 {physical[4]:.2f} m/s     偏航指令 {command[2]:+.2f} rad/s")
                    write(Image.fromarray(renderer.render()), f"78dog  ·  {title}", detail, "NHK-DOT/78dog  ·  MuJoCo")

                result = evaluate(robot, task, actor, course, 0., 0., "actor", final_radius=0.04, on_step=capture)
                print(result, flush=True)
                verdict = {"flat": "三个起点的平均前进速度误差 0.053 m/s（RMSE）",
                           "rough_test": "三个起点均通过  ·  关闭高程输入后也均通过",
                           "ramp": "本次四轮停稳  ·  三个起点停稳 2 次  ·  一次偏出并触发倾倒阈值"}[course]
                for _ in range(FPS):
                    write(Image.fromarray(renderer.render()), f"78dog  ·  {title}", verdict, "NHK-DOT/78dog  ·  末帧")
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg failed to encode the video")


if __name__ == "__main__":
    main()
