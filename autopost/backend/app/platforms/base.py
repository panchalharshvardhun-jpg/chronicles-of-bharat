from __future__ import annotations

import httpx


class PlatformError(Exception):
    """Base class. `retryable` decides whether the worker retries with backoff."""

    retryable = False

    def __init__(self, message: str, *, status: int | None = None, payload: object | None = None):
        super().__init__(message)
        self.status = status
        self.payload = payload


class TransientError(PlatformError):
    """Network trouble, 5xx, rate limits: retried automatically."""

    retryable = True


class QuotaExceeded(TransientError):
    """Daily quota or publishing limit reached: retried later (next window)."""


class AuthError(PlatformError):
    """Token revoked/expired and cannot be refreshed: the account must be reconnected."""


class PermanentError(PlatformError):
    """Bad request, wrong channel, rejected media...: not retried."""


class ConfigError(PlatformError):
    """Missing client id/secret etc."""


def http_client(timeout: float = 60.0) -> httpx.Client:
    return httpx.Client(timeout=httpx.Timeout(timeout, connect=20.0), follow_redirects=False)


def raise_for_network(exc: httpx.HTTPError) -> None:
    raise TransientError(f"Network error: {exc}") from exc
