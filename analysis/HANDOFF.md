# M1 analysis module: handoff to M2 (Diksha)

**From:** Bhavagna (M1) - **To:** Diksha (M2) - **Date:** Fri 18 Dec 2026, 16:00 IST
**Commit:** pending final M1 commit

## 1. What you call (nothing else is needed)
The backend already calls the engine in `backend/src/taalmel_backend/services/runner.py` (`run_analysis_job`). No backend code change is required for this handoff.

| Function | Module | Input | Output | Raises |
|---|---|---|---|---|
| `analyze(reference, rehearsal, timing=None, params=None, job_id=None, session_id=None, kind="analyze", is_sample_data=False)` | `taalmel_analysis.compare` | two pose dicts (`taalmel.pose.v1`), optional timing dict | `taalmel.analysis.v1` dict | `PoseFormatError` (bad pose file), `ValueError` (shoulders + hips never visible). The runner maps these to `pose_format_error` / `analysis_input_error` |
| `propose_adaptation(reference, analysis, start_count, end_count, moves, max_difficulty=None)` | `taalmel_analysis.adapt` | reference pose dict, the analysis result, 1-based inclusive counts, `load_library()` | `taalmel.adaptation.v1` dict (`selected` may be null, with `no_match_reason`); now also has `warnings: []` | `AdaptationInputError` (bad count range or section outside the clip) |
| `splice_reference(reference, adaptation, moves)` | `taalmel_analysis.adapt` | reference + accepted adaptation | new pose dict (`source: spliced-reference`); the original is never modified | `AdaptationInputError` |
| `load_library(dir=None)` | `taalmel_analysis.library` | uses `$TAALMEL_LIBRARY_DIR` or `library/moves` | list of moves | `LibraryError` |
| stub `analyze(...)` | `taalmel_analysis.stub` | same signature | fake result with `is_stub: true`, `is_sample_data: true` and a STUB warning | never |

Choose the engine with `TAALMEL_ANALYSIS_IMPL=real|stub` (default `real`). **Never demo the stub.**

### Timing dict (all optional; seconds)
`{"beat_times_sec": [...], "bpm": 100, "first_beat_sec": 1.0, "rehearsal_offset_sec": 0.4, "method": "audio"|"manual", "offset_method": "audio"|"manual"}`
| You pass | Counts are | Timing scores |
|---|---|---|
| beat_times (audio) + offset | musical beats | yes |
| bpm + first beat + offset | musical beats | yes |
| bpm + first beat, **no offset** | musical beats | **no**: posture lined up by movement, timing "unavailable", warning added |
| nothing / invalid BPM | **1-second segments** | no, plus a warning (adaptation proposals also warn) |
The engine never invents beats or an offset.

### Output fields M2/M3 rely on
`summary.{posture_score, timing_score, overall_score}` (0-100 or null) - `counts[].{count, ref_start_sec, rehearsal_start_sec, low_confidence, posture.score, timing.status, timing.lag_ms, issues[]}` - `mirror.detected` - `timing_basis.{method, timing_available, reason, beat_times_sec}` - `warnings[]` - `is_stub` (stub only). Full schema: `contracts/schemas/analysis.schema.json`.

## 2. Dependencies
`analysis/requirements.txt`: numpy 2.2.6, scipy 1.15.3, librosa 0.10.2.post1, imageio-ffmpeg 0.6.0 (bundles FFmpeg). Optional extraction only: `requirements-extract.txt` (mediapipe 1.4.0).
Python 3.11 and 3.12 are both tested. The Lambda image (python:3.12) sets `NUMBA_CACHE_DIR=/tmp/numba_cache`, which librosa's numba needs.

## 3. Evidence (each row says WHERE it ran)
| Check | Where | Result |
|---|---|---|
| Unit + behaviour tests (`analysis/tests`) | local laptop | 69 passed in 7.29s |
| All Python suites | local laptop | 156 passed (Windows: use `-p no:cacheprovider` to avoid the cache WinError 5 warning) |
| Real recording -> pose extraction | local laptop | 250 frames, person found in 250/250 (`python-mediapipe`); private local validation recording only |
| Real recording vs. elbow-modified copy (frames 83-165) | local | NOT RUN; no result claimed. |
| Derived variants of the real recording (late / mirrored / camera / occluded) | local | PASS: identity (posture 100.0); late (64/64 measured counts late, median lag 249 ms); mirrored (detected, normal error 19.7°, mirrored error 0.1°); camera (posture 97.3, 0/65 counts with issues); occluded (10 low-confidence counts excluded from scoring). |
| Music path on the real recording (beats; offset of a trimmed copy) | local | PASS: 123 BPM, 64 beats, first beat 0.14 s; trimmed-copy offset -1.509 s (9 ms error, confidence 0.91); audio timing analysis: 63 counts, 60 on-time and 3 unavailable; timing score 97.6, posture score 97.9. |
| Adaptation on a section of the real recording | local | PASS: selected `hip_bounce_hands`; continuity entry 16.2°, exit 30.2°, maximum allowed 45°. |
| Real + stub path through `run_analysis_job` with `LocalStorage` | local | passed (stub: `is_stub` true, 8 counts, STUB warning) |
| Docker image build + imports (numpy/scipy/librosa/soundfile/imageio_ffmpeg) | local Docker | build OK, `Lambda imports OK` |
| Derived validation-case runtime | local |median 0.08 s / max 0.09 s for five validation cases (identity plus four derived cases); adaptation reported separately. |
| **Deployed Lambda run** | **AWS** | **not done yet (M2)** |

## 4. Known limitations (please keep these in the writeup)
1. **Validation is on ONE real recording plus programmatic edits of it.** No independent second dancer has been evaluated. These results do not establish general real-world accuracy.
2. Thresholds (`constants.py`) are engineering defaults, not tuned on real data. They were deliberately **not** tuned on a single recording, to avoid overfitting.
3. 2D image-plane angles; one dancer per clip; movement towards/away from the camera is under-measured.
4. Without beat info, counts are 1-second segments and timing is unavailable (by design).
5. Mirror detection can fail on left-right symmetric dances (both comparisons look the same). That is harmless: the scores stay correct.
6. Music sync is tested on real music only with a trimmed copy of the same recording. Two separate phone recordings of the same song are untested.
7. The move library has 6 synthetic moves. No team-recorded moves have been added to the library yet.

## 5. What I need from M2
- Run `python scripts/smoke_test_api.py --base-url <ApiUrl>` after deploying and send me the output (it uses the real engine on the sample poses).
- Paste one CloudWatch `REPORT` line from the worker (duration + max memory) for the validation table.
- Optional for M3: show `adaptation.warnings` in the UI if it is non-empty.

## 6. Recording, consent and demo-media restrictions

- Dance_Sample_Bollywood_Anshu.mp4 was used for local pose extraction, audio synchronisation and validation only.
- The person appearing in this recording has consented to all intended project uses.
- The recording's music is not cleared for public distribution. Do not use this video or its audio in the public hackathon demo or publicly distribute it.
- The recording and its derived pose/report files are private local evidence and must remain out of Git.
- Use a separately recorded or appropriately licensed music track for the public demo, and retain its licence/source evidence.
