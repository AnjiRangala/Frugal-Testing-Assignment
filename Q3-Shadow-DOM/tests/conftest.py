from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_DIR.mkdir(exist_ok=True)
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

logger = logging.getLogger("shadow_dom_tests")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler(REPORTS_DIR / f"execution_{RUN_ID}.log", mode="w", encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logger.addHandler(handler)


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when == "call":
        logger.info("TEST %s: %s", report.nodeid, report.outcome.upper())
    elif report.when == "setup" and report.failed:
        logger.error("TEST %s: SETUP FAILED", report.nodeid)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    stats = reporter.stats if reporter is not None else {}
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "exit_code": int(exitstatus),
        "result": "passed" if exitstatus == 0 else "failed",
        "collected": int(session.testscollected),
        "passed": len(stats.get("passed", [])),
        "failed": len(stats.get("failed", [])),
        "skipped": len(stats.get("skipped", [])),
        "errors": len(stats.get("error", [])),
    }
    serialized = json.dumps(summary, indent=2) + "\n"
    (REPORTS_DIR / "test_summary.json").write_text(serialized, encoding="utf-8")
    (REPORTS_DIR / f"test_summary_{RUN_ID}.json").write_text(serialized, encoding="utf-8")
    logger.info("SESSION %s", json.dumps(summary, sort_keys=True))