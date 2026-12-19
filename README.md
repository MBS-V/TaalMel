# TaalMel - the dance coach that adapts the dance to you

**Winter Hacks 2026 (WeMakeDevs x AWS Builder Center)** - a multilingual, adaptive dance coach for families rehearsing sangeet and wedding dances this winter.

Upload the reference dance and your rehearsal. TaalMel finds the dancer in both (in the browser), lines them up using the music, and shows **posture** and **timing** differences count by count, in **English or Hindi**. When a step is too hard, **flag the section**: TaalMel proposes a simpler move that fits the same counts, previews it side by side, and lets you accept it or keep the original, then practise against the new version.

```mermaid
flowchart LR
  B[Browser: React + MediaPipe] -- presigned POST --> S3[(S3, private, 3-day expiry)]
  B -- HTTPS + session token --> G[API Gateway] --> A[Lambda API]
  A -- async --> W[Lambda worker: Python engine]
  A <--> D[(DynamoDB)]
  W <--> S3
  W --> D
  A -- findings only --> R[Amazon Bedrock]
```

## Live application

**Try TaalMel:** https://taalmel.amplify.app

The application is hosted on AWS Amplify and connected to
the deployed AWS backend in ap-southeast-2 (Sydney).

## Implemented features

- Browser-based pose extraction using MediaPipe.
- Count-by-count movement and timing feedback.
- Mirror detection and low-confidence handling.
- English and Hindi coaching: Amazon Bedrock summary + measurement-based movement tips.
- Adaptive choreography with side-by-side previews.
- Accept or retain the original choreography.
- Practice comparison against the adapted reference.
- Responsive desktop and mobile layouts.
- Seven curated moves: six synthetic and one consented recorded move.

## Testing and validation

| Check | Result |
|---|---|
| Frontend automated tests | 30 passed |
| Python automated tests | 164 passed, 1 skipped |
| Deployed AWS smoke checks | 17/17 passed |
| Frontend production build | Successful |
| English and Hindi coaching: Amazon Bedrock summary + measurement-based movement tips | Verified on real videos |
| Mobile browser layout | Tested on a physical Android phone (Chrome); issues #11 and #12 found and fixed in PR #14, then successfully retested after deployment. |

Real-recording validation included pose detection, mirror
handling, planted timing differences, occlusion handling,
music alignment and adaptation continuity.

These are engineering validation results, not a general
real-world accuracy benchmark.

## Privacy

Pose extraction runs locally in the browser. Pose data
is uploaded for analysis. Original videos are uploaded
to private AWS storage only when music sync is enabled.

The infrastructure configures a three-day S3 expiration
policy. Bedrock receives structured findings, not videos.

## Quick start (local, no AWS)
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r backend\requirements-dev.txt; pip install -e analysis -e backend
python -m pytest analysis\tests backend\tests tests\integration -q
cd backend\src; python -m taalmel_backend.local_server        # terminal 2
cd frontend; npm install; npm run dev                          # terminal 3 -> http://localhost:5173
```
**New here? Read [`docs/START_HERE.md`](docs/START_HERE.md)** (every step, for Windows + VS Code).

## Repository
| Folder | What | Owner |
|---|---|---|
| `analysis/` | pose comparison, timing, mirror, confidence, adaptation (pure Python) | Bhavagna |
| `library/` | curated simpler moves (+ schema) | Bhavagna |
| `backend/` | API + async worker (Lambda) + local server | Diksha |
| `infra/` | AWS SAM template | Diksha |
| `frontend/` | React app, browser MediaPipe, Amplify | Mehak |
| `contracts/` | OpenAPI, JSON schemas, examples, coaching wording | all |
| `tests/` | shared fixtures, contract tests, browser E2E | all |
| `scripts/` | preflight, smoke tests, fixture generators | all |
| `docs/` | guides, deployment, testing, compliance, demo | all |

## Key documents
[START_HERE](docs/START_HERE.md) - [Architecture](docs/ARCHITECTURE.md) - [Analysis method](docs/ANALYSIS_METHOD.md) - [API](docs/API.md) - [AWS deployment](docs/AWS_DEPLOYMENT.md) - [Testing](docs/TESTING.md) - [Troubleshooting](docs/TROUBLESHOOTING.md) - [Security & privacy](docs/SECURITY_PRIVACY.md) - [Costs](docs/COST_ESTIMATE.md) - [Demo script](docs/DEMO_SCRIPT.md) - [Judging alignment](docs/JUDGING_ALIGNMENT.md) - [Hackathon compliance](docs/HACKATHON_COMPLIANCE.md) - [Decisions](docs/DECISIONS.md) - [Traceability](docs/REQUIREMENTS_TRACEABILITY.md) - [Status](PROJECT_STATUS.md) - [Test report](TEST_REPORT.md) - [AI usage](AI_USAGE.md) - [Third-party notices](THIRD_PARTY_NOTICES.md)
Teammate guides: [Bhavagna](docs/BHAVAGNA_GUIDE.md) - [Diksha](docs/DIKSHA_GUIDE.md) - [Mehak](docs/MEHAK_GUIDE.md)

## Honesty notes
- Sample data in this repo is **synthetic stick figures**, labelled as such everywhere.
- The initial codebase was generated with an AI tool during the event; see `AI_USAGE.md`.
- Scores use engineering defaults, not a validated accuracy figure; see `docs/VALIDATION_PROCEDURE.md` for the team's measured results.

MIT licence. Built by Bhavagna, Diksha and Mehak.
