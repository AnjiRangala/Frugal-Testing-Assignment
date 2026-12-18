from __future__ import annotations

import json
import logging
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest
import pytest_asyncio
from playwright.async_api import async_playwright

from conftest import RUN_ID

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = PROJECT_ROOT / "reports"
BASE_URL = os.environ.get("SHADOW_APP_URL", "http://127.0.0.1:8765/")
LOCATOR_SCRIPT = (PROJECT_ROOT / "shadow_locator.js").read_text(encoding="utf-8")
logger = logging.getLogger("shadow_dom_tests")


@pytest_asyncio.fixture
async def page(request):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 1050})
        await context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = await context.new_page()
        yield page
        trace_path = REPORTS_DIR / f"trace_{RUN_ID}_{request.node.name}.zip"
        await context.tracing.stop(path=str(trace_path))
        logger.info("TRACE saved=%s", trace_path.name)
        await context.close()
        await browser.close()


async def open_demo(page, test_mode: bool = True) -> None:
    suffix = "?testMode=1" if test_mode else ""
    await page.goto(f"{BASE_URL}{suffix}", wait_until="domcontentloaded")
    await page.evaluate("customElements.whenDefined('main-application')")


async def locate_authorize_button(page) -> dict:
    return await page.evaluate(LOCATOR_SCRIPT)


def assert_uuid(value: str) -> None:
    parsed = uuid.UUID(value)
    assert str(parsed) == value.lower()


@pytest.mark.asyncio
async def test_closed_root_is_not_exposed_in_normal_mode(page) -> None:
    await open_demo(page, test_mode=False)
    state = await page.evaluate(
        """() => {
          const host = document.querySelector('main-application');
          return {
            hostFound: Boolean(host),
            standardShadowRootIsNull: host ? host.shadowRoot === null : false,
            testInterfaceEnabled: typeof window.__shadowTestInterface !== 'undefined',
            ordinaryQueryReachesGateway: Boolean(document.querySelector('main-application payment-gateway'))
          };
        }"""
    )
    logger.info("NORMAL_MODE %s", json.dumps(state, sort_keys=True))
    assert state == {
        "hostFound": True,
        "standardShadowRootIsNull": True,
        "testInterfaceEnabled": False,
        "ordinaryQueryReachesGateway": False,
    }


@pytest.mark.asyncio
async def test_semantic_traversal_and_accessibility_survive_refreshes(page) -> None:
    await open_demo(page)
    snapshots = []

    for refresh_index in range(3):
        result = await locate_authorize_button(page)
        assert result["status"] == "found", result
        assert result["matchCount"] == 1
        target = result["matches"][0]
        assert target["role"] == "button"
        assert target["accessibleName"] == "Authorize Ledger"
        assert result["diagnostics"]["standardHostShadowRootIsNull"] is True
        assert result["diagnostics"]["closedRoot"] == "authorized test reference acquired"
        assert result["diagnostics"]["framesVisited"] >= 1

        accessibility = await page.evaluate(
            """() => {
              const host = document.querySelector('main-application');
              const closed = window.__shadowTestInterface.getClosedRoot(host);
              const gateway = closed.querySelector('payment-gateway');
              const openRoot = gateway.shadowRoot;
              const toggle = openRoot.querySelector('[role="switch"]');
              const liveRegion = openRoot.querySelector('[aria-live]');
              const frame = openRoot.querySelector('iframe');
              const button = frame.contentDocument.querySelector('button');
              return {
                toggleRole: toggle.getAttribute('role'),
                toggleChecked: toggle.getAttribute('aria-checked'),
                liveRole: liveRegion.getAttribute('role'),
                livePoliteness: liveRegion.getAttribute('aria-live'),
                buttonRole: button.tagName.toLowerCase() === 'button' ? 'button' : button.getAttribute('role'),
                buttonName: button.getAttribute('aria-label') || button.textContent.trim(),
                ids: [host.id, gateway.id, frame.id, button.id],
                qaValues: [host.dataset.qa, gateway.dataset.qa, frame.dataset.qa, toggle.dataset.qa, button.dataset.qa]
              };
            }"""
        )
        assert accessibility["toggleRole"] == "switch"
        assert accessibility["toggleChecked"] == "false"
        assert accessibility["liveRole"] == "status"
        assert accessibility["livePoliteness"] == "polite"
        assert accessibility["buttonRole"] == "button"
        assert accessibility["buttonName"] == "Authorize Ledger"
        assert all(accessibility["ids"])
        assert all(accessibility["qaValues"])
        for value in accessibility["qaValues"]:
            assert_uuid(value)

        snapshots.append({"target": target, "accessibility": accessibility})
        logger.info(
            "REFRESH index=%d locator=%s accessibility=%s",
            refresh_index + 1,
            json.dumps(result, sort_keys=True),
            json.dumps(accessibility, sort_keys=True),
        )
        if refresh_index < 2:
            await page.reload(wait_until="domcontentloaded")
            await page.evaluate("customElements.whenDefined('main-application')")

    for index in range(1, len(snapshots)):
        assert snapshots[index]["accessibility"]["ids"] != snapshots[index - 1]["accessibility"]["ids"]
        assert snapshots[index]["accessibility"]["qaValues"] != snapshots[index - 1]["accessibility"]["qaValues"]
        assert snapshots[index]["target"]["role"] == snapshots[0]["target"]["role"]
        assert snapshots[index]["target"]["accessibleName"] == snapshots[0]["target"]["accessibleName"]

    screenshot_path = REPORTS_DIR / f"accessibility_{RUN_ID}.png"
    await page.screenshot(path=str(screenshot_path), full_page=True)
    logger.info("SCREENSHOT saved=%s", screenshot_path.name)


@pytest.mark.asyncio
async def test_locator_reports_ambiguous_semantic_match(page) -> None:
    await open_demo(page)
    first = await locate_authorize_button(page)
    assert first["status"] == "found", first
    await page.evaluate(
        """() => {
          const host = document.querySelector('main-application');
          const closed = window.__shadowTestInterface.getClosedRoot(host);
          const frame = closed.querySelector('payment-gateway').shadowRoot.querySelector('iframe');
          const duplicate = frame.contentDocument.createElement('button');
          duplicate.textContent = 'Authorize Ledger';
          duplicate.setAttribute('aria-label', 'Authorize Ledger');
          duplicate.dataset.qa = crypto.randomUUID();
          frame.contentDocument.body.append(duplicate);
        }"""
    )
    ambiguous = await locate_authorize_button(page)
    logger.info("AMBIGUOUS_RESULT %s", json.dumps(ambiguous, sort_keys=True))
    assert ambiguous["status"] == "ambiguous"
    assert ambiguous["matchCount"] == 2
    assert "refusing to guess" in ambiguous["message"]
