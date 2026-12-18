# Frugal Testing Assignment

**Candidate:** Rangala Anji<br>
**Roll number:** 23BQ1A05J4<br>
**Branch:** Computer Science and Engineering (CSE)<br>
**GitHub:** [AnjiRangala](https://github.com/AnjiRangala)<br>
**LinkedIn:** [anji-rangala](https://www.linkedin.com/in/anji-rangala)

## Assignment Overview

This repository contains three independently runnable projects prepared for the Frugal Testing AI-Native Software Engineer Internship assessment:

- **Q1 UI Automation:** delayed product loading, a genuine detached-element race, and corrupted cart response validation.
- **Q2 API Automation:** booking creation/chaining, SHA-256 idempotency, authentication-before-cache replay checks.
- **Q3 Shadow DOM:** a closed/open component boundary, same-origin iframe traversal, and semantic accessibility validation.

All applications use synthetic data and localhost services. Read each project README for details and limitations.

## Repository Structure

```text
Frugal-Testing-Assignment/
├── Q1-UI-Automation/
│   ├── app.py
│   ├── templates/
│   ├── static/
│   ├── tests/
│   ├── screenshots/
│   └── reports/
├── Q2-API-Automation/
│   ├── server.py
│   ├── api_client.py
│   ├── tests/
│   └── reports/
├── Q3-Shadow-DOM/
│   ├── index.html
│   ├── components.js
│   ├── iframe.html
│   ├── shadow_locator.js
│   ├── tests/
│   └── reports/
├── reports/
│   └── test-results.md
├── documentation/
│   └── README.md
├── .gitignore
├── README.md
└── FINAL_SUBMISSION_CHECKLIST.md
```

Project-level walkthroughs, run commands, traceability, technical justifications, GenAI histories, recording checklists, and presentation scripts are included in each project folder. Virtual environments and caches are deliberately excluded.

## Technologies

| Project | Main technologies |
| --- | --- |
| Q1 | Python 3, Flask, HTML, CSS, JavaScript, Playwright async API, pytest, pytest-asyncio |
| Q2 | Python 3, Flask, Requests, hashlib, datetime, JSON, pytest |
| Q3 | HTML, CSS, Web Components, Shadow DOM, JavaScript, Playwright async API, pytest |

## Architecture

- **Q1** uses Flask for a local product/cart API. `products.js`, `inventory.js`, and `cart.js` separate browser responsibilities. Playwright intercepts product and cart requests, while a client-side validator prevents invalid response data from replacing the last valid rendered cart state.
- **Q2** uses Flask routes and an in-memory synchronized booking store. The client preserves deterministic JSON bytes with a SHA-256 idempotency key. The server authenticates before idempotency lookup and rejects conflicting payload reuse.
- **Q3** uses a custom element with a closed root containing an open-root gateway and a same-origin iframe. A test-only WeakMap interface is enabled only with `?testMode=1`; normal JavaScript does not pierce a closed root. The test locator searches by semantic role/name and reports ambiguity.

## Prerequisites

- Windows 10/11 and Python 3.10+ (the verified runs used Python 3.14).
- Chromium installed for Playwright projects Q1 and Q3.
- PowerShell and Git for local use and repository management.

## Installation

Create an independent virtual environment in each project. Example for Q1:

```powershell
Set-Location .\Q1-UI-Automation
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Repeat with `Q2-API-Automation` and `Q3-Shadow-DOM`. Q2 does not require the Playwright browser. If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal.

## Execution Commands

Use a server terminal and a test terminal for each project.

**Q1** server terminal:

```powershell
Set-Location .\Q1-UI-Automation
.\.venv\Scripts\Activate.ps1
python app.py
```

**Q1** test terminal:

```powershell
Set-Location .\Q1-UI-Automation
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_ui_automation.py
```

**Q2** server terminal:

```powershell
Set-Location .\Q2-API-Automation
.\.venv\Scripts\Activate.ps1
python server.py
```

**Q2** test terminal:

```powershell
Set-Location .\Q2-API-Automation
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_api_automation.py
```

**Q3** server terminal:

```powershell
Set-Location .\Q3-Shadow-DOM
.\.venv\Scripts\Activate.ps1
python -m http.server 8765 --bind 127.0.0.1 --directory .
```

**Q3** test terminal:

```powershell
Set-Location .\Q3-Shadow-DOM
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_shadow_dom.py
```

## Verified Test Results

The tests were rerun against the copied submission-tree source on 2026-12-18, using isolated localhost ports. These are actual observed results:

| Project | Passed | Failed | Duration |
| --- | ---: | ---: | ---: |
| Q1 UI Automation | 2 | 0 | 10.44 s |
| Q2 API Automation | 9 | 0 | 0.36 s |
| Q3 Shadow DOM | 3 | 0 | 4.32 s |
| **Total** | **14** | **0** | Separate runs |

Run-specific logs, summaries, screenshots, and traces are preserved under each project’s `reports/` and `screenshots/`. A combined copy-tree summary is in [reports/test-results.md](reports/test-results.md). Re-run tests before recording so you can show current output rather than quoting old values.

## AI-Assisted Development

GitHub Copilot was used to generate and iteratively validate the three local projects. The accessible Copilot Chat index contains the three original project-generation prompts in one conversation (`b6a29c74-509e-4faa-ab9b-650c654ca471`). Each project’s `GENAI_PROMPT_HISTORY.md` quotes its original prompt and documents observed fixes/results. Separate standalone analysis or final code-review prompts were not found and are not invented. Q1, Q2, and Q3 prompt history is transparent about known development failures and subsequent verification.

## Technical Challenges and Solutions

- **Q1:** The browser test initially contacted an unavailable service or the wrong port, and early race timing exceeded the 100 ms limit. The copied app/test setup uses a dedicated port, DOM-transition timestamps, and a real stale-handle recovery. The latest copied-code test passed.
- **Q2:** The test setup needed to add the project root to `sys.path`; the API’s root URL also returned 404 because it had no index. The test setup now imports reliably, and `GET /` returns a JSON service/endpoint index. The added regression test passes.
- **Q3:** The key constraint is platform behavior: an existing closed root is not retrievable by standard page JavaScript. The locally owned component retains its reference in a WeakMap and exposes it only in explicit test mode.

## Known Limitations

- All apps are local demonstrations, not production services. Q1/Q2 use in-memory storage; Q2’s demo credential values are synthetic fixtures and must never be reused as real credentials.
- Q1’s corruption test proves the client retained its prior valid display. The valid quantity update is processed by the mock before Playwright corrupts the returned response, so this is not backend rollback proof.
- Q3’s role/name helper approximates a limited set of DOM/ARIA semantics; it is not a full browser accessibility-tree computation. Cross-origin iframe access is restricted by browser same-origin policy and was not exercised in the latest run.

## Workflow Demonstrations

- Q1 UI Automation: [Google Drive video](https://drive.google.com/file/d/1L7tbY8qXvHUprRFR8QFPVGDDGMF4RLbK/view?usp=drive_link)
- Q2 API Automation: [Google Drive video](https://drive.google.com/file/d/1q0ksRZPgQZ1o5GIWR12q7PJPaAJb39_t/view?usp=drive_link)
- Q3 Shadow DOM: [Google Drive video](https://drive.google.com/file/d/13Q_PrNdlQGtlOwgVy_Uxt6q0Y_jnGMAu/view?usp=drive_link)

These URLs were supplied for this submission. Q1's viewer fetch reached a sign-in page; Q2/Q3 returned Drive viewer metadata. Playback and public sharing permissions were not verified.

## Repository Publishing Status

Published as a public GitHub repository on branch `main`. Initial commit: [`68e450e`](https://github.com/AnjiRangala/Frugal-Testing-Assignment/commit/68e450e2995bd091fb147f9701c08961f5aa3ba6); publication-status follow-up: [`569faa6`](https://github.com/AnjiRangala/Frugal-Testing-Assignment/commit/569faa6d7d5ff7550a5a1b3e6436ba4930acf7d6). The repository was fetched anonymously after push to verify public access. See [the publishing guide](documentation/PUBLISHING.md) for publication details.

## GitHub Submission Links

- Main repository: [Frugal-Testing-Assignment](https://github.com/AnjiRangala/Frugal-Testing-Assignment)
- Q1 source: [Q1-UI-Automation](https://github.com/AnjiRangala/Frugal-Testing-Assignment/tree/main/Q1-UI-Automation)
- Q2 source: [Q2-API-Automation](https://github.com/AnjiRangala/Frugal-Testing-Assignment/tree/main/Q2-API-Automation)
- Q3 source: [Q3-Shadow-DOM](https://github.com/AnjiRangala/Frugal-Testing-Assignment/tree/main/Q3-Shadow-DOM)
- Test reports: [reports](https://github.com/AnjiRangala/Frugal-Testing-Assignment/tree/main/reports)
- Documentation: [documentation](https://github.com/AnjiRangala/Frugal-Testing-Assignment/tree/main/documentation)
- Root README: [README.md](https://github.com/AnjiRangala/Frugal-Testing-Assignment/blob/main/README.md)
- Final checklist: [FINAL_SUBMISSION_CHECKLIST.md](https://github.com/AnjiRangala/Frugal-Testing-Assignment/blob/main/FINAL_SUBMISSION_CHECKLIST.md)