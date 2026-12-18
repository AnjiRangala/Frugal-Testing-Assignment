from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import time
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import pytest
import pytest_asyncio
from flask.testing import FlaskClient
from playwright.async_api import Error as PlaywrightError
from playwright.async_api import async_playwright

from app import app

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
REPORTS_DIR = PROJECT_ROOT / "reports"
RUN_ID = os.environ.get("UI_AUTOMATION_RUN_ID", datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
BASE_URL = os.environ.get("UI_AUTOMATION_BASE_URL", "http://127.0.0.1:5001")
logger = logging.getLogger("ui_automation")
MAX_RETRY_ATTEMPTS = 3

RACE_MONITOR_SCRIPT = """
(() => {
  window.__uiRace = {
    readyAt: null, clickTimes: [], replacementCount: 0, replaced: false,
    staleNode: null, doubleClickCompleted: false
  };
  const markReady = () => {
    const grid = document.querySelector('#product-grid');
    if (grid && grid.getAttribute('aria-busy') === 'false' &&
        !grid.querySelector('.skeleton') && grid.querySelector('.product-card') &&
        window.__uiRace.readyAt === null) {
      window.__uiRace.readyAt = performance.now();
      const selector = grid.querySelector('select.size-selector');
      if (selector) {
        window.__uiRace.staleNode = selector;
        selector.click();
        window.__uiRace.clickTimes.push(performance.now());
        selector.click();
        window.__uiRace.clickTimes.push(performance.now());
        window.__uiRace.doubleClickCompleted = true;
      }
    }
  };
  new MutationObserver(markReady).observe(document, {
    attributes: true, attributeFilter: ['aria-busy'], childList: true, subtree: true
  });
  document.addEventListener('click', (event) => {
    const selector = event.target.closest('select.size-selector');
    if (!selector || window.__uiRace.replaced) return;
    window.__uiRace.replaced = true;
    selector.replaceWith(selector.cloneNode(true));
    window.__uiRace.replacementCount += 1;
  }, true);
})();
"""


async def wait_for_dom_state(page, state_name: str, timeout_ms: int = 5000) -> dict:
    result = await page.evaluate(
        """async ({ stateName, timeoutMs }) => {
          const inspect = () => {
            const grid = document.querySelector('#product-grid');
            const cart = document.querySelector('#cart-root');
            if (stateName === 'products-loading') {
              return Boolean(grid && grid.getAttribute('aria-busy') === 'true' && grid.querySelector('.skeleton'));
            }
            if (stateName === 'products-loaded') {
              return Boolean(grid && grid.getAttribute('aria-busy') === 'false' &&
                !grid.querySelector('.skeleton') && grid.querySelector('.product-card') &&
                window.__uiRace && window.__uiRace.readyAt !== null);
            }
            if (stateName === 'cart-loaded') {
              return Boolean(cart && cart.getAttribute('aria-busy') === 'false');
            }
            if (stateName === 'cart-error') {
              const alert = document.querySelector('#cart-error');
              return Boolean(alert && !alert.hidden && alert.textContent.includes('Cart update rejected'));
            }
            return false;
          };
          if (inspect()) return { ready: true, state: stateName };
          return await new Promise((resolve) => {
            let finished = false;
            const observer = new MutationObserver(() => {
              if (inspect()) finish(true);
            });
            const timer = window.setTimeout(() => finish(false), timeoutMs);
            function finish(ready) {
              if (finished) return;
              finished = true;
              observer.disconnect();
              window.clearTimeout(timer);
              resolve({ ready, state: stateName });
            }
            observer.observe(document.documentElement, {
              attributes: true, childList: true, characterData: true, subtree: true
            });
            if (inspect()) finish(true);
          });
        }""",
        {"stateName": state_name, "timeoutMs": timeout_ms},
    )
    assert result["ready"], f"Timed out waiting for DOM state: {state_name}"
    return result


@pytest_asyncio.fixture
async def traced_page():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
        await context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = await context.new_page()
        yield page
        trace_path = REPORTS_DIR / f"trace_{RUN_ID}_{pytest.current_test_name if hasattr(pytest, 'current_test_name') else 'ui-run'}.zip"
        await context.tracing.stop(path=str(trace_path))
        logger.info("Playwright trace saved: %s", trace_path.name)
        await context.close()
        await browser.close()


def test_catalog_endpoint_has_synthetic_products() -> None:
    client: FlaskClient = app.test_client()
    response = client.get("/api/products")
    payload = response.get_json()
    assert response.status_code == 200
    assert len(payload["products"]) == 3
    assert all(product["id"] and product["name"] and product["price"] > 0 for product in payload["products"])


@pytest.mark.asyncio
async def test_delayed_loading_race_recovery_and_corrupt_cart_response(traced_page) -> None:
    console_errors: list[str] = []
    page_errors: list[str] = []
    interception: dict[str, object] = {}
    page = traced_page
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    await page.add_init_script(RACE_MONITOR_SCRIPT)

    async def delayed_products(route):
        delay_ms = random.randint(3000, 6000)
        started = time.monotonic()
        logger.info("Product API interception selected_delay_ms=%d url=%s", delay_ms, route.request.url)
        await asyncio.sleep(delay_ms / 1000)
        response = await route.fetch()
        await route.fulfill(response=response)
        elapsed_ms = (time.monotonic() - started) * 1000
        logger.info("Product API fulfilled status=%d actual_elapsed_ms=%.2f", response.status, elapsed_ms)
        interception["product_delay_ms"] = delay_ms
        interception["product_elapsed_ms"] = elapsed_ms

    await page.route("**/api/products", delayed_products)
    await page.goto(BASE_URL, wait_until="domcontentloaded")
    first_size = page.locator("select.size-selector").first
    await wait_for_dom_state(page, "products-loading", timeout_ms=1000)
    loading_state = await page.evaluate(
        """() => ({
          busy: document.querySelector('#product-grid').getAttribute('aria-busy'),
          skeletons: document.querySelectorAll('#product-grid .skeleton').length
        })"""
    )
    assert loading_state == {"busy": "true", "skeletons": 3}

    await wait_for_dom_state(page, "products-loaded", timeout_ms=8000)
    ready_timestamp = datetime.now(timezone.utc).isoformat()
    race_evidence = await page.evaluate("() => window.__uiRace")
    stale_handle = (await page.evaluate_handle("() => window.__uiRace.staleNode")).as_element()
    assert stale_handle is not None
    click_offsets_ms = [click_time - race_evidence["readyAt"] for click_time in race_evidence["clickTimes"]]
    assert race_evidence["doubleClickCompleted"]
    assert len(click_offsets_ms) == 2
    assert click_offsets_ms[-1] <= 100, f"Second race click occurred {click_offsets_ms[-1]:.2f}ms after loading"
    logger.info(
        "Skeleton disappeared at %s; race double-click offsets_ms=%s replacements=%d",
        ready_timestamp,
        json.dumps([round(offset, 3) for offset in click_offsets_ms]),
        race_evidence["replacementCount"],
    )

    try:
      await stale_handle.click(timeout=800)
    except PlaywrightError as error:
        message = str(error)
        logger.warning("Race interaction failure attempt=1 error=%s", message)
        if "not attached" not in message.lower() and "detached" not in message.lower():
            raise
    else:
        pytest.fail("Expected the replaced selector to interrupt the Playwright interaction")

    recovered = False
    for attempt in range(2, MAX_RETRY_ATTEMPTS + 1):
        target = await first_size.element_handle()
        try:
            if target is None:
                raise PlaywrightError("Reacquired size selector is missing")
            await target.click(timeout=800)
            logger.info("Circuit-breaker attempt=%d recovered by clicking reacquired selector", attempt)
            recovered = True
            break
        except PlaywrightError as error:
            message = str(error)
            logger.warning("Race interaction failure attempt=%d error=%s", attempt, message)
            if "not attached" not in message.lower() and "detached" not in message.lower():
                raise
            if attempt == MAX_RETRY_ATTEMPTS:
                logger.critical("Circuit-breaker exhausted after %d attempts", MAX_RETRY_ATTEMPTS)
                raise
            logger.info("Recovery attempt=%d: reacquiring size selector before retry", attempt + 1)

    assert recovered, f"Size selector not recovered in {MAX_RETRY_ATTEMPTS} attempts"
    assert race_evidence["replacementCount"] == 1
    assert race_evidence["clickTimes"]

    await first_size.select_option("M")
    await page.locator("[data-add-to-cart='trail-runner']").click()
    await page.locator("#product-status").get_by_text("added to your cart").wait_for(state="visible", timeout=3000)
    await page.get_by_role("link", name="Cart").click()
    await page.wait_for_url("**/cart")
    await wait_for_dom_state(page, "cart-loaded")
    await page.locator(".cart-item").first.wait_for(state="visible")

    before_state = await page.locator(".cart-item").first.evaluate(
        """row => ({
          productId: row.dataset.productId,
          size: row.dataset.size,
          quantity: Number(row.dataset.quantity),
          itemText: row.innerText,
          totalText: document.querySelector('#cart-total').textContent,
          canvas: document.querySelector('#cart-summary-canvas').toDataURL(),
          canvasLabel: document.querySelector('#cart-summary-canvas').getAttribute('aria-label')
        })"""
    )
    before_screenshot = SCREENSHOTS_DIR / f"{RUN_ID}_cart-before-corruption.png"
    await page.screenshot(path=str(before_screenshot), full_page=True)
    logger.info("Pre-corruption screenshot saved: %s", before_screenshot.name)

    await page.evaluate(
        """() => {
          window.__cartDomChanges = [];
          const observer = new MutationObserver(records => {
            for (const record of records) {
              window.__cartDomChanges.push({
                type: record.type,
                target: record.target.id || record.target.className || record.target.nodeName,
                at: new Date().toISOString()
              });
            }
          });
          observer.observe(document.querySelector('#cart-root'), {
            attributes: true, childList: true, characterData: true, subtree: true
          });
        }"""
    )

    async def corrupt_quantity_response(route):
        intercepted_at = datetime.now(timezone.utc).isoformat()
        response = await route.fetch()
        original = await response.json()
        corrupted = deepcopy(original)
        corrupted["items"][0]["quantity"] = 1.5
        corrupted["items"][0]["unit_price"] = "not-a-price"
        logger.info(
            "Cart response intercepted at=%s request=%s status=%d original_json=%s modified_json=%s",
            intercepted_at,
            route.request.url,
            response.status,
            json.dumps(original, sort_keys=True),
            json.dumps(corrupted, sort_keys=True),
        )
        await route.fulfill(status=response.status, content_type="application/json", json=corrupted)
        fulfilled_at = datetime.now(timezone.utc).isoformat()
        interception["cart_intercepted_at"] = intercepted_at
        interception["cart_fulfilled_at"] = fulfilled_at
        logger.info("Corrupted cart response fulfilled at=%s", fulfilled_at)

    await page.route("**/api/cart/quantity", corrupt_quantity_response)
    await page.locator("[data-quantity-increment]").first.click()
    await wait_for_dom_state(page, "cart-error")
    after_screenshot = SCREENSHOTS_DIR / f"{RUN_ID}_cart-after-corruption.png"
    await page.screenshot(path=str(after_screenshot), full_page=True)
    logger.info("Post-corruption screenshot saved: %s", after_screenshot.name)

    after_state = await page.locator(".cart-item").first.evaluate(
        """row => ({
          productId: row.dataset.productId,
          size: row.dataset.size,
          quantity: Number(row.dataset.quantity),
          itemText: row.innerText,
          totalText: document.querySelector('#cart-total').textContent,
          canvas: document.querySelector('#cart-summary-canvas').toDataURL(),
          canvasLabel: document.querySelector('#cart-summary-canvas').getAttribute('aria-label')
        })"""
    )
    alert_text = await page.locator("#cart-error").inner_text()
    dom_changes = await page.evaluate("() => window.__cartDomChanges")
    canvas_pixels = await page.locator("#cart-summary-canvas").evaluate(
        """canvas => {
          const context = canvas.getContext('2d');
          const pixels = context.getImageData(0, 0, canvas.width, canvas.height).data;
          let colored = 0;
          for (let index = 0; index < pixels.length; index += 4) {
            if (pixels[index] < 245 || pixels[index + 1] < 245 || pixels[index + 2] < 245) colored += 1;
          }
          return colored;
        }"""
    )
    safe_fallback = (
        "quantity" in alert_text
        and "unit_price" in alert_text
        and "not-a-price" not in await page.locator("body").inner_text()
        and after_state["quantity"] == before_state["quantity"]
        and after_state["itemText"] == before_state["itemText"]
        and after_state["totalText"] == before_state["totalText"]
        and after_state["canvas"] == before_state["canvas"]
        and bool(dom_changes)
        and canvas_pixels > 0
        and any("Cart response schema rejected" in message for message in console_errors)
        and not page_errors
    )
    classification = "SECURE_ERROR_BOUNDARY_FALLBACK" if safe_fallback else "HIGH-RISK SILENT FAILURE"
    logger.info("Cart corruption classification=%s", classification)
    if not safe_fallback:
        message = "HIGH-RISK SILENT FAILURE: corrupted cart response was not safely rejected"
        logger.critical(message)
        print(message, flush=True)
        pytest.fail(message)

    assert "Previous cart state was kept" in alert_text
    assert after_state["productId"] == before_state["productId"]
    assert after_state["size"] == before_state["size"]
    assert after_state["canvasLabel"] == before_state["canvasLabel"]
    assert canvas_pixels > 0
    assert interception.get("cart_intercepted_at")
    assert interception.get("cart_fulfilled_at")
    assert "not-a-price" not in await page.locator("body").inner_text()
