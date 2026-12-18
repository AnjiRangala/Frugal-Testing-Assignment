# Q3 Requirement Traceability

| Assignment requirement | Implementation | Test/evidence | Status |
| --- | --- | --- | --- |
| Closed main root → open gateway root → same-origin iframe | `components.js`, `iframe.html` | Locator reports four roots and one frame visited | Verified |
| Random IDs and `data-qa` UUIDs, stable semantics | `components.js`, `iframe.html` | Three refresh snapshots: IDs/UUIDs differ; role/name stable | Verified |
| Standard closed-root limit; test-only owned interface | `MainApplication`, `__shadowTestInterface` | Normal-mode test asserts `shadowRoot === null` and no interface | Verified |
| Raw recursive semantic locator | `shadow_locator.js` | Unique `button` / “Authorize Ledger” found via test interface | Verified |
| Missing/inaccessible/ambiguous diagnostics | Locator diagnostics and status return | Ambiguous duplicate test exercised; cross-origin path not exercised | Partially verified |
| Role, accessible name, `aria-checked`, `aria-live` | `iframe.html`, open-root gateway | Browser test asserts button/switch/status values | Verified |
| Refresh stability | Playwright refresh loop | Three successive page states assert changed IDs and stable semantics | Verified |
| Prompt with brittle-selector rejection and JSON output | `accessibility_prompt.md` | Source review | Verified |
| Screenshots, traces, timestamped log and summary | pytest fixtures/hooks | Q3 reports include latest screenshot and per-test traces | Verified |
| Full W3C accessibility-tree computation | Not implemented; helper approximates role/name from DOM and ARIA | Documented limitation | Not claimed |

Latest submission-copy run: **3 passed, 0 failed, 0 errors** in 4.32 seconds. See `reports/execution.log` and `reports/test_summary.json`.