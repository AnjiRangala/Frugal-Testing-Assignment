# Q1 Recording Checklist

## Before Recording

- [ ] Open `Q1-UI-Automation` in VS Code and close unrelated windows/tabs.
- [ ] Start the local Flask app on `127.0.0.1:5001`; verify the page loads.
- [ ] Use a second terminal and run `python -m pytest -v tests\test_ui_automation.py`.
- [ ] Confirm the current output and `reports/test_summary.json` agree before quoting results.
- [ ] Open the latest `reports/execution.log`, timestamped screenshots, and trace file.
- [ ] Keep `.venv`, cache folders, and unrelated prior project terminals collapsed.
- [ ] Use synthetic values only; do not show authentication credentials from another project.

## During Recording

- [ ] State the measured delay and race timing from the latest log, not a memorized expected value.
- [ ] Show the actual detached-element error, retry attempt, corrupted/original JSON, and fallback classification.
- [ ] Explain that the server applies the valid update before the route modifies the returned response; the assertion is about preserved client view, not server rollback.
- [ ] Open files in the order in `SOURCE_CODE_WALKTHROUGH.md`.
- [ ] Show the Copilot prompt history and distinguish exact prompts from missing prompt categories.

## Submission Status

- [x] Candidate supplied a workflow video URL.
- [ ] Video content reviewed: **Not verified**; anonymous viewer requested sign-in.
- [ ] Google Drive public sharing permission: **Not verified**.
- [x] GitHub source published: public repository on `main`.