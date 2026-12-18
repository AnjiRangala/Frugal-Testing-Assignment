# Frugal Testing Software Associate (Test) Intern Assessment

**Candidate:** Rangala Anji<br>
**Roll number:** 23BQ1A05J4<br>
**Branch:** Computer Science and Engineering<br>
**College:** Vasireddy Venkatadri Institute of Technology

## Project

Dynamic HTML5 Canvas State Drifts and Asynchronous Race Interceptions

This is a controlled, synthetic Flask storefront served only from localhost. It is an automation demonstration, not a production e-commerce or payment application. The catalog and cart use in-memory data; no external commerce API or real customer data is involved.

## Architecture and test behavior

- `products.js` owns asynchronous product loading, skeleton replacement, and product-card rendering. `inventory.js` is the API-facing inventory/cart module. `cart.js` owns cart rendering, response schema validation, canvas summary drawing, and the visible error boundary.
- The storefront begins with `aria-busy="true"` and skeleton cards. The test verifies both while a Playwright route handler delays `/api/products` by a random 3,000-6,000 ms using a non-blocking asyncio timer. It fetches the real local response and fulfills the intercepted request, logging selected and measured latency.
- A browser-side `MutationObserver` records when loading ends. A click listener replaces the first size selector with a clone during the first real click. The second click reuses the detached Playwright element handle and records the actual detached-element error; the retry circuit reacquires the locator, with no more than three attempts.
- The cart API response is fetched, then the route handler changes one item to quantity `1.5` and price `"not-a-price"` before fulfilling the browser request. The client validates the full payload before committing it. The test checks the error-boundary text, prior rendered quantity/total/canvas, absence of the invalid price, a captured console error, and observed DOM mutations. This proves the client retained its previous valid view; it does not claim that a server already processed by `route.fetch()` rolled back its own update.
- `reports/` contains timestamped execution logs, timestamped and latest test summaries, and Playwright traces. Before/after screenshots are written to `screenshots/`. Artifacts are created by the test run and reflect actual observations.

## Windows installation

From PowerShell in this project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the environment.

## Run

Start the application in the first PowerShell terminal:

```powershell
python app.py
```

In a second PowerShell terminal, from this project directory with the environment activated:

```powershell
python -m pytest -v tests\test_ui_automation.py
```

The server listens on `http://127.0.0.1:5001` by default to avoid colliding with the Q2 API project on port 5000. Set `UI_AUTOMATION_PORT` before starting `app.py` and set `UI_AUTOMATION_BASE_URL` to the matching localhost URL if you need another port. Stop it with Ctrl+C after testing. Test failures return a non-zero pytest exit status. Inspect the generated log, summary, trace, and screenshots to distinguish observed behavior from expected behavior.

## Technical justification

The browser waits on DOM conditions through a MutationObserver with a bounded timeout, so product synchronization is state-based rather than a fixed sleep. The induced selector replacement creates a real detached-element failure; recovery reacquires the element and has a strict three-attempt ceiling. The cart test mutates an actual fetched JSON response at the browser boundary and validates it before client state is committed. A fractional quantity and nonnumeric price are invalid under the cart schema, so the correct client behavior is to surface an error and retain the prior valid view. Comparing DOM values and canvas output verifies that result, while a trace, screenshots, logs, and pytest summary preserve execution evidence.

See [workflow_script.md](workflow_script.md) for the video narration and [prompt_history.md](prompt_history.md) for the assessment brief summary.

## Submission Copy Validation

Latest run against the copied repository tree on 2026-12-18: **2 passed, 0 failed** in 10.44 seconds. The latest run-specific log and summary are in `reports/`; the earlier source-folder run used a 3,191 ms selected delay and had a `SECURE_ERROR_BOUNDARY_FALLBACK` result.

## Workflow Video

[Q1 UI Automation workflow video](https://drive.google.com/file/d/1L7tbY8qXvHUprRFR8QFPVGDDGMF4RLbK/view?usp=drive_link) (candidate-provided URL; access permissions not independently verified).

Stable evidence is in `reports/execution.log` and `reports/test_summary.json`; timestamped screenshots and trace are retained alongside earlier development runs. See [RUN_COMMANDS.md](RUN_COMMANDS.md), [SOURCE_CODE_WALKTHROUGH.md](SOURCE_CODE_WALKTHROUGH.md), and [VIDEO_PRESENTATION_SCRIPT.md](VIDEO_PRESENTATION_SCRIPT.md) for the recording packet. A candidate-provided video URL is listed above; its viewer requires sign-in in the anonymous fetch, so playback access is unverified.