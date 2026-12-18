# Q2 Run Commands

## Install

From PowerShell:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q2-API-Automation
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project now has a dedicated `.venv`. On a new machine, run these commands once. If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.

## Start Server

In terminal 1:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q2-API-Automation
.\.venv\Scripts\Activate.ps1
python server.py
```

Expected startup address: `http://127.0.0.1:5000`. Keep the server process open.

## Run Tests

In terminal 2:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q2-API-Automation
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_api_automation.py
```

Latest submission-copy result: **9 passed in 0.36s**. A new run creates a new booking ID, timestamp, and SHA-256 key; show the values printed by that run.

Open `http://127.0.0.1:5000/` in a browser to see the JSON API index. Booking operations still require the documented HTTP methods and request bodies.

## Show Evidence

```powershell
Get-Content .\reports\execution.log
Get-Content .\reports\test_summary.json
```

The token is never printed. Stop Flask with Ctrl+C. `API_PORT` and `API_BASE_URL` can be set together if using a non-default local port.