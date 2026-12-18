from __future__ import annotations

import logging
import os
import time
from typing import Any

import pytest

from api_client import ApiClient, PreparedUpdate, prepare_update, serialize_json, report_unexpected_authorized_replay

logger = logging.getLogger("api_automation")
BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:5000")
SAMPLE_BOOKING = {
    "firstname": "Anji",
    "lastname": "Rangala",
    "totalprice": 125,
    "depositpaid": True,
    "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-14"},
    "additionalneeds": "Synthetic test data",
}
UPDATED_BOOKING = {
    "firstname": "Anji",
    "lastname": "Rangala",
    "totalprice": 175,
    "depositpaid": True,
    "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-15"},
    "additionalneeds": "Updated synthetic test data",
}


@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient(BASE_URL)


@pytest.fixture(scope="session")
def token(api: ApiClient) -> str:
    return api.authenticate()


def create_booking(api: ApiClient, token: str, booking: dict[str, Any] | None = None) -> tuple[str, dict[str, Any]]:
    expected = booking or SAMPLE_BOOKING
    response = api.create_booking(expected, token)
    assert response.status_code == 201, response.text
    body = response.json()
    booking_id = body["bookingid"]
    assert isinstance(booking_id, str) and booking_id
    assert body["booking"] == expected
    logger.info(
        "POST /booking status=%d dynamically_extracted_booking_id=%s",
        response.status_code,
        booking_id,
    )
    return booking_id, expected


def test_api_root_lists_local_endpoints(api: ApiClient) -> None:
    response = api.session.get(f"{api.base_url}/", timeout=3)
    payload = response.json()

    assert response.status_code == 200
    assert payload["service"] == "Q2 local booking API"
    assert payload["status"] == "ok"
    assert payload["endpoints"]["authenticate"] == {"method": "POST", "path": "/auth"}
    assert payload["endpoints"]["create_booking"] == {"method": "POST", "path": "/booking"}


def test_valid_booking_creation(api: ApiClient, token: str) -> None:
    booking_id, expected = create_booking(api, token)
    fetched = api.get_booking(booking_id, token)
    assert fetched.status_code == 200
    assert fetched.json() == expected


def test_dynamic_chaining_authorized_update_and_unauthorized_replay(api: ApiClient, token: str) -> None:
    booking_id, _ = create_booking(api, token)
    prepared = prepare_update(UPDATED_BOOKING)
    logger.info(
        "Prepared update timestamp=%s raw_body=%s X-Idempotency-Key=%s",
        prepared.timestamp,
        prepared.body.decode("utf-8"),
        prepared.idempotency_key,
    )

    first_response = api.update_booking(booking_id, prepared, token)
    assert first_response.status_code == 200, first_response.text
    assert first_response.json() == UPDATED_BOOKING
    logger.info("Authorized PUT /booking/%s status=%d", booking_id, first_response.status_code)
    completed_at = time.monotonic()
    updated_version = first_response.headers["X-Booking-Version"]

    replay_response = api.update_booking(booking_id, prepared, None)
    elapsed = time.monotonic() - completed_at
    logger.info("Unauthenticated exact replay elapsed_seconds=%.6f status=%d", elapsed, replay_response.status_code)
    report_unexpected_authorized_replay(replay_response)

    assert elapsed < 0.5, f"Replay took {elapsed:.3f}s; expected less than 500ms"
    assert replay_response.status_code in (401, 403), replay_response.text
    assert replay_response.json().get("error") == "Authentication required"
    assert replay_response.json() != first_response.json(), "Unauthorized replay exposed cached response data"

    current = api.get_booking(booking_id, token)
    assert current.status_code == 200
    assert current.json() == UPDATED_BOOKING
    assert current.headers["X-Booking-Version"] == updated_version


def test_authorized_duplicate_does_not_repeat_mutation(api: ApiClient, token: str) -> None:
    booking_id, _ = create_booking(api, token)
    prepared = prepare_update(UPDATED_BOOKING)
    first = api.update_booking(booking_id, prepared, token)
    duplicate = api.update_booking(booking_id, prepared, token)
    current = api.get_booking(booking_id, token)

    assert first.status_code == duplicate.status_code == 200
    assert duplicate.json() == first.json() == UPDATED_BOOKING
    assert duplicate.headers["X-Booking-Version"] == first.headers["X-Booking-Version"]
    assert current.headers["X-Booking-Version"] == first.headers["X-Booking-Version"]


def test_same_idempotency_key_with_different_body_conflicts(api: ApiClient, token: str) -> None:
    booking_id, _ = create_booking(api, token)
    original = prepare_update(UPDATED_BOOKING)
    first = api.update_booking(booking_id, original, token)
    conflicting_payload = {**UPDATED_BOOKING, "totalprice": 999}
    conflicting = PreparedUpdate(
        body=serialize_json(conflicting_payload),
        idempotency_key=original.idempotency_key,
        timestamp=original.timestamp,
    )
    conflict = api.update_booking(booking_id, conflicting, token)
    current = api.get_booking(booking_id, token)

    assert first.status_code == 200
    assert conflict.status_code == 409
    assert current.json() == UPDATED_BOOKING
    assert current.headers["X-Booking-Version"] == first.headers["X-Booking-Version"]


def test_missing_authentication_is_rejected(api: ApiClient) -> None:
    prepared = prepare_update(UPDATED_BOOKING)
    response = api.update_booking("synthetic-booking-id", prepared, None)
    assert response.status_code == 401
    assert response.json() == {"error": "Authentication required"}


def test_invalid_booking_id_is_not_found(api: ApiClient, token: str) -> None:
    response = api.update_booking("invalid-booking-id", prepare_update(UPDATED_BOOKING), token)
    assert response.status_code == 404


def test_missing_idempotency_key_is_rejected(api: ApiClient, token: str) -> None:
    booking_id, _ = create_booking(api, token)
    response = api.session.put(
        f"{api.base_url}/booking/{booking_id}",
        data=serialize_json(UPDATED_BOOKING),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        timeout=3,
    )
    assert response.status_code == 400
    assert "idempotency" in response.json()["error"].lower()


def test_invalid_authentication_does_not_disclose_booking(api: ApiClient) -> None:
    response = api.session.get(
        f"{api.base_url}/booking/anything",
        headers={"Authorization": "Bearer invalid-test-token"},
        timeout=3,
    )
    assert response.status_code == 401
    assert response.json() == {"error": "Authentication required"}