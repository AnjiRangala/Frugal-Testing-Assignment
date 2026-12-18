# Q2 GitHub Copilot Prompt History

## Evidence Scope

The local session index found one Copilot Chat conversation (`b6a29c74-509e-4faa-ab9b-650c654ca471`) with three project-generation user turns. Q2 is turn 0. The exact prompt is quoted below. No separate requirement-analysis, source-generation, debugging, or final-code-review user prompt was found; the single project brief combined specification and implementation. The current request is a separate recording-preparation task, not a historical Q2 debugging prompt.

## Actual Project-Generation Prompt

```text
Act as a senior API automation testing engineer specializing
in REST APIs, authentication, cryptographic hashing,
idempotency, and secure backend validation.

Create a complete local API automation project for the
Frugal Testing Software Associate (Test) Intern assessment.

Candidate Details:
Name: Rangala Anji
Roll Number: 23BQ1A05J4
Branch: Computer Science and Engineering
College: Vasireddy Venkatadri Institute of Technology

Project Title:
Cryptographic Replay Testing, Stateful Nonces and
Hash-Chain API Chaining.

Technology Stack:
- Python 3
- Flask
- Requests
- hashlib
- datetime
- Pytest
- JSON

All testing must be performed against a controlled local
mock API server running on localhost.

Implement the following requirements:

1. Local Booking API
   Create a Flask application with these endpoints:

   POST /booking
   GET /booking/<id>
   PUT /booking/<id>
   POST /auth

   - Generate a unique booking ID.
   - Store booking details in memory or SQLite.
   - Implement authentication using a local test token.
   - Implement thread-safe idempotency tracking.
   - Use a controlled test environment with synthetic data.

2. Dynamic API Chaining
   - Send a POST request to create a booking.
   - Validate the response status code.
   - Extract the booking ID dynamically from the JSON.
   - Use the extracted booking ID in the subsequent PUT.
   - Never hardcode the generated booking ID.

3. Cryptographic Idempotency Key
   - Serialize the update request into deterministic raw
     JSON bytes.
   - Obtain the current timezone-aware local timestamp.
   - Combine the raw request payload with the timestamp.
   - Generate an SHA-256 hash using Python hashlib.
   - Send the hash as the X-Idempotency-Key header.
   - Preserve the exact serialized body and generated key
     for subsequent requests.

4. Authorized Update
   - Send the first PUT request with the authentication
     token and X-Idempotency-Key.
   - Assert that the response is HTTP 200.
   - Verify that the booking details were updated.
   - Capture the completion time using a monotonic clock.

5. Authentication and Idempotency Validation
   - Immediately repeat the same PUT request against the
     local mock server within 500 milliseconds.
   - Preserve the exact request body and idempotency key.
   - Remove the authentication token from the repeated
     request.
   - Measure the actual elapsed time.
   - Assert that the server returns HTTP 401 or 403.
   - Verify that authentication is checked before any
     cached response is returned.
   - Verify that unauthorized requests do not modify
     the booking or expose cached response data.

6. Security Reporting
   - If an unauthorized request unexpectedly returns
     HTTP 200, classify it as a HIGH-RISK authorization
     failure in the local mock application.
   - Write the failure to console and execution logs.
   - Fail the automated test.
   - Never expose authentication tokens in logs.

7. Additional Test Cases
   - Valid booking creation.
   - Authorized booking update.
   - Authorized duplicate request with the same key.
   - Same key with a different request body.
   - Missing authentication.
   - Invalid booking ID.
   - Missing idempotency key.
   - Verify duplicate authorized requests do not cause
     repeated database mutations.

8. Secure Implementation
   - Validate authentication before idempotency lookup.
   - Scope cached entries to the authenticated principal,
     resource, HTTP method and request payload.
   - Reject conflicting payloads with HTTP 409.
   - Use bounded cache expiration.
   - Document that this is a demonstration mock server,
     not a production authentication implementation.

9. Project Structure

   Q2_API_Automation/
       server.py
       api_client.py
       requirements.txt
       README.md
       tests/
           test_api_automation.py
       reports/
           execution.log
           test_summary.json
       workflow_script.md
       prompt_history.md

10. Documentation
    - Explain SHA-256 key generation.
    - Explain API chaining.
    - Explain idempotency and authentication.
    - Provide Windows installation instructions.
    - Provide exact execution commands.
    - Provide a workflow video narration script.
    - Include a written technical justification under
      150 words.

Create all project files directly in the workspace.

Start the local mock server, run the automated tests,
capture actual execution results, fix any errors and
rerun the tests.

Do not fabricate execution logs or test results.
```

**Purpose:** This was the only indexed Q2 prompt and included requirements, implementation, execution, security, and documentation expectations.

**Copilot solution and changes:** Created the Flask in-memory booking API with authentication-before-cache ordering; the Requests client with deterministic serialization, timezone-aware timestamp, and SHA-256 key; eight tests; and actual-run reporting. A server launch initially failed because the shell was at `C:\ft` and searched for `C:\ft\server.py`; the app was relaunched using its absolute path. In this recording-preparation task, test logging was expanded to show the dynamically returned booking ID, body, timestamp, key, and authorized PUT status. Authentication tokens remain excluded.

**Earlier verification after adding presentation-safe logging:** **8 passed in 0.46 seconds**. That run logged HTTP 201, dynamic ID, HTTP 200 update, and exact unauthenticated replay returning 401 in 14.517 ms.

## Follow-up Debugging

**Actual user message:** `# Not Found` followed by Flask's “The requested URL was not found on the server” page.<br>
**Purpose:** Reported the result of opening the API base URL in a browser.<br>
**Observed cause:** `server.py` had no `GET /` route, so Flask correctly returned 404 even though the API endpoints were available.<br>
**Change:** Added a JSON index route at `/` listing the supported API methods/paths, plus `test_api_root_lists_local_endpoints`; updated the run and recording documentation to describe the index as JSON, not an HTML UI.<br>
**Actual verification at the original project path:** The root test and complete suite passed: **9 passed in 0.39 seconds**.

**Latest submission-copy verification:** **9 passed in 0.36 seconds**. The replay returned HTTP 401 in 3.143 ms. The log still contains no bearer token.

## Missing Prompt Categories

No separate verbatim prompts for requirement analysis, source generation, debugging, or final code review were found in the accessible indexed conversation. The error above is a terminal result, not a user debugging prompt. If there are separate Copilot conversations elsewhere, they are inaccessible here; provide/export them before adding them as history. For the recording, open Copilot Chat session `b6a29c74-509e-4faa-ab9b-650c654ca471` and show turn 0. Do not claim that a final review prompt was issued.