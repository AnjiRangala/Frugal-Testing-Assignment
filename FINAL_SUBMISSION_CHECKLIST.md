# Final Submission Checklist

**Candidate:** Rangala Anji<br>
**Roll number:** 23BQ1A05J4<br>
**Branch:** CSE<br>
**GitHub username:** AnjiRangala

## Readiness Status

| Project | Source copied | Submission-copy tests | Evidence | Documentation | Workflow video link |
| --- | --- | --- | --- | --- | --- |
| Q1 UI Automation | Yes | 2 passed, 0 failed (10.44 s) | Logs, summary, before/after screenshots, Playwright trace | Complete | Candidate link supplied; Q1 viewer fetched a sign-in page, public access unverified |
| Q2 API Automation | Yes | 9 passed, 0 failed (0.36 s) | Log and summary; replay returned 401 in 3.143 ms | Complete | Candidate link supplied; Drive viewer metadata returned, playback/public access unverified |
| Q3 Shadow DOM | Yes | 3 passed, 0 failed (4.32 s) | Log, summary, screenshot, three Playwright traces | Complete | Candidate link supplied; Drive viewer metadata returned, playback/public access unverified |

## Recording and Drive Status

| Project | Workflow video recorded | Google Drive upload | Sharing permission |
| --- | --- | --- | --- |
| Q1 UI Automation | Candidate supplied a URL; video content not reviewed | Not uploaded by this agent; candidate-provided URL is unverified as an upload record | Not verified; anonymous fetch reached a sign-in page |
| Q2 API Automation | Candidate supplied a URL; Drive metadata identified an MP4 title | Not uploaded by this agent; candidate-provided URL is unverified as an upload record | Not verified; metadata fetch does not prove playback access |
| Q3 Shadow DOM | Candidate supplied a URL; Drive metadata identified an MP4 title | Not uploaded by this agent; candidate-provided URL is unverified as an upload record | Not verified; metadata fetch does not prove playback access |

## Repository Checks

- [x] Required Q1/Q2/Q3 folder layout created with hyphenated directory names.
- [x] Original `C:\ft\Q1_UI_Automation`, `Q2_API_Automation`, and `Q3_Shadow_DOM` folders preserved unchanged by the copy operation.
- [x] `.gitignore` excludes virtual environments, caches, local environment files, private-key files, and build artifacts while keeping reports/screenshots/traces.
- [x] All three suites executed against the copied source tree on 2026-12-18: **14 passed, 0 failed**.
- [x] Common live-token/private-key pattern scan returned no matches.
- [x] Q2 source contains synthetic `test-user` / `test-password` / `local-demo-token-do-not-use-in-production` values by design for the local mock. They are not real credentials, but they are visible fixtures and are disclosed in the README.
- [x] No bearer token appeared in the Q2 run logs.
- [x] Credential-pattern scan found no common live GitHub/AWS/private-key/API-key formats. The only matches are declared synthetic Q2 test fixtures; no production credential was identified.
- [x] Root test evidence: `reports/test-results.md` and `reports/test-summary.json`.
- [x] Per-project logs and reports preserved under each project.
- [x] Root and per-project documentation files are present.

## GitHub Publishing

- Repository target requested: `https://github.com/AnjiRangala/Frugal-Testing-Assignment`.
- Existing workspace Git repository: **None found** at `C:\ft` or in the three original source folders.
- New submission directory: local Git initialized; **no remote configured, no commit created**.
- Anonymous fetch of the target repository URL returned HTTP 404. The repository may be private or may not have been created; this check cannot distinguish those cases.
- Global Git author identity did not match the candidate, so no commit was made under that identity. No remote was added and no push was attempted.
- Publication/public visibility: **Not done; explicit confirmation required**.

## Remaining Actions

- [ ] Confirm whether the GitHub target is an existing private repo or should be created.
- [ ] Confirm the desired commit author email/identity before creating the first commit.
- [ ] Confirm before pushing or changing repository visibility.
- [ ] Verify Google Drive playback/sharing permissions, especially Q1 which prompted sign-in during fetch.

No videos were changed or uploaded by this preparation task. The supplied URLs are included in the root README and each project README. Repository structure and test preparation are complete; GitHub publication and Drive access verification remain pending.