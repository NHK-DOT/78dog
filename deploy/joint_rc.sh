#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../xylsdog"
: "${CUDA_VISIBLE_DEVICES:?Select two devices, for example 1,3}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID MUJOCO_GL=egl WANDB_MODE=disabled
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$PWD:$PWD/src:$PWD/mjlab/src"
exec .venv/bin/python -B -u tools/train_78dog.py --joint --course rc2027 "$@"
