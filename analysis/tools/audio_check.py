"""Check the music path (FFmpeg + librosa) on a REAL recording.

    python analysis/tools/audio_check.py --video sample_dance.mp4 --trim 1.5 [--pose contracts/examples/sample_pose.json]

1. Decodes the video's soundtrack and runs the beat tracker -> BPM + first beats.
   Use these as --bpm / --first-beat for run_validation.py.
2. Makes an audio-only copy that starts --trim seconds later (FFmpeg) and
   measures the offset between the two. The right answer is -trim
   (the same music happens `trim` seconds EARLIER in the trimmed copy).
3. With --pose: shifts the pose timestamps by -trim (the dancer in the
   trimmed copy), then runs analyze() with the AUDIO-derived beats and offset.
   Timing should come out "on time": same performance, only the recording start differs.

Same recording on both sides, so this proves the plumbing and the offset maths
on real music; it does not prove accuracy for two different recordings.
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from _common import load_json, shift_time

from taalmel_analysis.audio import AudioUnavailable, analyse_audio_pair, decode_audio, estimate_beats, find_ffmpeg
from taalmel_analysis.compare import analyze


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--trim", type=float, default=1.5)
    ap.add_argument("--pose", help="pose JSON extracted from the same video")
    args = ap.parse_args(argv)

    try:
        beats = estimate_beats(decode_audio(args.video))
    except AudioUnavailable as exc:
        print(f"AUDIO UNAVAILABLE: {exc}")
        return 1
    print(f"1) Beat tracking: {beats.bpm:.1f} BPM, {len(beats.beat_times)} beats, "
          f"first beats {[round(float(b), 2) for b in beats.beat_times[:6]]}")
    print(f"   -> use: --bpm {beats.bpm:.1f} --first-beat {beats.beat_times[0]:.2f}")

    with tempfile.TemporaryDirectory() as tmp:
        trimmed = str(Path(tmp) / "trimmed.wav")
        cmd = [find_ffmpeg(), "-v", "error", "-y", "-ss", str(args.trim), "-i", args.video, "-vn",
               "-ac", "1", "-ar", "22050", trimmed]
        subprocess.run(cmd, check=True)
        found = analyse_audio_pair(args.video, trimmed)
    off = found["rehearsal_offset_sec"]
    err = abs(off - (-args.trim))
    ok = err <= 0.05
    print(f"2) Offset of a copy trimmed by {args.trim}s: measured {off:+.3f}s (expected {-args.trim:+.3f}s), "
          f"error {err * 1000:.0f} ms, confidence {found['offset_confidence']:.2f} -> {'PASS' if ok else 'CHECK'}")

    if args.pose:
        ref = load_json(args.pose)
        reh = shift_time(ref, -args.trim)
        timing = {"beat_times_sec": [float(b) for b in found["beat_times"]], "bpm": found["bpm"], "method": "audio",
                  "rehearsal_offset_sec": off, "offset_method": "audio"}
        res = analyze(ref, reh, timing)
        tc = res["summary"]["timing_status_counts"]
        print(f"3) analyze() with audio timing: method {res['timing_basis']['method']}, counts {res['summary']['counts_total']}, "
              f"timing {tc}, timing score {res['summary']['timing_score']}, posture {res['summary']['posture_score']}")
        ok = ok and tc["late"] + tc["early"] <= max(1, 0.1 * res["summary"]["counts_total"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
