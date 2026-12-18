# Q3 Source Code Walkthrough

## Directory Structure

```text
Q3-Shadow-DOM/
├── .venv/                         Project Python environment (generated)
├── .pytest_cache/                 Pytest cache (generated)
├── __pycache__/                   Python bytecode cache (generated)
├── index.html                     Demo shell and boundary explanation
├── components.js                  Closed/open custom elements and test seam
├── iframe.html                    Same-origin ledger button and live status
├── styles.css                     Responsive outer-page styling
├── shadow_locator.js               Raw semantic traversal expression
├── accessibility_prompt.md        Reusable AI system prompt
├── requirements.txt               Playwright, pytest, pytest-asyncio
├── README.md                      Architecture, setup, limits
├── workflow_script.md             Original short narration script
├── prompt_history.md              Original assessment brief summary
├── RUN_COMMANDS.md                Exact recording commands
├── SOURCE_CODE_WALKTHROUGH.md     This walkthrough
├── GENAI_PROMPT_HISTORY.md         Verified prompt history and caveats
├── VIDEO_PRESENTATION_SCRIPT.md    Ten-part recording plan
├── RECORDING_CHECKLIST.md          Pre-record checklist
├── REQUIREMENT_TRACEABILITY.md     Requirement-to-code/test map
├── TECHNICAL_JUSTIFICATION.md      Design rationale and limits
├── tests/
│   ├── conftest.py                Run IDs, logs, JSON summary
│   └── test_shadow_dom.py         Browser assertions and traces
└── reports/
    ├── execution.log              Latest verified test log
    ├── execution_*.log            Timestamped logs
    ├── test_summary.json          Latest actual result
    ├── test_summary_*.json        Timestamped summaries
    ├── accessibility_*.png        Browser screenshot
    └── trace_*.zip                Per-test Playwright traces
```

Generated `.pytest_cache` and `__pycache__` directories can be mentioned but do not need to be expanded.

## Open and Explain Files

1. **`README.md`**: describe the local-only demo and explain the open, closed, and same-origin boundaries without claiming that ordinary selectors cross them.
2. **`index.html`**: outer presentation, `main-application` host, and boundary explanation. The markup itself does not contain the nested gateway because that is rendered in the component root.
3. **`components.js`**: `MainApplication` attaches a closed root and keeps it in a private `WeakMap`; `PaymentGateway` attaches an open root containing the iframe and ARIA switch/status. UUIDs are generated with `crypto.randomUUID()`. `window.__shadowTestInterface` is created only when `?testMode=1` is present and only returns the owned host's root.
4. **`iframe.html`**: creates the semantic button with name “Authorize Ledger,” a status live region, and changing button/reference/QA identifiers. The click updates the synthetic live status; it does not authorize a real payment.
5. **`shadow_locator.js`**: a raw JavaScript expression executed by `page.evaluate()`. `roleOf()` approximates native/explicit roles; `nameOf()` reads `aria-label`, `aria-labelledby`, image alt, or text. `visitRoot()` recursively scans accessible roots and same-origin iframe documents, observes roots, handles inaccessible frame exceptions, and tracks diagnostic paths. It returns `found`, `ambiguous`, or `not_found` with counts and boundary diagnostics. MutationObserver plus a 4-second timeout bounds initialization waiting.
6. **`accessibility_prompt.md`**: instructs an AI to prefer role/name, validate uniqueness, reject brittle selectors, use ARIA state when relevant, and report ambiguity or boundary limitations in the required JSON shape.
7. **`tests/conftest.py`**: generates timestamped file logs, latest/timestamped JSON summaries, and logs per-test outcomes.
8. **`tests/test_shadow_dom.py`**: async Playwright fixture starts Chromium tracing. `test_closed_root_is_not_exposed_in_normal_mode` confirms the platform limitation and disabled test seam. `test_semantic_traversal_and_accessibility_survive_refreshes` checks unique role/name, root/frame traversal, `aria-checked`, `aria-live`, changing UUIDs, and stable semantics across three loads. `test_locator_reports_ambiguous_semantic_match` inserts a second semantic target and asserts the locator refuses to guess.
9. **`styles.css`**: responsive page layout; component and iframe styles are colocated in their owning documents.
10. **`requirements.txt` and `reports/`**: identify the browser/test dependencies and show actual result artifacts.

## Assertions, Exception Handling, and Limits

- The tests assert `host.shadowRoot === null` in normal and test modes; the owned interface is unavailable without `?testMode=1`. `document.querySelector()` is verified unable to reach the nested gateway.
- The locator asserts one semantic match after each of three refreshes. IDs and `data-qa` UUIDs change; role/name do not. It verifies `role=switch`, `aria-checked="false"`, and `role=status` with `aria-live="polite"`.
- A same-origin frame can be read via `contentDocument`. The locator catches query/frame exceptions and reports them. A cross-origin frame cannot be accessed; that path is implemented as a diagnostic but was not exercised in this test run.
- Important limitation: `roleOf()`/`nameOf()` are a small DOM/ARIA approximation, not the browser's complete accessible-name computation or an accessibility-tree snapshot. Tests verify this target's explicit/native semantics. Hidden-state handling and complex naming cases need additional coverage before general use.
- A closed root cannot be discovered by standard page scripts after creation. This owned demo passes a retained reference only in explicit local test mode. This is not a production bypass or a general locator technique.

Latest submission-copy run: **3 passed, 0 failed** in 4.32 seconds. See `reports/execution.log`, `reports/test_summary.json`, timestamped screenshot, and the three Playwright traces.