# TaalMel - writeup draft
> DRAFT. Replace every `[[...]]` with verified facts. Delete any sentence that is not true of the final build.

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
Bhavagna (analysis, adaptation, library, technical evidence) - Diksha (AWS, backend, Bedrock) - Mehak (frontend, wording, UX, video).

## AI tools used
Claude (Anthropic, claude.ai) was used by Bhavagna for
planning, initial codebase generation, validation tools,
adaptation warnings, library tools, documentation and PR reviews.

ChatGPT (OpenAI) was used by Mehak for frontend development,
debugging, localization, responsive design, regression testing,
deployment guidance and submission documentation.

ChatGPT (OpenAI) was also used by Diksha for project planning,
backend debugging, AWS SAM deployment, S3 and CORS fixes,
Bedrock integration, coaching validation, regression tests
and GitHub workflows.

At runtime, TaalMel uses Amazon Bedrock for bilingual coaching
summaries and MediaPipe Pose Landmarker for browser-based pose
extraction. Count-by-count movement tips are measurement-based.

See AI_USAGE.md for the detailed disclosure.
