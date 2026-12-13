"""Serial, resumable CUDA-only evaluation for a finite set of training checkpoints."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--level", type=int, default=0)
    p.add_argument("--pid", type=int, required=True)
    p.add_argument("--every", type=int, help="Evaluate a multiple of the checkpoint interval and the final model")
    args = p.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES") not in ("1", "3"):
        p.error("Expose exactly GPU 1 or GPU 3")
    settings = json.loads((args.run / "settings.json").read_text())
    start = settings["start"]
    stop = start + settings["args"]["iterations"]
    period = settings["args"]["save_interval"]
    if args.every is not None:
        if args.every < period or args.every % period:
            p.error("--every must be a positive multiple of the save interval")
        period = args.every
    os.environ["MUJOCO_EGL_DEVICE_ID"] = os.environ.get("MUJOCO_EGL_DEVICE_ID", os.environ["CUDA_VISIBLE_DEVICES"])
    checkpoints = list(range((start // period + 1) * period, stop, period)) + [stop]
    args.out.mkdir(parents=True, exist_ok=True)
    for iteration in checkpoints:
        ckpt = args.run / f"sm78_{iteration:06d}.pt"
        while not ckpt.is_file():
            try:
                os.kill(args.pid, 0)
            except ProcessLookupError:
                if not ckpt.is_file():
                    raise RuntimeError(f"Training exited before {ckpt} was written")
            time.sleep(10)
        name = args.out / f"student_L{args.level}_{iteration:04d}"
        if not name.with_suffix(".json").exists():
            subprocess.run([sys.executable, "-B", "-u", str(Path(__file__).with_name("eval_guided78.py")),
                            "--student", str(ckpt), "--level", str(args.level), "--output", str(name)], check=True)
        data = json.loads(name.with_suffix(".json").read_text())
        if (data["kind"] != "student" or data["iteration"] != iteration or data["level"] != args.level
                or data["checkpoint_sha256"] != hashlib.sha256(ckpt.read_bytes()).hexdigest()):
            raise RuntimeError(f"Wrong evaluation for {ckpt}")
        if not name.with_suffix(".mp4").exists():
            subprocess.run([sys.executable, "-B", "-u", str(Path(__file__).with_name("render_guided78.py")),
                            str(name)], check=True)
        print("VERIFIED", name, data["passed"], flush=True)


if __name__ == "__main__":
    main()
