from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api_client import ApiClient

REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

logger = logging.getLogger("api_automation")
logger.setLevel(logging.INFO)
logger.propagate = False
for handler in list(logger.handlers):
    logger.removeHandler(handler)
    handler.close()
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
for handler in (
    logging.FileHandler(REPORTS_DIR / "execution.log", mode="w", encoding="utf-8"),
    logging.StreamHandler(),
):
    handler.setFormatter(formatter)
    logger.addHandler(handler)


@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient()


@pytest.fixture(scope="session")
def token(api: ApiClient) -> str:
    return api.authenticate()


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
    (REPORTS_DIR / "test_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    logger.info(
        "SESSION result=%s collected=%d passed=%d failed=%d skipped=%d errors=%d",
        summary["result"],
        summary["collected"],
        counts["passed"],
        counts["failed"],
        counts["skipped"],
        counts["errors"],
    )