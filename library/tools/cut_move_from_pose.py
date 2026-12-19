"""Cut a 4-count piece out of a real, consented pose recording and save it as a library move.

Example (PowerShell, one line):
  python library\\tools\\cut_move_from_pose.py --pose tests\\fixtures\\private\\anshu.pose.json
      --bpm 123 --first-beat 0.14 --start-count 9 --id anshu_hip_sway
      --name-en "Hip sway" --name-hi "हिप स्वे" --difficulty 1 --focus full
      --movement-type other --consent "Anshu, text message, 2026-12-18"

Then open the new JSON in library/moves/ and write the per-count coaching lines (en + hi).
"""
import argparse
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "src"))
from taalmel_analysis.library import angles_dict, parse_move  # noqa: E402

MOVES = ROOT / "library" / "moves"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pose", required=True, help="taalmel.pose.v1 file of a consented recording")
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--first-beat", type=float, required=True, help="time of count 1, in seconds")
    ap.add_argument("--start-count", type=int, required=True, help="first count of the move (1-based)")
    ap.add_argument("--counts", type=int, default=4)
    ap.add_argument("--id", required=True, help="lowercase_with_underscores, must be new")
    ap.add_argument("--name-en", required=True)
    ap.add_argument("--name-hi", required=True)
    ap.add_argument("--difficulty", type=int, choices=[1, 2, 3], required=True)
    ap.add_argument("--focus", default="full", choices=["upper", "full", "lower"])
    ap.add_argument("--movement-type", default="other", choices=["step", "arm", "bounce", "turn", "other"])
    ap.add_argument("--has-turn", action="store_true")
    ap.add_argument("--consent", required=True, help="who agreed and when, e.g. 'Anshu, text, 2026-12-18'")
    ap.add_argument("--template", default="hip_bounce_hands.json", help="existing move to copy fields from")
    args = ap.parse_args()

    out = MOVES / f"{args.id}.json"
    if out.exists():
        sys.exit(f"{out} already exists; choose another --id")

    pose = json.loads(Path(args.pose).read_text(encoding="utf-8"))
    beat = 60.0 / args.bpm
    t0 = args.first_beat + (args.start_count - 1) * beat
    t1 = t0 + args.counts * beat
    # Keep one extra frame on each side so the pose fully covers the first and last beat.
    step = 1.0 / float(pose.get("fps") or 15)
    frames = [f for f in pose["frames"] if t0 - step - 1e-6 <= f["t"] <= t1 + step + 1e-6]
    if not frames or frames[0]["t"] > t0 or frames[-1]["t"] < t1:
        sys.exit(f"the recording does not cover {t0:.2f}-{t1:.2f}s; choose an earlier --start-count")
    if len(frames) < 4:
        sys.exit(f"only {len(frames)} frames between {t0:.2f}s and {t1:.2f}s; check bpm/first-beat/start-count")
    missing = sum(1 for f in frames if not f.get("landmarks"))
    if missing:
        print(f"warning: {missing}/{len(frames)} frames have no person; pick a cleaner section if this is high")

    # Re-time the piece so it starts at 0, like the existing moves.
    start = frames[0]["t"]
    new_frames = []
    for f in frames:
        g = copy.deepcopy(f)
        g["t"] = round(f["t"] - start, 4)
        new_frames.append(g)
    new_pose = dict(pose, frames=new_frames)
    new_pose["video_key"] = None
    beats = [round(t0 - start + i * beat, 4) for i in range(args.counts + 1)]

    data = json.loads((MOVES / args.template).read_text(encoding="utf-8"))
    data.update({
        "id": args.id,
        "counts": args.counts,
        "bpm_recorded": args.bpm,
        "beat_times_sec": beats,
        "difficulty": args.difficulty,
        "movement_type": args.movement_type,
        "focus": args.focus,
        "has_turn": args.has_turn,
        "pose": new_pose,
        "provenance": {
            "kind": "team-recording",
            "human_recording": True,
            "license": "MIT (TaalMel repository licence); movement recorded by a consenting participant, cut by the TaalMel team",
            "consent_reference": args.consent,
            "notes": f"Counts {args.start_count}-{args.start_count + args.counts - 1} cut from a consented recording "
                     f"by library/tools/cut_move_from_pose.py.",
        },
    })
    data["name"] = {**data["name"], "en": args.name_en, "hi": args.name_hi}
    data["description"] = {k: "TODO: one-line description" for k in data["description"]}
    data["coaching"] = {k: ["TODO: coaching for this count"] * args.counts for k in data["coaching"]}

    move = parse_move(data)
    data["entry_pose_angles_deg"] = angles_dict(move.entry_angles)
    data["exit_pose_angles_deg"] = angles_dict(move.exit_angles)

    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out}: {len(new_frames)} frames, {t0:.2f}-{t1:.2f}s of the source, beats {beats}")
    print("Next: replace the TODO description and coaching lines (en + hi), then run the library tests.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
