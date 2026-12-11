"""Back up key 48V checkpoints and clear logs/rsl_rl so only the active run curve shows on K-line."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs" / "rsl_rl"
BACKUP_DIR = ROOT / "artifacts" / "checkpoints_48v"


def main():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    # Copy any final/latest model_*.pt from dog_48v_live before cleaning logs
    live_dir = LOG_DIR / "dog_48v_live"
    if live_dir.is_dir():
        for run in sorted(live_dir.iterdir()):
            if not run.is_dir():
                continue
            pts = sorted(run.glob("model_*.pt"), key=lambda p: int(p.stem.split("_")[-1]))
            if pts:
                latest = pts[-1]
                tag = run.name.split("_", 2)[-1] if "_" in run.name else run.name
                dst = BACKUP_DIR / f"{tag}_{latest.name}"
                shutil.copy2(latest, dst)
                print(f"[BACKUP] {latest} -> {dst}")

    for item in sorted(LOG_DIR.iterdir()):
        if item.is_dir():
            shutil.rmtree(item)
        elif item.is_file():
            item.unlink()
    print(f"[CLEAN] Cleared {LOG_DIR} cleanly for active K-line logging")


if __name__ == "__main__":
    main()
