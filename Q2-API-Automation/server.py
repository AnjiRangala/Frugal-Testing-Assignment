"""Local demonstration booking API; not a production authentication service."""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
import uuid
from collections import OrderedDict
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from flask import Flask, jsonify, make_response, request

TEST_TOKEN = "local-demo-token-do-not-use-in-production"
TEST_USERNAME = "test-user"
TEST_PASSWORD = "test-password"
IDEMPOTENCY_TTL_SECONDS = 120
IDEMPOTENCY_MAX_ENTRIES = 2048


@dataclass
class CachedResponse:
    payload_digest: str
    body: dict[str, Any]
    status: int
    version: int
    expires_at: float


class BookingStore:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.bookings: dict[str, dict[str, Any]] = {}
        self.idempotency: OrderedDict[tuple[str, str, str, str], CachedResponse] = OrderedDict()

    def purge_expired(self, now: float) -> None:
        expired = [key for key, value in self.idempotency.items() if value.expires_at <= now]
        for key in expired:
            self.idempotency.pop(key, None)


def create_app() -> Flask:
    app = Flask(__name__)
    store = BookingStore()
    app.extensions["booking_store"] = store

    def error(message: str, status: int):
        return jsonify({"error": message}), status

    def authenticated_principal() -> str | None:
        authorization = request.headers.get("Authorization", "")
        scheme, _, supplied_token = authorization.partition(" ")
        if scheme.lower() == "bearer" and supplied_token and supplied_token == TEST_TOKEN:
            return "local-test-principal"
        return None

    @app.get("/")
    def api_index():
        return jsonify(
            {
                "service": "Q2 local booking API",
                "status": "ok",
                "endpoints": {
                    "authenticate": {"method": "POST", "path": "/auth"},
                    "create_booking": {"method": "POST", "path": "/booking"},
                    "get_booking": {"method": "GET", "path": "/booking/<booking_id>"},
                    "update_booking": {"method": "PUT", "path": "/booking/<booking_id>"},
                },
            }
        )

    @app.post("/auth")
    def authenticate():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("JSON object required", 400)
        if data.get("username") != TEST_USERNAME or data.get("password") != TEST_PASSWORD:
            return error("Invalid credentials", 401)
        return jsonify({"token": TEST_TOKEN, "token_type": "Bearer"}), 200

    @app.post("/booking")
    def create_booking():
        principal = authenticated_principal()
        if principal is None:
            return error("Authentication required", 401)
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not data:
            return error("Non-empty JSON object required", 400)

        booking_id = uuid.uuid4().hex
        with store.lock:
            store.bookings[booking_id] = {"details": deepcopy(data), "version": 1}
        response = make_response(jsonify({"bookingid": booking_id, "booking": data}), 201)
        response.headers["X-Booking-Version"] = "1"
        return response

    @app.get("/booking/<booking_id>")
    def get_booking(booking_id: str):
        if authenticated_principal() is None:
            return error("Authentication required", 401)
        with store.lock:
            booking = store.bookings.get(booking_id)
            if booking is None:
                return error("Booking not found", 404)
            response = make_response(jsonify(deepcopy(booking["details"])), 200)
            response.headers["X-Booking-Version"] = str(booking["version"])
            return response

    @app.put("/booking/<booking_id>")
    def update_booking(booking_id: str):
        # Authenticate before examining the idempotency cache to prevent replay disclosure.
        principal = authenticated_principal()
        if principal is None:
            return error("Authentication required", 401)

        raw_body = request.get_data(cache=True)
        try:
            update = json.loads(raw_body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return error("Valid JSON object required", 400)
        if not isinstance(update, dict) or not update:
            return error("Non-empty JSON object required", 400)

        idempotency_key = request.headers.get("X-Idempotency-Key", "")
        if not re.fullmatch(r"[a-fA-F0-9]{64}", idempotency_key):
            return error("A SHA-256 X-Idempotency-Key is required", 400)

        cache_key = (principal, booking_id, request.method, idempotency_key)
        payload_digest = hashlib.sha256(raw_body).hexdigest()
        now = time.monotonic()
        with store.lock:
            store.purge_expired(now)
            cached = store.idempotency.get(cache_key)
            if cached is not None:
                if cached.payload_digest != payload_digest:
                    return error("Idempotency key conflicts with a different request body", 409)
                response = make_response(jsonify(deepcopy(cached.body)), cached.status)
                response.headers["X-Booking-Version"] = str(cached.version)
                return response

            booking = store.bookings.get(booking_id)
            if booking is None:
                return error("Booking not found", 404)
            booking["details"].update(update)
            booking["version"] += 1
            response_body = deepcopy(booking["details"])
            version = booking["version"]
            store.idempotency[cache_key] = CachedResponse(
                payload_digest=payload_digest,
                body=response_body,
                status=200,
                version=version,
                expires_at=now + IDEMPOTENCY_TTL_SECONDS,
            )
            while len(store.idempotency) > IDEMPOTENCY_MAX_ENTRIES:
                store.idempotency.popitem(last=False)

        response = make_response(jsonify(response_body), 200)
        response.headers["X-Booking-Version"] = str(version)
        return response

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("API_HOST", "127.0.0.1"),
        port=int(os.environ.get("API_PORT", "5000")),
        threaded=True,
        debug=False,
    )