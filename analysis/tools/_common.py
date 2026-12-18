"""Shared helpers for the M1 validation tools (no AWS, no network)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "src"))

from taalmel_analysis.constants import MIRROR_PAIRS  # noqa: E402


def load_json(path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(data, path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))


def copy_pose(pose: dict, transform: str) -> dict:
    """Deep-copy a pose file and label it honestly as a derived fixture."""
    out = json.loads(json.dumps(pose))
    out["source"] = "synthetic-fixture"
    meta = dict(out.get("meta") or {})
    meta.update({"derived_from": pose.get("source", "unknown"), "transform": transform,
                 "note": "Programmatically modified copy of a real recording. NOT an independent dancer."})
    out["meta"] = meta
    return out


def shift_time(pose: dict, delta: float) -> dict:
    """All movement happens `delta` seconds later. A copy of the first frame
    is kept at t=0 so the clip still starts at 0 (the dancer 'waits')."""
    out = copy_pose(pose, f"time_shift_{delta:+.3f}s")
    frames = out["frames"]
    for fr in frames:
        fr["t"] = round(fr["t"] + delta, 4)
    if delta > 0:
        frames.insert(0, {"t": 0.0, "landmarks": json.loads(json.dumps(frames[0]["landmarks"]))})
    else:
        out["frames"] = [f for f in frames if f["t"] >= 0]
    return out


def mirror_pose(pose: dict) -> dict:
    """What a learner facing the screen and copying it like a mirror produces."""
    out = copy_pose(pose, "mirror_left_right")
    for fr in out["frames"]:
        lms = fr["landmarks"]
        if not lms:
            continue
        for lm in lms:
            if lm is not None:
                lm[0] = round(1.0 - lm[0], 5)
        for a, b in MIRROR_PAIRS:
            lms[a], lms[b] = lms[b], lms[a]
    return out


def camera_pose(pose: dict, scale: float = 0.8, dx: float = 0.05, dy: float = 0.03,
                noise: float = 0.002, seed: int = 0) -> dict:
    """Same dance filmed from further away / off-centre, with landmark jitter."""
    import numpy as np

    rng = np.random.default_rng(seed)
    out = copy_pose(pose, f"camera_scale{scale}_shift({dx},{dy})_noise{noise}")
    for fr in out["frames"]:
        for lm in fr["landmarks"] or []:
            if lm is not None:
                lm[0] = round(0.5 + (lm[0] - 0.5) * scale + dx + float(rng.normal(0, noise)), 5)
                lm[1] = round(0.5 + (lm[1] - 0.5) * scale + dy + float(rng.normal(0, noise)), 5)
    return out


def occlude_pose(pose: dict, t0: float, t1: float, landmarks: list[int], visibility: float = 0.05) -> dict:
    """Hide some landmarks (e.g. legs) between t0 and t1."""
    out = copy_pose(pose, f"occlude_{landmarks}_{t0:.2f}-{t1:.2f}s")
    for fr in out["frames"]:
        if t0 <= fr["t"] < t1:
            for i in landmarks:
                lm = (fr["landmarks"] or [None] * 33)[i]
                if lm is not None:
                    lm[3] = visibility
    return out
