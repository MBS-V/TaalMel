# AI usage disclosure

The Winter Hacks rules allow AI coding tools and require the team to **list the ones used in the writeup**. This file is the honest record. Keep it up to date; do not remove entries.

**Timeline:** The project repository, code and project assets were created after 08:00 IST on 17 December 2026. Pre-event activities were limited to planning discussions and planning documents; no project code was written before the event.

## A. AI tools used to BUILD TaalMel (development)
| Tool | Who used it | When | What it did | Parts substantially AI-generated |
|---|---|---|---|---|
| Claude (Anthropic), in the claude.ai app (Claude Opus 5.5) | Bhavagna (prompted on behalf of the team) | 17 Dec 2026, after the 08:00 IST start | Generated the **initial codebase** from the team's own planning documents (concept brief, final workload PDF) and the official rules: analysis engine, synthetic fixtures and move library, backend, SAM template, Dockerfile, React frontend, tests, scripts and all documentation. It ran the tests it could in its sandbox (see TEST_REPORT.md) | Essentially all files in the initial commit |
| Claude (Anthropic) | Bhavagna | 13-16 Dec 2026 (pre-event planning only) | Planning discussions, idea brainstorming, planning documents and workload distribution only; no project code | none in the repo |
| ChatGPT (OpenAI) | Mehak | 17-19 Dec 2026 | Assisted frontend development, debugging, Hindi localization integration, responsive design, MediaPipe reliability, regression tests, GitHub workflows, Amplify deployment and submission documentation | Frontend modifications, tests and documentation |
| Claude (Anthropic), claude.ai app | Bhavagna | 18-19 Dec 2026 | Helped write the validation tools (analysis/tools: _common.py, make_derived_fixtures.py, run_validation.py, audio_check.py, summarize_result.py), the adaptation warnings in adapt.py, the library tools (list_counts.py, cut_move_from_pose.py), the coaching text for the real move, HANDOFF.md evidence text, test plans and PR reviews. All results were run and checked by Bhavagna on her own laptop and real recordings | analysis/tools/*, library/tools/*, warning logic in adapt.py, parts of analysis/HANDOFF.md |
| ChatGPT (OpenAI) | Diksha | 15-16 Dec 2026: planning only; 17-19 Dec 2026: backend work | Pre-event planning discussions only, no code; during the event: backend debugging, AWS SAM deployment, S3 and CORS fixes, Bedrock integration, coaching validation, regression tests and GitHub workflows | Backend and infrastructure assistance; exact AI-generated files not separately specified |

**Human responsibility:** each teammate has reviewed, run, tested and modified the code in their area, and can explain it:
- [x] Bhavagna - `analysis/`, `library/`
- [x] Diksha - `backend/`, `infra/`
- [x] Mehak - `frontend/`, `contracts/coaching/`
Record significant human changes in the git history (commit messages) and summarise them in the writeup.

## B. AI services INSIDE the product (runtime)
| Service | Role | Data it receives |
|---|---|---|
| Amazon Bedrock (Amazon Nova Lite: `apac.amazon.nova-lite-v1:0`) | generates English and Hindi coaching summaries and rephrases the adaptation summary; count-by-count movement tips are measurement-based | structured findings only (count numbers, joint names, directions, lag in ms). No video, images or pose coordinates |
| MediaPipe Pose Landmarker (Google, open-source model) | finds 33 body landmarks in each video frame, in the browser | the video frames, on the user's device |

Bedrock output is validated and labelled in the UI ("Amazon Bedrock summary with measurement-based movement guidance" vs "Standard tips..."). Template text is never presented as AI-generated, and AI text is never presented as human-written.
