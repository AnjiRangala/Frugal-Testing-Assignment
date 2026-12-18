# Q2 Source Code Walkthrough

## Directory Structure

```text
Q2-API-Automation/
├── .venv/                         Project Python environment (generated)
├── .pytest_cache/                 Pytest cache (generated)
├── __pycache__/                   Python bytecode cache (generated)
├── server.py                      Flask endpoints, auth and idempotency
├── api_client.py                  Requests client and SHA-256 preparation
├── requirements.txt               Flask, Requests, pytest
├── README.md                      Setup, architecture and limitations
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
│   ├── conftest.py                Shared client/token and reports
│   └── test_api_automation.py     Nine API/security cases
└── reports/
    ├── execution.log              Latest actual run
    └── test_summary.json          Latest actual pytest counts
```

Generated `.pytest_cache` and `__pycache__` directories are incidental and need not be expanded while presenting.

## Open and Explain Files

1. **`README.md`**: explain the localhost-only synthetic API and state that the fixed token is demonstration-only.
2. **`requirements.txt`**: Flask provides the server, Requests sends HTTP requests, and pytest runs the nine cases.
3. **`server.py`**: constants define the local test account and bounded-cache policy. `CachedResponse` holds response/body digest/version/expiry. `BookingStore` owns a reentrant lock, booking dictionary, and ordered idempotency cache. `create_app()` creates `GET /` as a JSON route index, plus `POST /auth`, `POST /booking`, `GET /booking/<id>`, and `PUT /booking/<id>`. Explain that `update_booking()` authenticates before JSON validation/cache lookup, detects key/body conflicts with 409, returns authorized duplicates from cache, and expires/caps entries.
4. **`api_client.py`**: `serialize_json()` sorts keys and uses compact separators to make stable UTF-8 bytes. `prepare_update()` captures a local timezone-aware ISO timestamp and SHA-256 hashes the bytes plus newline and timestamp. `ApiClient` performs auth/create/get/update requests; `PreparedUpdate` preserves body/key/timestamp. `report_unexpected_authorized_replay()` emits a high-risk message if the unauthenticated retry returns 200. It never logs the token.
5. **`tests/conftest.py`**: provides shared client/token fixtures, file and terminal logging, test outcome recording, and a final JSON summary.
6. **`tests/test_api_automation.py`**: `test_api_root_lists_local_endpoints` checks the root JSON index. `create_booking()` checks 201 and extracts the server-generated ID from JSON. The dynamic replay test creates a booking, logs the deterministic body/key/timestamp, sends an authenticated PUT, repeats the same bytes/key without Authorization, measures with `time.monotonic()`, expects 401/403 within 500 ms, and confirms details/version remain unchanged. Other tests cover create/get, authorized duplicate without another version increment, same key with changed payload (409), missing auth, invalid ID, missing key, and invalid auth without disclosure.
7. **`reports/execution.log` and `reports/test_summary.json`**: show the current run's IDs/key/statuses, replay elapsed time, case outcomes, and final pytest counts.

## Assertions, Errors, and Assumptions

- Request preparation is immutable: the same `PreparedUpdate.body` and `.idempotency_key` are passed to first and replay PUTs.
- Authentication is checked before idempotency lookup; the unauthenticated response is asserted to be 401 and contains no cached booking body.
- The booking version header demonstrates that a cached authorized duplicate does not mutate again.
- A repeated key with different bytes is asserted to return 409 and leave the prior details/version intact.
- Requests timeouts are 3 seconds. Authentication calls `raise_for_status()`; tests assert HTTP status/body for business errors. Flask rejects malformed JSON, unknown IDs, missing idempotency keys, and invalid credentials.
- This is a local in-memory mock with a static token/password, not production authentication or persistence. It demonstrates application ordering and replay behavior, not TLS, real user identity, distributed cache coordination, or durable storage.

## Actual Run

The latest submission-copy run completed **9 passed, 0 failed** in 0.36 seconds. The root API index test passed; the unauthenticated exact replay returned 401 in 3.143 ms. The run log prints synthetic booking IDs and the generated idempotency key; it does not print the auth token.