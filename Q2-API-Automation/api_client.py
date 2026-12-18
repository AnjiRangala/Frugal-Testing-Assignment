"""Requests-based client and deterministic update request preparation."""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import requests


@dataclass(frozen=True)
class PreparedUpdate:
    body: bytes
    idempotency_key: str
    timestamp: str


def serialize_json(payload: dict[str, Any]) -> bytes:
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def prepare_update(payload: dict[str, Any]) -> PreparedUpdate:
    body = serialize_json(payload)
    timestamp = datetime.now().astimezone().isoformat(timespec="microseconds")
    digest_input = body + b"\n" + timestamp.encode("utf-8")
    idempotency_key = hashlib.sha256(digest_input).hexdigest()
    return PreparedUpdate(body=body, idempotency_key=idempotency_key, timestamp=timestamp)


class ApiClient:
    def __init__(self, base_url: str = "http://127.0.0.1:5000", session: requests.Session | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = session or requests.Session()

    def authenticate(self, username: str = "test-user", password: str = "test-password") -> str:
        response = self.session.post(
            f"{self.base_url}/auth",
            json={"username": username, "password": password},
            timeout=3,
        )
        response.raise_for_status()
        return response.json()["token"]

    def create_booking(self, booking: dict[str, Any], token: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/booking",
            json=booking,
            headers={"Authorization": f"Bearer {token}"},
            timeout=3,
        )

    def get_booking(self, booking_id: str, token: str) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/booking/{booking_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=3,
        )

    def update_booking(
        self,
        booking_id: str,
        prepared: PreparedUpdate,
        token: str | None,
    ) -> requests.Response:
        headers = {"Content-Type": "application/json", "X-Idempotency-Key": prepared.idempotency_key}
        if token is not None:
            headers["Authorization"] = f"Bearer {token}"
        return self.session.put(
            f"{self.base_url}/booking/{booking_id}",
            data=prepared.body,
            headers=headers,
            timeout=3,
        )


def report_unexpected_authorized_replay(response: requests.Response) -> None:
    if response.status_code == 200:
        message = "HIGH-RISK authorization failure: unauthenticated replay returned HTTP 200"
        logging.getLogger("api_automation").critical(message)
        print(message, flush=True)