"""Small Infrai transport used by the example service."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


@dataclass(frozen=True)
class Delivery:
    message_id: str
    metadata: dict[str, Any]


class InfraiSms:
    """The only network boundary; callers work with a domain-shaped result."""

    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.key = key or os.environ.get("INFRAI_API_KEY")
        if not self.key:
            raise ValueError("INFRAI_API_KEY is required")
        self.base_url = base_url.rstrip("/")

    def _request(self, payload: object) -> Delivery:
        request = Request(
            f"{self.base_url}/v1/sms/batch/send",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method="POST",
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                raw = error.read()
                if status == 429 and attempt < 2:
                    retry_after = error.headers.get("Retry-After")
                    time.sleep(float(retry_after) if retry_after else 2**attempt)
                    continue
                if status >= 500:
                    raise InfraiError("transport", error.reason, status) from error
                raise InfraiError("http", raw.decode("utf-8", "replace"), status) from error
            except URLError as error:
                raise InfraiError("transport", str(error.reason), 0) from error

            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "request_rejected")), error, status)
            data = envelope.get("data") or {}
            return Delivery(str(data.get("message_id", "")), envelope.get("metadata") or {})
        raise InfraiError("rate_limited", "retry budget exhausted", 429)

    def send_batch(self, payload: object) -> Delivery:
        return self._request(payload)


class _SmsNamespace:
    def __init__(self, client: InfraiSms):
        self.client = client

    def batch(self, payload: object) -> Delivery:
        return self.client.send_batch(payload)


class _InfraiNamespace:
    def __init__(self, client: InfraiSms):
        self.sms = _SmsNamespace(client)


def infrai_client() -> _InfraiNamespace:
    return _InfraiNamespace(InfraiSms())
