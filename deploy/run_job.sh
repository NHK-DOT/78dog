#!/usr/bin/env bash
set -euo pipefail

output=$1
if [[ $3 == tmux ]]; then
  exec > >(tee "$output.log") 2>&1
fi
trap 'printf "%s\n" "$?" > "$output.exit"' EXIT
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../xylsdog"
printf '[START] %s GPU=%s JOB=%s\n' "$(date -Is)" "$CUDA_VISIBLE_DEVICES" "${output##*/}"
bash -o pipefail -c "$2"
printf '[DONE] %s\n' "$(date -Is)"
