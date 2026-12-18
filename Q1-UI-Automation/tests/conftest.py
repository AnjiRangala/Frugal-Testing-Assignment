from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
REPORTS_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
os.environ["UI_AUTOMATION_RUN_ID"] = RUN_ID

logger = logging.getLogger("ui_automation")
logger.setLevel(logging.INFO)
logger.propagate = False
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
file_handler = logging.FileHandler(REPORTS_DIR / f"execution_{RUN_ID}.log", mode="w", encoding="utf-8")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when == "call":
        logger.info("TEST %s: %s", report.nodeid, report.outcome.upper())
    elif report.when == "setup" and report.failed:
        logger.error("TEST %s: SETUP FAILED", report.nodeid)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    stats = reporter.stats if reporter is not None else {}
    counts = {
        "passed": len(stats.get("passed", [])),
        "failed": len(stats.get("failed", [])),
        "skipped": len(stats.get("skipped", [])),
        "errors": len(stats.get("error", [])),
    }
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "exit_code": int(exitstatus),
        "result": "passed" if exitstatus == 0 else "failed",
        "collected": int(session.testscollected),
        **counts,
    }
    (REPORTS_DIR / "test_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (REPORTS_DIR / f"test_summary_{RUN_ID}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    logger.info(
        "SESSION result=%s collected=%d passed=%d failed=%d skipped=%d errors=%d",
        summary["result"],
        summary["collected"],
        counts["passed"],
        counts["failed"],
        counts["skipped"],
        counts["errors"],
    )