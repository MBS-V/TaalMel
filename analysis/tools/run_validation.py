"""Run the REAL analysis engine on the derived fixtures and write an evidence report.

    python analysis/tools/run_validation.py --reference contracts/examples/sample_pose.json \
        --derived tests/fixtures/private/derived --bpm 100 --first-beat 0.5

Optional: --extra contracts/examples/rehearsal_pose.json --extra-window 5.5 11.0
          (your own modified rehearsal and the time window you changed)
          --adapt-start 9 --adapt-end 12 (section to test adaptation on)

Writes <derived>/report.json and <derived>/report.md. Every number in the
report is computed by the engine on this run; the "check" column compares it
with what the planted change should produce. A CHECK result is not a crash:
it means look at that case by hand and explain it in the handoff.
"""
from __future__ import annotations

import argparse
import statistics
import time
from pathlib import Path

from _common import ROOT, load_json, save_json

from taalmel_analysis.adapt import AdaptationInputError, propose_adaptation
from taalmel_analysis.compare import analyze
from taalmel_analysis.library import load_library


def timing_counts(res):
    return res["summary"]["timing_status_counts"]


def run_case(ref, reh, timing):
    t0 = time.perf_counter()
    res = analyze(ref, reh, timing)
    return res, time.perf_counter() - t0


def check_identity(res, _):
    s = res["summary"]
    ok = (s["posture_score"] or 0) >= 99 and s["counts_with_issues"] == 0
    return ok, f"posture {s['posture_score']}, counts with issues {s['counts_with_issues']}"


def check_late(res, m):
    tc = timing_counts(res)
    measured = tc["on_time"] + tc["early"] + tc["late"]
    frac = tc["late"] / measured if measured else 0.0
    lag = res["summary"]["median_lag_ms"]
    want = m["half_beat_sec"] * 1000
    ok = measured > 0 and frac >= 0.6 and lag is not None and abs(lag - want) <= 0.35 * want \
        and (res["summary"]["posture_score"] or 0) >= 85
    return ok, (f"late {tc['late']}/{measured} measured counts ({frac:.0%}), median lag {lag} ms "
                f"(planted {want:.0f} ms), posture {res['summary']['posture_score']}, unavailable {tc['unavailable']}")


def check_mirrored(res, _):
    mir = res["mirror"]
    ok = mir["detected"] and (res["summary"]["posture_score"] or 0) >= 85
    note = "" if mir["detected"] else " (not detected: is the dance left-right symmetric? compare the two errors)"
    return ok, (f"detected {mir['detected']} (normal err {mir['normal_error_deg']} deg, mirrored err "
                f"{mir['mirrored_error_deg']} deg), posture {res['summary']['posture_score']}{note}")


def check_camera(res, _):
    s = res["summary"]
    ok = (s["posture_score"] or 0) >= 85 and s["counts_with_issues"] <= max(1, 0.1 * s["counts_total"])
    return ok, f"posture {s['posture_score']}, counts with issues {s['counts_with_issues']}/{s['counts_total']}"


def check_occluded(res, m):
    t0, t1 = m["occlusion_window_sec"]
    inside = [c for c in res["counts"] if c["ref_start_sec"] >= t0 and c["ref_end_sec"] <= t1]
    low = [c["count"] for c in inside if c["low_confidence"]]
    scored = [c["count"] for c in inside if c["posture"]["score"] is not None]
    ok = bool(inside) and len(low) == len(inside) and not scored
    return ok, f"counts fully inside {t0}-{t1}s: {[c['count'] for c in inside]}; low confidence: {low}; scored anyway: {scored}"


CHECKS = {"derived_late": check_late, "derived_mirrored": check_mirrored,
          "derived_camera": check_camera, "derived_occluded": check_occluded}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", required=True)
    ap.add_argument("--derived", default=str(ROOT / "tests" / "fixtures" / "private" / "derived"))
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--first-beat", type=float, required=True, help="seconds, first beat in the reference")
    ap.add_argument("--extra", help="another rehearsal pose file to report on (e.g. your elbow fixture)")
    ap.add_argument("--extra-offset", type=float, default=0.0,
                    help="music offset of the extra rehearsal (0 if it was derived from the reference recording)")
    ap.add_argument("--extra-window", nargs=2, type=float, metavar=("T0", "T1"),
                    help="seconds where you changed the extra rehearsal")
    ap.add_argument("--adapt-start", type=int)
    ap.add_argument("--adapt-end", type=int)
    args = ap.parse_args(argv)

    ref = load_json(args.reference)
    derived = Path(args.derived)
    manifest = load_json(derived / "manifest.json")
    timing = {"bpm": args.bpm, "first_beat_sec": args.first_beat, "rehearsal_offset_sec": 0.0,
              "method": "manual", "offset_method": "manual"}
    rows, report = [], {"reference": args.reference, "timing": timing, "cases": {}}

    res, sec = run_case(ref, ref, timing)
    ok, detail = check_identity(res, manifest)
    rows.append(("identity (reference vs itself)", ok, detail, sec))
    report["cases"]["identity"] = {"ok": ok, "detail": detail, "seconds": round(sec, 2)}
    identity_result = res

    for name, info in manifest["cases"].items():
        reh = load_json(derived / info["file"])
        res, sec = run_case(ref, reh, timing)
        ok, detail = CHECKS[name](res, manifest)
        rows.append((name, ok, detail, sec))
        report["cases"][name] = {"ok": ok, "detail": detail, "expected": info["expected"], "seconds": round(sec, 2),
                                 "summary": res["summary"], "mirror": res["mirror"], "warnings": res["warnings"]}

    if args.extra:
        reh = load_json(args.extra)
        res, sec = run_case(ref, reh, dict(timing, rehearsal_offset_sec=args.extra_offset))
        flagged = {c["count"]: sorted({i["joint"] for i in c["issues"] if i["type"] == "posture"})
                   for c in res["counts"] if any(i["type"] == "posture" for i in c["issues"])}
        detail = (f"posture {res['summary']['posture_score']}, timing {timing_counts(res)}; "
                  f"counts with POSTURE issues: {flagged}")
        ok = None
        if args.extra_window:
            t0, t1 = args.extra_window
            outside = [n for n in flagged if not any(c["count"] == n and c["ref_end_sec"] > t0 and c["ref_start_sec"] < t1
                                                     for c in res["counts"])]
            inside = [n for n in flagged if n not in outside]
            ok = bool(inside) and not outside
            detail += f"; inside the changed window: {inside}; outside it: {outside}"
        rows.append((f"extra: {Path(args.extra).name}", ok, detail, sec))
        report["cases"]["extra"] = {"ok": ok, "detail": detail, "seconds": round(sec, 2), "summary": res["summary"]}

    if args.adapt_start and args.adapt_end:
        try:
            prop = propose_adaptation(ref, identity_result, args.adapt_start, args.adapt_end, load_library())
            sel = prop["selected"]
            detail = (f"section features {prop['segment']['features']}; candidates "
                      f"{[c['move_id'] for c in prop['candidates']]}; selected "
                      f"{sel['move_id'] if sel else None}; continuity {sel['continuity'] if sel else prop['no_match_reason']}")
            ok = sel is not None
        except AdaptationInputError as exc:
            detail, ok = f"AdaptationInputError: {exc}", False
        rows.append((f"adaptation counts {args.adapt_start}-{args.adapt_end}", ok, detail, 0.0))
        report["cases"]["adaptation"] = {"ok": ok, "detail": detail}

    times = [r[3] for r in rows if r[3] > 0]
    report["runtime_sec"] = {"median": round(statistics.median(times), 2), "max": round(max(times), 2)}
    save_json(report, derived / "report.json")
    lines = ["| Case | Result | What the engine reported | Seconds |", "|---|---|---|---|"]
    for name, ok, detail, sec in rows:
        tag = "n/a" if ok is None else ("PASS" if ok else "CHECK")
        lines.append(f"| {name} | {tag} | {detail} | {sec:.2f} |")
    lines.append("")
    lines.append(f"Reference: {args.reference}. Timing given manually: {args.bpm} BPM, first beat {args.first_beat} s, "
                 f"offset 0 s. Derived cases are programmatic edits of ONE recording, not independent dancers.")
    (derived / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwrote {derived / 'report.json'} and {derived / 'report.md'}")
    return 0 if all(r[1] in (True, None) for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
