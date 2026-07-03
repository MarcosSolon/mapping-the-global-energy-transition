"""Small HTTP helpers based on the Python standard library."""

from __future__ import annotations

import json
import ssl
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from src.configuration import settings


class DownloadError(RuntimeError):
    """Raised when an HTTP download fails."""


def ssl_context() -> ssl.SSLContext:
    """Return a verified SSL context using the system CA bundle when needed."""
    default_paths = ssl.get_default_verify_paths()
    if default_paths.cafile:
        return ssl.create_default_context()
    system_ca_bundle = Path("/etc/ssl/cert.pem")
    if system_ca_bundle.exists():
        return ssl.create_default_context(cafile=str(system_ca_bundle))
    return ssl.create_default_context()


def build_url(url: str, params: dict[str, Any] | None = None) -> str:
    """Append query parameters to a URL."""
    if not params:
        return url
    query = urlencode(params, doseq=True)
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}{query}"


def request_bytes(
    url: str,
    params: dict[str, Any] | None = None,
    method: str = "GET",
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    attempts: int = settings.HTTP_RETRY_ATTEMPTS,
) -> bytes:
    """Request bytes from a URL with retry, timeout, and user agent."""
    full_url = build_url(url, params)
    request_headers = {"User-Agent": settings.HTTP_USER_AGENT}
    request_headers.update(headers or {})

    last_error: Exception | None = None
    context = ssl_context()
    for attempt in range(1, attempts + 1):
        request = Request(full_url, data=body, headers=request_headers, method=method)
        try:
            with urlopen(request, timeout=settings.HTTP_TIMEOUT_SECONDS, context=context) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < attempts:
                time.sleep(settings.HTTP_RETRY_BACKOFF_SECONDS * attempt)

    if isinstance(last_error, HTTPError):
        raise DownloadError(f"HTTP {last_error.code} while downloading {full_url}") from last_error
    raise DownloadError(f"Network error while downloading {full_url}: {last_error}") from last_error


def request_json(url: str, params: dict[str, Any] | None = None) -> Any:
    """Request and decode JSON from a URL."""
    content = request_bytes(url, params=params)
    try:
        return json.loads(content.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise DownloadError(f"Response from {url} was not valid JSON") from exc


def post_json_for_bytes(url: str, payload: Any) -> bytes:
    """POST JSON and return response bytes."""
    body = json.dumps(payload).encode("utf-8")
    return request_bytes(
        url,
        method="POST",
        body=body,
        headers={"Content-Type": "application/json"},
    )
