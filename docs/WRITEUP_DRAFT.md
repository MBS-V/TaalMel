# TaalMel - Hackathon writeup

## Problem
Winter is wedding season. Families learn sangeet choreography from videos, with no one to say which arm is wrong, who is half a beat late, or what to do when a step is simply too hard.

## Who it's for
Families and friends rehearsing a wedding or sangeet dance, especially beginners and older relatives.

## What TaalMel does
Upload the reference dance and your rehearsal. TaalMel finds the dancer in both (in the browser), lines them up using the music, and shows posture and timing differences **count by count**, in English or Hindi. It handles learners who copy the video like a mirror, and it says "not visible" instead of inventing a score.
**The dance adapts to you:** flag a hard section and TaalMel suggests a simpler move from a curated library. The move fits the same counts and joins smoothly to the steps around it. You preview both side by side, accept or keep the original, and practise against the new version.

## How it's built
- Browser: React + Vite, MediaPipe Pose Landmarker (33 landmarks, ~15 fps).
- Analysis (Python): hip/torso normalisation, joint angles, mirror check, banded DTW for posture, separate speed-profile timing on original timestamps, confidence rule, deterministic adaptation with time-warp fitting. See `docs/ANALYSIS_METHOD.md`.
- Validation: Real-recording validation achieved pose detection in 481/482,
604/611 and 504/505 frames across three recordings.
Tested trimmed-copy audio offsets were recovered within 9 ms.
In each of the three recordings, all 9 deliberately occluded counts were excluded from scoring.
Mismatched songs were correctly rejected in both tested cases.
Planted half-beat delays were measured within 2-5 ms of the
planted value on three dancers. Mirrored copies were detected
in all three, and the recorded library move was selected for
hard sections of three different people.
The engine also refused an unsuitable floor-work adaptation
when no candidate satisfied the continuity threshold.

Automated verification: 30 frontend tests and 164 Python tests passed (one Python test skipped). All 17 deployed AWS smoke checks passed.
English and Hindi coaching, combining Amazon Bedrock summaries with measurement-based movement tips, was verified on real videos
through the deployed Amplify application.

Tested on a physical Android phone (Chrome); issues #11 and #12 found and fixed in PR #14, then successfully retested after deployment.

## Analysis and adaptation

TaalMel's analysis is deterministic Python: no model is trained, and the same inputs always give the same result. The only learned component is the pre-trained MediaPipe pose model in the browser.

**From video to comparable poses.** MediaPipe returns 33 landmarks per frame (about 15 fps). Each pose is centred on the hips and scaled by torso length, so dancer size and distance from the camera matter less. TaalMel then computes 10 joint angles (shoulders, elbows, hips, knees, ankles). A landmark counts as visible at MediaPipe visibility 0.5 or above.

**Counts come from the music.** Beats are found in the reference audio with librosa. The rehearsal is lined up by cross-correlating the two soundtracks, which also gives the start offset between the two recordings. If the songs do not match, timing is reported as unavailable rather than guessed. The user can also enter BPM, first beat and offset by hand; with no beat information at all, counts fall back to 1-second segments and the app says so.

**Posture and timing are measured separately**, so one cannot hide the other:
- *Posture:* dynamic time warping (DTW) aligns the two dances, but only within half a beat, so a late step is not "fixed" by the alignment. A joint is flagged when its mean error in a count is at least 25° (35° for ankles). Posture score = 100 × max(0, 1 − mean error / 60°).
- *Timing:* measured on the original timestamps by correlating wrist and ankle speed around each count (±0.75 beat search, 2-beat context). A step within 0.15 of a beat is on time; weak or ambiguous correlations are reported as unavailable.
- *Overall:* 0.7 × posture + 0.3 × timing, only when both are available.

**Honest edge cases.** If fewer than 60% of the required joints are visible in a count, it is marked "not visible" and gets no score. Mirror detection compares the dancer with a left-right flipped copy; a mirrored match must be clearly better (ratio 0.8 and at least 2°) before TaalMel treats the learner as copying like a mirror.

**The dance adapts.** For a flagged section, TaalMel describes it (difficulty, turns, arm and leg speed), keeps library moves with the same number of counts, lower difficulty and no turn, and ranks them by how closely their start and end poses match the surrounding dance. The chosen move is time-warped onto the section's beats and previewed side by side. If every candidate would start or end more than 45° away from the surrounding poses, no move is offered, because the switch would look abrupt. Timing problems never block a suggestion; they add a warning instead.

**Move library.** 7 moves: 6 synthetic stick-figure moves and 1 move cut from a real, consented recording (counts 34-37, "Open-arm sway"). Library tools (`library/tools/list_counts.py`, `cut_move_from_pose.py`) let the team add more recorded moves with consent recorded in each file.

**How we validated it.** We planted known changes into real pose data (half a beat late, mirrored, camera moved and jittered, body parts hidden) and checked that TaalMel reports exactly that change. Results across three real recordings are listed under "How it's built" above; full tables, including the second dancer performing the same routine, are in `analysis/HANDOFF.md`.

## Where AWS fits
| Service | Role |
|---|---|
| Amazon S3 | private uploads via presigned POST, results; auto-delete after 3 days |
| Amazon API Gateway (HTTP API) | HTTPS API with CORS and throttling |
| AWS Lambda (container images) | API + asynchronous analysis worker running our Python engine |
| Amazon DynamoDB | sessions, job status, coaching cache |
| Amazon Bedrock (Amazon Nova Lite: `apac.amazon.nova-lite-v1:0`) | generates bilingual coaching summaries from structured findings; count-by-count movement tips are measurement-based; never receives video |
| AWS SAM | infrastructure as code (`infra/template.yaml`) |
| AWS Amplify Hosting | frontend hosting with CI from GitHub |
| Amazon CloudWatch | logs (7-day retention) |
Cost during the hackathon: AWS Cost Explorer reported a net
cost of $0.00 for 17-19 December 2026, checked at 11:17 PM IST
on 19 December. This figure is provisional due to possible
billing delays.

## Backend and AWS infrastructure

TaalMel uses a serverless architecture deployed in the AWS
Sydney region (ap-southeast-2).

- Amazon API Gateway provides HTTPS endpoints with CORS and request throttling.
- AWS Lambda uses separate containerized API and asynchronous analysis worker functions.
- Amazon S3 provides private storage with presigned uploads, encryption and a three-day expiration policy.
- Amazon DynamoDB stores sessions, job status and coaching cache.
- Amazon Bedrock uses Amazon Nova Lite (`apac.amazon.nova-lite-v1:0`) for English and Hindi coaching summaries and adaptation explanations.
- Detailed movement corrections are generated deterministically from measured findings.
- Bedrock never receives original videos or pose coordinates.
- AWS SAM and Docker provide reproducible infrastructure and container deployments.
- Amazon CloudWatch provides monitoring and diagnostic logs with seven-day retention.

### Implementation and debugging

Resolved regional S3 upload errors, browser CORS failures,
inconsistent coaching score rounding, inaccurate AI-generated
movement corrections and malformed Bedrock JSON responses.
Added regression tests and preserved template-based fallback
for unavailable or invalid AI responses.

### Backend verification

- 164 Python tests passed, with one skipped.
- All 17 deployed AWS smoke checks passed.
- English and Hindi Bedrock coaching returned successfully without fallback in the final synthetic-fixture smoke test.
- Session authentication and cross-session file isolation were verified.
- The frontend is connected to the deployed AWS backend through Amplify.

## Limitations (honest)
2D angles from one camera; one dancer per clip; thresholds are engineering defaults, not tuned on real data, not a validated accuracy figure; Tamil and other languages are not yet reviewed; the movement library is small (7 moves, including 1 consented recorded move and 6 synthetic moves).

## Live application

https://taalmel.amplify.app

The frontend is deployed through AWS Amplify and connected
to the AWS backend in Sydney (ap-southeast-2).

## Privacy

Pose extraction runs in the browser. Pose data is uploaded
for analysis, while original videos are uploaded only when
music sync is enabled. S3 has a configured three-day
expiration policy. Bedrock receives structured findings,
not original videos.

## Additional validation limitations

Cross-dancer posture comparisons are sensitive to camera
position and individual movement style. Timing validation
between independently recorded performances remains limited.
The reported measurements do not establish general accuracy.

## Future work
More recorded moves (with consent), more reviewed languages, group rehearsals, voice coaching.

## Team
Mallipeddi Bhavagna Sai (analysis, adaptation, move library, technical evidence) - Diksha Agrawal (AWS, backend, Bedrock) - Mehak Chawla (frontend, wording, UX, video editing).

## AI tools used
**All project work happened during the event, 17-20 December 2026.** The repository, code and assets were created after 08:00 IST on 17 December; before that, the team only discussed the idea and wrote a plan.

- **Claude (Anthropic, claude.ai), used by Bhavagna.** 17 Dec: generated the initial codebase from the team's plan. 18-19 Dec: helped write the validation and library tools and the adaptation warnings, planned the real-recording tests, reviewed pull requests, and helped write up the bugs found in testing (#6 Bedrock fallback on real videos, #11 phone analysis breaking when leaving the app, #12 videos cleared after Cancel); all three were fixed by the team. 20 Dec: drafting help for the "Analysis and adaptation" section.
- **ChatGPT (OpenAI), used by Mehak** (17-19 Dec): frontend development, debugging, localization, responsive design, regression testing, deployment guidance and submission documentation.
- **ChatGPT (OpenAI), used by Diksha** (17-19 Dec; 15-16 Dec planning discussion only): backend debugging, AWS SAM deployment, S3 and CORS fixes, Bedrock integration, coaching validation, regression tests and GitHub workflows.

Every result in this writeup was run and checked by the team on our own machines, phones and the live AWS deployment.

At runtime, TaalMel uses Amazon Bedrock for bilingual coaching summaries and MediaPipe Pose Landmarker for browser-based pose extraction. Count-by-count movement tips are measurement-based.

See AI_USAGE.md for the detailed disclosure.
