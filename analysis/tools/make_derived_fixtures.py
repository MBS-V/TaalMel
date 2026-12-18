"""Make controlled test variants of ONE real pose recording.

    python analysis/tools/make_derived_fixtures.py --pose contracts/examples/sample_pose.json --bpm 100

Writes to tests/fixtures/private/derived/ (git-ignored) by default:
  derived_late.pose.json      every move half a beat late (music offset stays 0)
  derived_mirrored.pose.json  copied like a mirror
  derived_camera.pose.json    smaller, off-centre, jittered (camera distance)
  derived_occluded.pose.json  legs + left arm hidden for ~15% of the clip
  manifest.json               what was done, and what the engine SHOULD report

These are programmatic edits of one recording. They check that the engine
finds what we planted; they are NOT independent real-world validation.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import ROOT, camera_pose, load_json, mirror_pose, occlude_pose, save_json, shift_time

LEGS_AND_LEFT_ARM = [13, 15, 23, 24, 25, 26, 27, 28]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pose", required=True, help="real reference pose JSON")
    ap.add_argument("--bpm", type=float, required=True, help="beat rate used to size the half-beat delay")
    ap.add_argument("--out", default=str(ROOT / "tests" / "fixtures" / "private" / "derived"))
    args = ap.parse_args(argv)

    ref = load_json(args.pose)
    half_beat = 0.5 * 60.0 / args.bpm
    t_end = ref["frames"][-1]["t"]
    occ = (round(0.45 * t_end, 2), round(0.60 * t_end, 2))
    out = Path(args.out)
    cases = {
        "derived_late": (shift_time(ref, half_beat),
                         f"Most counts 'late', median lag about {half_beat * 1000:.0f} ms; posture stays high"),
        "derived_mirrored": (mirror_pose(ref),
                             "Posture stays high (mirroring is not penalised); mirror.detected true unless the dance is left-right symmetric"),
        "derived_camera": (camera_pose(ref),
                           "Posture stays high (normalisation removes size and position); few or no issues"),
        "derived_occluded": (occlude_pose(ref, occ[0], occ[1], LEGS_AND_LEFT_ARM),
                             f"Counts between {occ[0]} s and {occ[1]} s are low confidence with NO score"),
    }
    manifest = {"source_pose": str(args.pose), "bpm_used": args.bpm, "half_beat_sec": half_beat,
                "occlusion_window_sec": occ, "cases": {}}
    for name, (data, expect) in cases.items():
        save_json(data, out / f"{name}.pose.json")
        manifest["cases"][name] = {"file": f"{name}.pose.json", "expected": expect, "transform": data["meta"]["transform"]}
        print(f"wrote {out / (name + '.pose.json')}")
    save_json(manifest, out / "manifest.json")
    print(f"wrote {out / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
