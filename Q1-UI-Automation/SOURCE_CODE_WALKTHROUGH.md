# Q1 Source Code Walkthrough

Use this order during screen sharing. The `.venv`, `__pycache__`, and `.pytest_cache` directories are generated environment/cache content; mention them briefly, but do not expand their thousands of files. `reports/` and `screenshots/` contain actual run evidence.

## Directory Structure

```text
Q1-UI-Automation/
├── .venv/                         Python environment (generated)
├── .pytest_cache/                 Pytest cache (generated)
├── __pycache__/                   Python bytecode cache (generated)
├── app.py                         Flask routes and in-memory cart
├── requirements.txt               Flask, Playwright, pytest dependencies
├── README.md                      Project overview and setup
├── workflow_script.md             Original short narration script
├── prompt_history.md              Original assessment brief summary
├── RUN_COMMANDS.md                Exact recording commands
├── SOURCE_CODE_WALKTHROUGH.md     This file
├── GENAI_PROMPT_HISTORY.md         Verified prompt history and caveats
├── VIDEO_PRESENTATION_SCRIPT.md    Ten-part recording plan
├── RECORDING_CHECKLIST.md          Pre-record checklist
├── REQUIREMENT_TRACEABILITY.md     Requirement-to-code/test map
├── TECHNICAL_JUSTIFICATION.md      Design rationale and limits
├── templates/
│   ├── index.html                 Product listing and loading skeletons
│   └── cart.html                  Cart view, alert, summary canvas
├── static/
│   ├── style.css                  Responsive storefront styling
│   ├── products.js                Product loading and UI events
│   ├── inventory.js               Fetch wrapper for cart API
│   └── cart.js                    Cart schema, rendering, canvas, fallback
├── tests/
│   ├── conftest.py                Run IDs, logs, pytest summary hook
│   └── test_ui_automation.py      API, race, corruption, and UI assertions
├── screenshots/                   Before/after corruption captures
└── reports/
    ├── execution.log              Latest verified test log
    ├── execution_*.log            Timestamped run logs, including earlier failures
    ├── test_summary.json          Latest observed result
    ├── test_summary_*.json        Timestamped summaries
    └── trace_*.zip                Playwright traces
```

## Open and Explain Files

1. **`README.md`**: state that this is a synthetic local storefront, not a production shop. Describe the product, inventory, and cart modules.
2. **`requirements.txt`**: Flask serves the local API/pages; Playwright drives Chromium; pytest and pytest-asyncio run synchronous and asynchronous tests.
3. **`app.py`**: `create_app()` creates the Flask routes and a thread-safe in-memory cart. `cart_snapshot()` copies items and calculates total. The routes return products, add an item, read cart state, and validate/update integer quantity. Port defaults to 5001.
4. **`templates/index.html`**: defines the catalog and three skeleton cards, with `aria-busy="true"` initially. **`templates/cart.html`** defines cart items, a live status, error boundary, total, and the canvas.
5. **`static/inventory.js`**: `requestJson()` handles JSON and HTTP errors; `Inventory` exposes `add`, `updateQuantity`, and `loadCart`.
6. **`static/products.js`**: `renderProduct()` creates product cards, selectors, and buttons. `loadProducts()` fetches the catalog, validates the outer product list, replaces skeletons, and sets `aria-busy` false in `finally`. Its `catch` displays load failures.
7. **`static/cart.js`**: `validateCart()` rejects fractional quantities and invalid prices before committing a response. `render()` updates the rows, totals, and canvas. `changeQuantity()` snapshots the old UI state and restores it on failure, then exposes a role=alert message and logs a console error. `drawSummary()` draws the canvas content.
8. **`tests/conftest.py`**: creates timestamped log files and summary JSON through pytest hooks. It inserts the project root on `sys.path` so `app` imports correctly.
9. **`tests/test_ui_automation.py`**: explain the test order and assertions below, then show `reports/execution.log` and `reports/test_summary.json`.

## Test Architecture and Assertions

- `test_catalog_endpoint_has_synthetic_products` checks the local Flask product endpoint and its three synthetic records.
- `test_delayed_loading_race_recovery_and_corrupt_cart_response` starts a browser trace, intercepts `/api/products`, picks a random 3,000-6,000 ms delay with `asyncio.sleep`, fetches the real local response, and fulfills it. `wait_for_dom_state()` uses a page-side `MutationObserver` and timeout, not a fixed UI sleep, to check busy/skeleton/loaded/error conditions.
- `RACE_MONITOR_SCRIPT` timestamps two immediate clicks at the transition out of loading and replaces the first selector node. The test passes the stale node to Playwright, asserts the actual detached-element exception, reacquires the locator, and retries with a maximum of three total attempts.
- The quantity route fetches the real response, records it, changes quantity to `1.5` and price to `"not-a-price"`, and fulfills the modified JSON. Assertions verify the visible previous quantity/total/canvas remain unchanged, the invalid price is not shown, a DOM mutation and console validation error are captured, and the error boundary classifies the outcome.
- Test failures propagate to pytest and produce a non-zero exit status. `conftest.py` records test outcomes and counts.

## Dependencies and Limits

The current dependency ranges are Flask 3.x, Requests is not used in Q1, Playwright 1.x, pytest 8.x, and pytest-asyncio 0.x. `static/style.css` imports display fonts from Google Fonts, so typography can fall back if that external font service is unavailable; the application API and test data remain local. Product/cart data is memory-only and resets when the server restarts. The cart-corruption test uses `route.fetch()`, so the mock server processes the valid quantity update before the test corrupts the response sent to the browser. The assertions prove the client retained its prior valid displayed state; they do not prove backend rollback. The timing check measures in-page clicks relative to the DOM transition and separately verifies a Playwright failure against the stale element.