#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../xylsdog"
export PATH="$HOME/.local/bin:$PATH"
export MUJOCO_GL=egl
case "${1:-}" in
  --check-only) ;;
  '') uv sync --frozen --extra cu128 --python 3.12 ;;
  *) echo 'Usage: bash deploy/deploy_a10_server.sh [--check-only]' >&2; exit 2 ;;
esac
.venv/bin/python -B - <<'PY'
import torch

if torch.cuda.device_count() < 2:
    raise SystemExit("Expected two visible GPUs. For a single GPU run tools/check_78dog.py directly.")
for index in range(2):
    print(f"GPU {index}: {torch.cuda.get_device_name(index)}")
PY
IFS=, read -ra devices <<< "${CUDA_VISIBLE_DEVICES-0,1}"
for slot in 0 1; do
  CUDA_VISIBLE_DEVICES="${devices[slot]}" .venv/bin/python -B tools/check_78dog.py
done
echo '[OK] Both GPUs passed temporary 78dog SuperMimic training and recovery checks. No persistent run started.'
