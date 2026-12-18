# Workflow Video Narration Script

**Opening**<br>
“This is my Frugal Testing Software Associate assessment project: Cryptographic Replay Testing, Stateful Nonces and Hash-Chain API Chaining. It uses Python, Flask, Requests, hashlib, datetime, JSON, and pytest. Everything runs against a synthetic API on localhost.”

**Start the service**<br>
“I activate the Python virtual environment, install the pinned-compatible requirements, and start `server.py`. The Flask server listens on `127.0.0.1:5000`; it is a demonstration mock, not production authentication.”

**Explain the flow**<br>
“The test authenticates with the local test account, posts a synthetic booking, validates the response, and extracts the generated booking ID from JSON. It uses that runtime ID for the subsequent update. The update body is serialized once into deterministic compact JSON bytes. The client captures a timezone-aware local timestamp, hashes the body plus that timestamp with SHA-256, and preserves both the body and idempotency key.”

**Show update and replay protection**<br>
“The authorized PUT updates the booking. Immediately afterward, the test repeats the exact body and idempotency key without the token. It measures the interval with a monotonic clock and expects HTTP 401 or 403. It then reads the booking with valid authentication and checks that neither the details nor the version changed during the unauthorized replay.”

**Show idempotency cases and evidence**<br>
“The remaining tests cover an authorized duplicate, a conflicting body under the same key, missing authentication, invalid IDs, and missing idempotency keys. The duplicate must not increment the booking version. I run pytest in the second terminal and review the generated `reports/execution.log` and `reports/test_summary.json`; these files reflect this run’s actual results.”

**Close**<br>
“The mock authenticates before cache lookup, scopes and expires idempotency entries, and bounds cache size. The credentials and in-memory storage are test-only and must not be used as a production security design.”