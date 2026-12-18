# Q3 Run Commands

## Install

From PowerShell:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q3-Shadow-DOM
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

The project already has a configured `.venv`; use the creation command only on a fresh machine. If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.

## Start Local App

In terminal 1:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q3-Shadow-DOM
.\.venv\Scripts\Activate.ps1
python -m http.server 8765 --bind 127.0.0.1 --directory .
```

Expected output: `Serving HTTP on 127.0.0.1 port 8765`. Keep this terminal open.

## Run Tests

In terminal 2:

```powershell
Set-Location C:\ft\Frugal-Testing-Assignment\Q3-Shadow-DOM
.\.venv\Scripts\Activate.ps1
python -m pytest -v tests\test_shadow_dom.py
```

Latest submission-copy result: **3 passed in 4.32s**.

## Show Evidence

```powershell
Get-Content .\reports\execution.log
Get-Content .\reports\test_summary.json
Get-ChildItem .\reports -File | Select-Object Name, Length
```

The browser opens normal mode and `?testMode=1` itself. Keep the local server bound to `127.0.0.1`; do not expose the test interface on a public host. Stop the static server with Ctrl+C.