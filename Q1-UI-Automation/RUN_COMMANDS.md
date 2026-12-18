# Q1 Run Commands

## Install

From PowerShell:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q1-UI-Automation
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

The project already has a configured `.venv`; creating it again is only needed on a new machine. If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal.

## Start Server

In terminal 1:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q1-UI-Automation
.\.venv\Scripts\Activate.ps1
python app.py
```

Expected startup line: `Running on http://127.0.0.1:5001`. Keep this terminal open.

## Run Tests

In terminal 2:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q1-UI-Automation
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_ui_automation.py
```

Latest submission-copy verification: `2 passed in 10.44s`. Show current terminal output when recording.

## Show Evidence

```powershell
Get-Content .\reports\execution.log
Get-Content .\reports\test_summary.json
Get-ChildItem .\screenshots, .\reports -File | Select-Object Name, Length
```

The test client defaults to port 5001 so it does not collide with Q2 on port 5000. For a different port, set `UI_AUTOMATION_PORT` before server startup and `UI_AUTOMATION_BASE_URL` before pytest. Stop the Flask process with Ctrl+C.