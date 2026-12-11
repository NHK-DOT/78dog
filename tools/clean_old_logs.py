"""Clean old TensorBoard/K-line run logs under logs/rsl_rl so only new active runs are shown."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs" / "rsl_rl"


def main():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    removed = []
    for item in sorted(LOG_DIR.iterdir()):
        if item.is_dir():
            shutil.rmtree(item)
            removed.append(item.name)
        elif item.is_file():
            item.unlink()
            removed.append(item.name)
    print(f"[CLEAN] Removed {len(removed)} old log group(s) from {LOG_DIR}: {removed}")


if __name__ == "__main__":
    main()
