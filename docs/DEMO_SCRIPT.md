# TaalMel - Final demo video script

Team: Akal ke Pakode
Final duration: 2:52 (hard limit 3:00)

Live application: https://taalmel.amplify.app

## Recording responsibilities

| Member | Responsibility |
|---|---|
| Mallipeddi Bhavagna Sai | Problem, product demonstration and test results (0:03-2:16) |
| Diksha Agrawal | AWS architecture and console tour (2:16-2:44) |
| Mehak Chawla | Closing, music, captions, editing and upload (2:44-2:52) |

Chapter slides were made in Canva; voices continue over them.

## Timeline and narration

| Time | On screen | Narration | Who |
|---|---|---|---|
| 0:00-0:03 | Slide 1: title | Music only | - |
| 0:03-0:11 | Slide 2: problem | "It's wedding season, and for many of us that means weeks of practising a sangeet dance alone, from a phone video." | Bhavagna |
| 0:11-0:20 | Consented dancer clip, original music muted | "Tutorials show the steps but can't see you, can't tell you which count is off, and can't offer an easier move. So we built TaalMel." | Bhavagna |
| 0:20-0:29 | Slide 3: who it's for | "TaalMel is for families preparing for a sangeet, beginners learning from a choreographer's video, and Hindi-first learners, with just a phone camera." | Bhavagna |
| 0:29-0:41 | Slide 4: how it works | "You upload two videos: the dance you're learning and your rehearsal. Your browser tracks 33 body points, the music splits the dance into beat counts, and AWS compares the two, count by count." | Bhavagna |
| 0:41-0:52 | Live app (laptop): upload, consent, start | "On the live app, I pick the reference and my rehearsal, give consent, and start the analysis." | Bhavagna |
| 0:52-1:06 | Slide 5: feedback | "You get two separate scores. Posture compares your joint angles count by count. Timing shows whether you're early or late, in fractions of a beat. Hidden body parts are marked 'not visible', never guessed." | Bhavagna |
| 1:06-1:20 | Live app (laptop): scores, count grid, a coaching tip, switch to Hindi | "Counts in red need work. Click one, and both videos jump to that moment, with a tip on what to fix. And with one click, the Amazon Bedrock summary switches to Hindi." | Bhavagna |
| 1:20-1:24 | Live app (phone): results | "And it works on a phone too, right in the browser." | Bhavagna |
| 1:24-1:38 | Slide 6: adaptation | "But what if a move is just too hard? Flag it, and TaalMel finds a simpler move with the same number of counts and no turns, checks that it flows into your next steps, and lets you choose." | Bhavagna |
| 1:38-2:04 | Live app (laptop): flag counts 19-22, simpler move, side-by-side preview, other options, use it, practice screen | "I'll flag counts nineteen to twenty-two. TaalMel suggests an open-arm sway. Here it is side by side with the original, and here are the other options it considered. I'll use the simpler move, and now I can practise against my adapted dance." | Bhavagna |
| 2:04-2:16 | Slide 7: tested on real dancers | "We tested TaalMel on three real, consented dance recordings. Planted mistakes like late steps and mirrored moves were caught every time, and the music lined up to within nine milliseconds." | Bhavagna |
| 2:16-2:20 | Slide 8: built on AWS | "Here's where AWS fits." | Diksha |
| 2:20-2:44 | AWS console: S3 bucket and 3-day rule, DynamoDB job, CloudWatch log, Bedrock model, SAM template | "The app is hosted on Amplify. Videos go to a private S3 bucket and are deleted after three days. API Gateway starts a job tracked in DynamoDB, a Lambda container runs our analysis, and Bedrock writes the coaching. It's all one SAM template, with nothing running when idle." | Diksha |
| 2:44-2:52 | Slide 9: team, links, music credit | "TaalMel: know what to fix, and dance at your own level. Thanks for watching!" | Mehak |

## Rules followed

- Only footage and music cleared for public use; original songs in dance clips muted.
- Dancers shown agreed to appear in the public video.
- No account IDs, keys or presigned URLs on screen.
- Shortened processing waits are labelled "sped up".
- No claim is made that practice improved a score; that was not measured.
- Uploaded to YouTube (unlisted) and checked in a signed-out browser.
