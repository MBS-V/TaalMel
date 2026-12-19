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
| All Python suites | local laptop | 157 passed at `2976773`; library branch: 158 passed in 24.11s (Windows: use `-p no:cacheprovider` to avoid the cache WinError 5 warning) |
| Real recording -> pose extraction | local laptop | 482 frames at 15 fps (last frame 32.07 s), person found in 481/482 (`python-mediapipe`); private local validation recording only |
| Real recording vs. elbow-modified copy (frames 83-165) | local | NOT RUN; no result claimed. |
| Derived variants of the real recording (late / mirrored / camera / occluded) | local | PASS: identity (posture 100.0); late (64/64 measured counts late, median lag 249 ms); mirrored (detected, normal error 19.7°, mirrored error 0.1°); camera (posture 97.3, 0/65 counts with issues); occluded (counts 31-39, fully inside 14.43-19.24 s: all 9 low confidence, 0 scored anyway). |
| Music path on the real recording (beats; offset of a trimmed copy) | local | PASS: 123 BPM, 64 beats, first beat 0.14 s; trimmed-copy offset -1.509 s (9 ms error, confidence 0.91); audio timing analysis: 63 counts, 60 on-time and 3 unavailable; timing score 97.6, posture score 97.9. |
| Adaptation on a section of the real recording | local | Before the real move existed (counts 9-12): selected `hip_bounce_hands`; continuity 16.2° / 30.2° (max 45°). With the real move in the library (counts 13-16, difficulty ≈ 3): selected `anshu_open_arm_sway`; continuity 12.6° / 28.5°. |
| Second dancer, same choreography (recreating the reference routine) | local | Posture 63.4 with the alignment found by eye and by an offset scan (0.732 s); the offset scan showed no better alignment (posture 53-65 across ±7.8 s). Five counts spot-checked against the two videos: TaalMel's flagged counts matched visible arm differences (larger/higher arm movements), and the count it passed (37) was visibly similar. Timing for this pair is **inconclusive**: the second clip is an Instagram reel whose music was added by the app, not recorded live. |
| Two more consented dancers, different dances (A: 41 s outdoors at night, small in frame; B: 34 s indoors, floor work, a person walking behind) | local | Pose detection: A 604/611 frames (98.9%), B 504/505 (99.8%); B showed no switch to the background person. Music: A 92.3 BPM, B 117.5 BPM; trimmed-copy offset recovered within 9 ms on both. Planted cases (late / mirrored / camera / occluded): 5/5 PASS for each dancer (late measured 327 ms vs 325 ms planted for A, 260 ms vs 255 ms for B). |
| Different dances compared (sanity check) | local | Reference vs A and vs B: automatic music sync correctly refused the mismatched songs (timing shown as unavailable, not guessed); posture 55.6 (A) and 50.2 (B), against 63.4 for the same-routine second dancer. |
| Adaptation on the new dancers | local | A counts 26-29 (turn, fast arms): selected the real move `anshu_open_arm_sway`, continuity 15.5° / 19.0°. B counts 57-60: selected `side_step_clap`, continuity 29.2° / 27.7°. B floor work (counts 26-29): no alternative offered, because every candidate's start pose differed by more than 45° (closest 56.8°), so a switch would look abrupt. |
| Real library move on the second dancer's hardest section (counts 19-22: turn, fast arms and feet) | local | Selected `anshu_open_arm_sway` (difficulty 1, no turn) over the synthetic moves; continuity 19.6° / 11.0° (max 45°); no warnings. |
| Real + stub path through `run_analysis_job` with `LocalStorage` | local | passed (stub: `is_stub` true, 8 counts, STUB warning) |
| Docker image build + imports (numpy/scipy/librosa/soundfile/imageio_ffmpeg) | local Docker | build OK, `Lambda imports OK` |
| Derived validation-case runtime | local |median 0.08 s / max 0.09 s for five validation cases (identity plus four derived cases); adaptation reported separately. |
| Deployed Lambda run (M2) | AWS ap-southeast-2 | PASS: 17/17 cloud smoke checks (analysis, adaptation, practice, session isolation, EN/HI Bedrock coaching with source=bedrock, no fallback). Health: mode=aws, analysis_impl=real, coach_provider=bedrock. Worker REPORT: duration 1065.42 ms (billed 1257 ms), max memory 122 MB of 2048 MB, init 191.39 ms. Deployed commit 28db580. |
| Live site (Amplify) | https://taalmel.amplify.app | Deployed from MBS-V/TaalMel main; API Gateway and S3 CORS preflights pass (204 / 200). Sample end-to-end flow tested by M3. Real-video end-to-end test with the real library move: PASS (19 Dec): reference + same-routine rehearsal uploaded on the live site; posture 64 / timing 26 / overall 53 (matches the local run); English and Hindi UI; counts 19-22 flagged -> real move anshu_open_arm_sway suggested with side-by-side preview; keep original and use simpler move both work; practice screen opens. Coaching summary first fell back to templates on real videos (issue #6); after fixes #8/#9 a fresh analysis shows Amazon Bedrock summaries in English and Hindi. |

## 4. Known limitations (please keep these in the writeup)
1. **Validation is on one real recording plus programmatic edits of it, and one second dancer performing the same routine.** The second-dancer comparison was spot-checked on 5 counts only, with different cameras and locations. These results do not establish general real-world accuracy.
2. Thresholds (`constants.py`) are engineering defaults, not tuned on real data. They were deliberately **not** tuned on a single recording, to avoid overfitting.
3. 2D image-plane angles; one dancer per clip; movement towards/away from the camera is under-measured.
4. Without beat info, counts are 1-second segments and timing is unavailable (by design).
5. Mirror detection can fail on left-right symmetric dances (both comparisons look the same). That is harmless: the scores stay correct.
6. Music sync is tested on real music with a trimmed copy of the same recording. The one two-recording pair available is inconclusive because the second clip's music was added by Instagram; two live phone recordings of the same song remain untested.
7. The move library has 6 synthetic moves and 1 real move (`anshu_open_arm_sway`, counts 34-37 of a consented recording, cut with `library/tools/cut_move_from_pose.py`).
8. Cross-dancer posture scores are sensitive to camera position and personal style (arm size and height); a lower score between two people does not by itself mean a mistake. The overall posture score separates a same-routine second dancer (63.4) only modestly from different dances (50.2-55.6), so the per-count flags are more informative than the single number.
9. Floor work and very different body positions get no alternative move: the continuity check refuses joins above 45°, by design.

## 5. What I need from M2
- Run `python scripts/smoke_test_api.py --base-url <ApiUrl>` after deploying and send me the output (it uses the real engine on the sample poses).
- Paste one CloudWatch `REPORT` line from the worker (duration + max memory) for the validation table.
- M3: `adaptation.warnings` is shown in the UI (PR #2). The warning strings are English only for now; Hindi mapping is a follow-up.

## 5a. Tools added for evidence (no AWS code)
- `library/tools/list_counts.py`: each count's time, movement level and visibility, to choose calm sections.
- `library/tools/cut_move_from_pose.py`: cut N counts of a consented pose file into a library move (beats, entry/exit angles, consent in provenance).
- `analysis/tools/summarize_result.py`: one readable line per count from an analysis result JSON.

## 6. Recording, consent and demo-media restrictions

- Dance_Sample_Bollywood_Anshu.mp4 was used for local pose extraction, audio synchronisation and validation only.
- The person appearing in this recording has consented to all intended project uses.
- The recording's music is not cleared for public distribution. Do not use this video or its audio in the public hackathon demo or publicly distribute it.
- The recording and its derived pose/report files are private local evidence and must remain out of Git.
- Use a separately recorded or appropriately licensed music track for the public demo, and retain its licence/source evidence.
