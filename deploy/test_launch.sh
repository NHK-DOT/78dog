#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
preview() { CUDA_VISIBLE_DEVICES="$1" bash launch_2xa10.sh "$2" --mode nohup --dry-run; }
reject() {
  if preview "$@" >/dev/null 2>&1; then
    echo "Unexpectedly accepted devices=$1 config=$2" >&2
    exit 1
  fi
}
out=$(preview 3,1 jobs_example.conf)
[[ $out == *"CUDA_VISIBLE_DEVICES=3,1 bash ../deploy/joint_rc.sh"* ]]
[[ $out == *"--num-envs 100 --iterations 3000"* && $out != *"--course flat"* ]]
[[ $(grep -c '^\[.*\] CUDA_VISIBLE_DEVICES=' <<< "$out") == 1 ]]
reject 1 jobs_example.conf
reject 1,1 jobs_example.conf
reject 1,-1 jobs_example.conf
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
printf '%s\n' 'joint | both | true' '1 | extra | true' > "$tmp"
reject 1,3 "$tmp"
printf '%s\n' '0 | extra | true' 'joint | both | true' > "$tmp"
reject 1,3 "$tmp"
printf '%s\n' '0 | first | true' '1 | second | true' > "$tmp"
out=$(preview 3,1 "$tmp")
[[ $out == *"[first] CUDA_VISIBLE_DEVICES=3 true"* ]]
[[ $out == *"[second] CUDA_VISIBLE_DEVICES=1 true"* ]]
echo "Launcher checks passed"
