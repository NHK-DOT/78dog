"""Render measured arena trajectories. No control or physics stepping during playback."""
import argparse
import json
import os
from pathlib import Path
import subprocess

import torch
from PIL import Image, ImageDraw

from render_guided78 import Renderer, write, W, H, FPS


LABELS = ("中央起跑", "限高框", "绕桩", "梅花桩", "高墙", "单木桥", "砖木坑", "沟壑组合", "轮胎阵")


def render(folder):
    info = json.loads((folder / "field.json").read_text())
    rows = list(info["diagnostics"].values())
    state = torch.load(folder / "trajectory.pt", map_location="cpu", weights_only=True)
    qs = state["qs"].numpy()
    trace = state["trace"].numpy()
    assert qs.shape[1] == len(rows) == 9 and len(qs) == max(r["steps"] for r in rows) + 1
    r = Renderer(folder / "field")
    r.cam.distance = 2.35
    r.cam.elevation = -32.
    r.cam.azimuth = 74.
    filename = folder / "replay.partial.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{3*W}x{3*H}", "-framerate", str(FPS), "-i", "pipe:0", "-an",
                          "-c:v", "h264_nvenc", "-gpu", "0", "-cq", "20", "-preset", "p3", "-pix_fmt",
                          "yuv420p", "-movflags", "+faststart", str(filename)], stdin=subprocess.PIPE)
    try:
        frames = list(range(0, len(qs), 2))
        if frames[-1] != len(qs)-1:
            frames.append(len(qs)-1)
        views = [None] * 9
        prev = -1
        for k in frames:
            pic = Image.new("RGB", (3*W, 3*H))
            d = ImageDraw.Draw(pic)
            for i, row in enumerate(rows):
                x, y = (i % 3)*W, (i // 3)*H
                frame = min(k, row["steps"])
                if prev < row["steps"]:
                    q = qs[frame, i]
                    views[i] = r.frame(q, (0., q[1], max(q[2]-.36, 0.)))
                pic.paste(views[i], (x, y))
                d.rectangle((x, y, x+W-1, y+36), fill="#162738")
                d.rectangle((x, y+H-32, x+W-1, y+H-1), fill="#142333")
                reached = int(trace[frame-1, i, 1])-1 if frame else 0
                done = frame == row["steps"]
                label = "测试中"
                if done:
                    label = "失稳或出界" if row["failed"] else ("航点结束" if row["stable"] else "测试截止")
                write(d, (x+15, y+17), LABELS[i], 20, bold=True)
                write(d, (x+W-16, y+17), f"{frame/50:.2f} s    {label}", 18,
                      "#FFBD82" if done else "#98E4CE", anchor="rm")
                desc = "SuperMimic + S45" if info.get("residual") else "SuperMimic"
                write(d, (x+15, y+H-16), f"{desc}    {info['iteration']} 轮", 17)
                write(d, (x+W-15, y+H-16), f"航点 {reached}/{row['required']}   未判分", 17, anchor="rm")
            prev = k
            p.stdin.write(pic.tobytes())
        for _ in range(FPS):
            p.stdin.write(pic.tobytes())
        pic.save(folder / "last.jpg", quality=91)
    finally:
        p.stdin.close()
        code = p.wait()
        r.r.close()
    if code:
        raise RuntimeError(f"NVENC exited with {code}")
    n = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=nb_frames", "-of", "csv=p=0", str(filename)])
    if int(n) != len(frames) + FPS:
        raise RuntimeError("Incomplete video")
    filename.replace(folder / "replay.mp4")
    print("VERIFIED", folder, len(frames) + FPS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES") not in ("1", "3") or not os.environ.get("MUJOCO_EGL_DEVICE_ID"):
        parser.error("Bind CUDA and EGL to an authorized GPU")
    render(args.folder)
