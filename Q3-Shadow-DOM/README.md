# Frugal Testing Software Associate (Test) Intern Assessment

**Candidate:** Rangala Anji<br>
**Roll number:** 23BQ1A05J4<br>
**Branch:** Computer Science and Engineering<br>
**College:** Vasireddy Venkatadri Institute of Technology

## Project

Sealed Closed-Boundary Shadow DOM Pathfinding and Accessibility Tree Refactoring

This is a local HTML demonstration, not a payment system. It makes no external payment calls and uses only synthetic ledger content.

## Shadow DOM and iframe model

`main-application` owns a **closed Shadow Root**. After a closed root is attached, standard page JavaScript sees `host.shadowRoot === null`; a later script cannot recover that existing root through `querySelector` or another standard DOM query. The root reference must be deliberately retained by code that owns creation of the component. This app stores it in a private `WeakMap` and exposes `window.__shadowTestInterface.getClosedRoot(host)` only when opened with `?testMode=1`. The interface accepts only the app's own custom-element host and is not created in normal mode.

Inside that boundary, `payment-gateway` owns an **open Shadow Root**, so its `shadowRoot` property is available to normal same-page JavaScript. The open root contains `iframe.html`, served from the same local origin. Same-origin policy permits reading `iframe.contentDocument` after the frame loads. A cross-origin frame would be inaccessible to page JavaScript and the locator returns a diagnostic instead of attempting to bypass that restriction.

`shadow_locator.js` is a raw vanilla JavaScript expression executed by Playwright. It starts at the document, uses the authorized interface to enter only this demo's closed root, recursively visits open roots and same-origin iframe documents, computes target role/name from accessibility attributes and native semantics, and returns diagnostics for missing roots, inaccessible frames, and ambiguous matches. It uses a MutationObserver with a bounded timeout for asynchronous component/frame initialization.

## Dynamic IDs and accessibility

Every document load creates new UUIDs for component IDs and `data-qa` values. Those are diagnostic values only and are intentionally excluded from locator selection. Stable semantics identify the target as role `button`, accessible name `Authorize Ledger`. The gateway also demonstrates a role `switch` with `aria-checked` and a `role="status"` region with `aria-live="polite"`.

The tests refresh the page three times, confirm the IDs and QA UUIDs change, validate accessibility state, and require the semantic target to remain uniquely findable. A negative case injects a second semantically identical button and verifies that the locator reports ambiguity rather than guessing.

## Windows installation and execution

Open PowerShell in `Q3-Shadow-DOM`:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the environment.

Start the same-origin local server in the first PowerShell terminal:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory .
```

In a second PowerShell terminal, from the project directory with the environment activated:

```powershell
python -m pytest -v tests\test_shadow_dom.py
```

The test opens the app in normal and test modes at `http://127.0.0.1:8765/`. `reports/` receives timestamped execution logs, a latest and timestamped JSON summary, Playwright traces, and an accessibility screenshot. Failures cause pytest to exit non-zero. Reports contain observed results; expected behavior is described separately in this document.

## Semantic locator rationale

The target's accessible name and native button role are stable even while its ID and `data-qa` UUID change on each refresh. A role-and-name strategy mirrors how assistive technology exposes the control, avoids coupling the test to implementation details, and can be verified for exactly one match. `aria-checked` validates the switch's state; `aria-live` validates that status updates are announced. When a closed root is not explicitly exposed by the owned test fixture, or a frame is cross-origin, the correct result is an accessibility limitation, not a CSS/XPath workaround.

See [accessibility_prompt.md](accessibility_prompt.md) for the reusable AI system prompt and [workflow_script.md](workflow_script.md) for the presentation narration.

## Submission Copy Validation

Latest run against the copied repository tree on 2026-12-18: **3 passed, 0 failed** in 4.32 seconds. Normal mode confirmed `main-application.shadowRoot === null` and no test interface. Test mode found one `button` named `Authorize Ledger` across three refreshes, validated ARIA state, observed regenerated IDs/UUIDs, and rejected a duplicate as ambiguous.

## Workflow Video

[Q3 Shadow DOM workflow video](https://drive.google.com/file/d/13Q_PrNdlQGtlOwgVy_Uxt6q0Y_jnGMAu/view?usp=drive_link) (candidate-provided URL; access permissions not independently verified).

See [RUN_COMMANDS.md](RUN_COMMANDS.md), [SOURCE_CODE_WALKTHROUGH.md](SOURCE_CODE_WALKTHROUGH.md), and [VIDEO_PRESENTATION_SCRIPT.md](VIDEO_PRESENTATION_SCRIPT.md) for the recording packet. A candidate-provided Drive URL is listed above; viewer metadata identified an MP4, but playback permission was not verified.