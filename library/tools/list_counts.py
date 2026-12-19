"""List every count of a pose recording with its time and how much the body moves.

Use it to pick a calm 4-count section for cut_move_from_pose.py.

  python library\\tools\\list_counts.py --pose tests\\fixtures\\private\\anshu.pose.json --bpm 123 --first-beat 0.14
"""
import argparse
import json
from pathlib import Path

import numpy as np

# Wrists, elbows, knees, ankles (MediaPipe indices): the joints that show how busy a move is.
JOINTS = [13, 14, 15, 16, 25, 26, 27, 28]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pose", required=True)
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--first-beat", type=float, required=True)
    args = ap.parse_args()

    frames = json.loads(Path(args.pose).read_text(encoding="utf-8"))["frames"]
    beat = 60.0 / args.bpm
    last_t = frames[-1]["t"]
    rows = []
    count = 1
    while args.first_beat + count * beat <= last_t:
        t0 = args.first_beat + (count - 1) * beat
        t1 = t0 + beat
        pts = [np.array([f["landmarks"][j][:2] for j in JOINTS], dtype=float)
               for f in frames if t0 <= f["t"] < t1 and f.get("landmarks")]
        total = len([f for f in frames if t0 <= f["t"] < t1])
        move = float(np.mean([np.abs(b - a).sum() for a, b in zip(pts, pts[1:])])) if len(pts) > 1 else float("nan")
        rows.append((count, t0, t1, move, len(pts), total))
        count += 1

    ok = [r[3] for r in rows if not np.isnan(r[3])]
    lo, hi = np.percentile(ok, 33), np.percentile(ok, 66)
    print("count  start-end (s)   movement  level   person found")
    for c, t0, t1, m, found, total in rows:
        level = "calm" if m <= lo else ("medium" if m <= hi else "busy")
        print(f"{c:5d}  {t0:6.2f}-{t1:6.2f}   {m:8.4f}  {level:6s}  {found}/{total}")
    print("\nPick 4 counts in a row that are mostly 'calm' or 'medium' with the person found in every frame.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
