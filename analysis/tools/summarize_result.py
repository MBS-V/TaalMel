"""Print an analysis result JSON as a short, readable table: one line per count.

  python analysis\\tools\\summarize_result.py anshu_vs_mehak.json
"""
import json
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    r = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    s = r["summary"]
    tb = r["timing_basis"]
    print(f"Timing basis: {tb.get('method')}  (offset: {tb.get('offset_method')}, "
          f"{tb.get('rehearsal_offset_sec')} s)")
    print(f"Mirror detected: {r['mirror']['detected']}")
    print(f"Posture {s['posture_score']}  Timing {s['timing_score']}  Overall {s['overall_score']}")
    print(f"Counts: {s['counts_total']} total, {s['counts_with_issues']} with issues, "
          f"{s['counts_low_confidence']} low confidence")
    print(f"Timing: {s['timing_status_counts']}  median lag {s['median_lag_ms']} ms")
    worst = sorted(s["joint_mean_error_deg"].items(), key=lambda kv: -kv[1])[:3]
    print("Joints that differ most (mean degrees): " + ", ".join(f"{j} {e}" for j, e in worst))
    for w in r.get("warnings", []):
        print(f"Warning: {w}")
    print()
    print("count  ref time (s)   posture  timing            issues")
    for c in r["counts"]:
        if c["low_confidence"]:
            print(f"{c['count']:5d}  {c['ref_start_sec']:5.2f}-{c['ref_end_sec']:5.2f}   not visible")
            continue
        t = c["timing"]
        timing = t["status"] + (f" {t['lag_ms']:+.0f}ms" if t.get("lag_ms") is not None else "")
        issues = "; ".join(
            f"{i.get('joint', i['type'])} {i.get('direction', '')} ({i.get('diff_deg', '')} deg)".strip()
            if i["type"] == "posture" else i["type"]
            for i in c.get("issues", []))
        print(f"{c['count']:5d}  {c['ref_start_sec']:5.2f}-{c['ref_end_sec']:5.2f}   "
              f"{c['posture']['score']:6.1f}   {timing:16s}  {issues}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
