# Submission Copy Test Results

Fresh test runs against the copied source tree on 2026-12-18:

| Project | Command | Passed | Failed | Duration |
| --- | --- | ---: | ---: | ---: |
| Q1-UI-Automation | `python -m pytest -v tests\test_ui_automation.py` | 2 | 0 | 10.44 s |
| Q2-API-Automation | `python -m pytest -v tests\test_api_automation.py` | 9 | 0 | 0.36 s |
| Q3-Shadow-DOM | `python -m pytest -v tests\test_shadow_dom.py` | 3 | 0 | 4.32 s |

Overall: **14 passed, 0 failed**, across three independent test commands. Q1 selected a 4,048 ms product delay (4,091.91 ms measured), recorded both race clicks at 2.5 ms offsets, reproduced a detached-element error, recovered on attempt 2, and classified the cart behavior as `SECURE_ERROR_BOUNDARY_FALLBACK`. Q2's unauthenticated replay returned 401 in 3.143 ms. Q3 found the semantic target on three refreshes and reported the duplicate as ambiguous. Each project’s own `reports/test_summary.json` and execution logs provide detailed evidence. Q1 and Q3 preserve timestamped screenshot/trace artifacts; Q2 logs booking IDs and idempotency values but not the bearer token.

These are observed results from the 2026-12-18 submission-copy validation, not guarantees for later runs.