# TaalMel - Final demo video script

Team: Akal ke Pakode
Target duration: 2:55
Hard limit: 3:00

Live application: https://taalmel.amplify.app

## Recording responsibilities

| Member | Responsibility | Duration |
|---|---|---|
| Bhavagna | Problem statement and product demonstration | 2:05 |
| Diksha | AWS architecture and deployment | 0:35 |
| Mehak | Closing, video editing, captions and final assembly | 0:15 |

## Timeline and narration

### 0:00-0:20 - Problem statement (Bhavagna)

Show a consented dance rehearsal.

"Learning a dance for a family celebration can be difficult.
Video tutorials show us what to do, but they cannot tell us
where we are going wrong or suggest an easier step.
That's why we built TaalMel."

### 0:20-0:45 - Upload and analysis (Bhavagna)

Show the live website, upload reference and rehearsal videos,
give consent and start analysis.

"TaalMel extracts body landmarks directly in the browser,
compares the two performances and identifies differences
in movement and timing when timing information is available."

### 0:45-1:05 - Results and bilingual coaching (Bhavagna)

Show scores, skeleton comparison, flagged counts and coaching.
Switch between English and Hindi.

"Instead of just giving an overall score, TaalMel highlights
individual counts that need attention. Measurement-based tips
and Amazon Bedrock summaries guide learners in English and Hindi."

### 1:05-2:05 - Adaptive choreography (Bhavagna)

Show a difficult section, preferably counts 19-22 if reproduced
with approved demo footage. Find a simpler move, compare
the previews, accept the alternative and show practice mode.

"But feedback is only half the solution. If a movement is
too difficult, TaalMel suggests a simpler alternative from
our curated library of seven moves.

It checks the transition between movements so that the
alternative fits into the original choreography.

You can preview it, accept it or keep the original step,
and practise again against your adapted reference."

Show actual practice comparison if available.
Do not claim improvement unless measured.

### 2:05-2:40 - AWS architecture (Diksha)

Show actual deployed AWS resources and architecture.

"TaalMel runs on AWS. Amplify hosts our React frontend,
while API Gateway and Lambda handle analysis requests.
Amazon S3 stores session data privately, and DynamoDB
tracks asynchronous jobs.

Our Python analysis engine runs inside Lambda containers.
Amazon Bedrock generates coaching summaries from structured findings,
without receiving the original videos."

### 2:40-2:55 - Closing (Mehak)

Show the live application and project name.

"TaalMel makes dance practice more accessible, personalized
and flexible. Practise at your own pace, and when a step
is too difficult, let the dance adapt to you.
Built in four days on AWS."

## Before recording

- Use the latest deployed application.
- Use only footage and music cleared for public distribution.
- Do not publish private validation recordings.
- Close notifications and unnecessary browser tabs.
- Warm up the backend with one complete run.
- Hide account IDs, tokens and presigned URLs.
- Use read-only AWS console access for recording.
- Record each segment separately.
- Label shortened processing sequences as sped up.
- Clearly distinguish synthetic samples from real recordings.

## Editing and submission

- Final duration: 2:55 or less.
- Add readable captions.
- Subtitle Hindi narration in English.
- Keep audio levels consistent across speakers.
- Upload to YouTube as Unlisted or Public.
- Verify playback in a signed-out browser.
- Add the final video link to README and submission writeup.
- Obtain final approval from all three teammates.
