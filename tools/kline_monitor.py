"""Query live train-kline HTTP API (127.0.0.1:8791) for real-time RL monitoring & tuning."""

from __future__ import annotations

import argparse
import json
from urllib.parse import quote
import urllib.request


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8791)
    parser.add_argument("--run", default="", help="Substring or exact path of run (default: newest)")
    parser.add_argument("--bucket", type=int, default=20, help="K-line candle bucket size in iterations")
    parser.add_argument(
        "--kline-tags",
        default="Train/mean_reward,Train/mean_episode_length,Loss/value,Policy/mean_std",
        help="Comma-separated tags to print full OHLC candles for",
    )
    args = parser.parse_args()

    base = f"http://127.0.0.1:{args.port}"
    runs_data = get_json(f"{base}/api/runs")
    runs = runs_data.get("runs", [])
    if not runs:
        print("No runs found on train-kline.")
        return 1

    target = runs[0]
    if args.run:
        for r in runs:
            if args.run in r["path"] or args.run in r["name"]:
                target = r
                break

    run_path = target["path"]
    q_run = quote(run_path, safe="")
    meta = get_json(f"{base}/api/run?path={q_run}")
    s = meta["summary"]
    print(f"=== RUN: {target['group']}/{target['name']} (live={meta['live']}) ===")
    print(f"Path  : {run_path}")
    print(f"Steps : {s['first_step']} -> {s['last_step']} ({s['tag_count']} tags, {s['points']} points)")
    if meta.get("params"):
        print(f"Params: {meta['params']}")

    print("\n--- Latest Scalar Snapshot ---")
    for t in meta["tags"]:
        if t["tag"].endswith("/time"):
            continue
        print(f"  {t['tag']:44s} | step={t['step']:5d} | val={t['latest']:+10.4f} | delta={t['delta']:+9.4f}")

    for tag in [x.strip() for x in args.kline_tags.split(",") if x.strip()]:
        try:
            kdata = get_json(f"{base}/api/series?path={q_run}&tag={quote(tag, safe='')}&bucket={args.bucket}&mode=candle")
        except Exception:
            continue
        candles = kdata.get("candles", [])
        if not candles:
            continue
        print(f"\n--- K-Line ({args.bucket} it/candle): {tag} ---")
        for c in candles[-10:]:
            arrow = "▲" if c["c"] >= c["o"] else "▼"
            print(
                f"  [{c['s']:4d}..{c['e']:4d}] {arrow} O={c['o']:+8.3f} H={c['h']:+8.3f} "
                f"L={c['l']:+8.3f} C={c['c']:+8.3f} (thr={c['thr']:.1f} it/min)"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
