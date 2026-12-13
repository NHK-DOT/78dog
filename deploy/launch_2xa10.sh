#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo 'Usage: bash deploy/launch_2xa10.sh JOBS.conf [--dry-run] [--mode auto|tmux|nohup] [--session NAME]'
}

fail() { echo "[ERROR] $*" >&2; exit 2; }

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  '') usage >&2; exit 2 ;;
esac
config=$1
shift
mode=auto
dry_run=0
session="78dog_sm_$(date +%Y%m%d_%H%M%S)_$$"
while (($#)); do
  case "$1" in
    --dry-run) dry_run=1; shift ;;
    --mode|--session)
      (($# >= 2)) || fail "$1 requires a value"
      if [[ $1 == --mode ]]; then mode=$2; else session=$2; fi
      shift 2 ;;
    *) fail "Unknown option: $1" ;;
  esac
done
[[ -f $config && -r $config ]] || fail "Cannot read job file: $config"
[[ $session =~ ^[a-zA-Z0-9_][a-zA-Z0-9_-]*$ ]] || fail "Invalid session name: $session"
case "$mode" in
  auto) if command -v tmux >/dev/null; then mode="tmux"; else mode="nohup"; fi ;;
  tmux|nohup) ;;
  *) fail "Invalid mode: $mode" ;;
esac

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
log_dir="${script_dir%/*}/run_logs/$session"
export PATH="$HOME/.local/bin:$PATH"
IFS=, read -r -a devices <<< "${CUDA_VISIBLE_DEVICES-0,1}"
pattern='^[[:space:]]*(joint|[01])[[:space:]]*\|[[:space:]]*([a-zA-Z0-9_][a-zA-Z0-9_-]*)[[:space:]]*\|[[:space:]]*([^[:space:]].*)$'
joint=0
names=()
commands=()
line_number=0
while IFS= read -r line || [[ -n $line ]]; do
  ((++line_number))
  line=${line%$'\r'}
  [[ $line =~ ^[[:space:]]*(#|$) ]] && continue
  [[ $line =~ $pattern ]] || fail "$config:$line_number: expected joint, 0 or 1, name and command separated by |"
  slot=${BASH_REMATCH[1]}
  name=${BASH_REMATCH[2]}
  command=${BASH_REMATCH[3]}
  ((joint == 0)) || fail "A joint job must be the only job"
  if [[ $slot == joint ]]; then
    ((${#names[@]} == 0)) || fail "A joint job must be the only job"
    [[ -n ${devices[0]:-} && ${devices[0]} != -1 && -n ${devices[1]:-} && ${devices[1]} != -1 ]] ||
      fail "Joint training requires two visible GPUs"
    [[ ${devices[0]} != "${devices[1]}" ]] || fail "Joint training requires distinct GPUs"
    joint=1
    slot=0
    devices[0]="${devices[0]},${devices[1]}"
  fi
  [[ -z ${names[slot]+set} ]] || fail "$config:$line_number: duplicate GPU slot $slot"
  [[ -n ${devices[slot]:-} && ${devices[slot]} != -1 ]] || fail "GPU slot $slot is masked out"
  bash -n -c "$command" || fail "$config:$line_number: invalid Bash command"
  names[slot]=$name
  commands[slot]=$command
done < "$config"
((${#names[@]})) || fail "No active jobs in $config"
if ((${#names[@]} == 2)) && [[ ${devices[0]} == "${devices[1]}" ]]; then
  fail 'Both slots refer to the same GPU'
fi

printf 'Mode: %s | session: %s | logs: %s\n' "$mode" "$session" "$log_dir"
for slot in "${!names[@]}"; do
  printf '[%s] CUDA_VISIBLE_DEVICES=%s %s\n' "${names[slot]}" "${devices[slot]}" "${commands[slot]}"
done
((dry_run == 0)) || exit 0
command -v "$mode" >/dev/null || fail "Missing executable: $mode"
if [[ $mode == tmux ]] && tmux has-session -t "=$session" 2>/dev/null; then
  fail "tmux session already exists: $session"
fi
mkdir -p "${log_dir%/*}"
mkdir "$log_dir"
if [[ $mode == tmux ]]; then
  tmux new-session -d -s "$session" -n dispatch 'exec cat'
  trap 'tmux kill-window -t "=$session:=dispatch"' EXIT
fi
for slot in "${!names[@]}"; do
  label="gpu${slot}_${names[slot]}"
  if ((joint)); then label="joint_${names[slot]}"; fi
  run=(env "PATH=$PATH" "CUDA_VISIBLE_DEVICES=${devices[slot]}" "DOG78_SESSION=$session" MUJOCO_GL=egl OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
       bash "$script_dir/run_job.sh" "$log_dir/$label" "${commands[slot]}" "$mode")
  if [[ $mode == tmux ]]; then
    tmux new-window -d -t "=$session:" -n "$label" "${run[@]}"
  else
    nohup "${run[@]}" </dev/null >"$log_dir/$label.log" 2>&1 &
    printf '%s %s\n' "$!" "$label" >> "$log_dir/pids.txt"
  fi
done
echo "[SUBMITTED] ${#names[@]} job(s). Check .log and .exit files in $log_dir"
if [[ $mode == tmux ]]; then echo "tmux attach -t $session"; fi
