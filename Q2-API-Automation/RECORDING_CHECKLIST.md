# Q2 Recording Checklist

## Before Recording

- [ ] Open `Q2-API-Automation` and show its source folders, not the Q1/Q3 project tabs.
- [ ] Confirm Flask is serving on `127.0.0.1:5000`.
- [ ] Run all nine tests in a second terminal and verify the exit code is zero.
- [ ] Open `http://127.0.0.1:5000/` to show the JSON route index (not an HTML UI).
- [ ] Keep `reports/execution.log` and `reports/test_summary.json` ready to display.
- [ ] Confirm the latest log contains the dynamic booking ID and SHA-256 key, but no auth token.

## During Recording

- [ ] Show the POST response's actual `bookingid` being extracted, then used by PUT.
- [ ] Show the logged raw deterministic JSON, timestamp, generated key, and PUT 200.
- [ ] Show the identical replay without Authorization and its measured 401 under 500 ms.
- [ ] Explain the duplicate mutation version assertion and 409 conflict test.
- [ ] State clearly that the credentials/token and in-memory backend are demo-only.
- [ ] Use `GENAI_PROMPT_HISTORY.md` for exact prompt text and mark missing prompt categories honestly.

## Submission Status

- [x] Candidate supplied a workflow video URL; Drive returned MP4 metadata.
- [ ] Video playback reviewed: **Not verified**.
- [ ] Google Drive public sharing permission: **Not verified**.
- [x] GitHub source published: public repository on `main`.