# Q3 Recording Checklist

## Before Recording

- [ ] Open the Q3 project and keep the static server bound to `127.0.0.1:8765`.
- [ ] Show the app in normal mode first, then open `?testMode=1` for the authorized test seam.
- [ ] Run `python -m pytest -v tests\test_shadow_dom.py` and confirm current terminal output.
- [ ] Open the latest execution log, summary, screenshot, and trace files.
- [ ] Do not state that JavaScript can access arbitrary closed roots; show `host.shadowRoot === null`.

## During Recording

- [ ] Explain the WeakMap owner interface and that it is disabled outside test mode.
- [ ] Show the semantic result, frame path, ARIA values, changing IDs/UUIDs, and ambiguity case.
- [ ] State the locator's role/name helper is an approximation, not a full browser accessibility tree API.
- [ ] State that cross-origin iframe restrictions are explained and handled diagnostically but were not exercised in the latest run.
- [ ] Use `GENAI_PROMPT_HISTORY.md` for the exact original prompt and session ID.

## Submission Status

- [x] Candidate supplied a workflow video URL; Drive returned MP4 metadata.
- [ ] Video playback reviewed: **Not verified**.
- [ ] Google Drive public sharing permission: **Not verified**.
- [x] GitHub source published: public repository on `main`.