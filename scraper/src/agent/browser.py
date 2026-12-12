"""
Browser Agent module.
Handles HTTP requests, header management, and automatic retries via FlareSolverr.
"""
import json
import re

from curl_cffi import requests
from curl_cffi.requests.exceptions import HTTPError

from .cookies import get_cookies_headers, save_cookies_from_response
from .flaresolverr import extract_json_text, format_cookies, solve_request

# Status codes that are worth escalating to a real browser via FlareSolverr
# (403 = Cloudflare block, 429 = rate limited, 503 = challenge/unavailable).
_RECOVERABLE_STATUSES = {403, 429, 503}


class FlareSolverrResponse:
    """Minimal stand-in for a curl_cffi Response backed by FlareSolverr output."""

    def __init__(self, solution: dict):
        self._solution = solution
        self.status_code = int(solution.get("status") or 0)
        self.text = solution.get("response") or ""
        self.headers = solution.get("headers") or {}
        self.url = solution.get("url", "")
        self.reason = ""

    @property
    def content(self) -> bytes:
        return self.text.encode("utf-8", errors="replace")

    def _body_snippet(self, limit: int = 300) -> str:
        """Compact one-line snippet of the body for error messages."""
        text = re.sub(r"\s+", " ", self.text or "").strip()
        if not text:
            return "<empty body>"
        return text[:limit] + ("..." if len(text) > limit else "")

    def json(self):
        body = extract_json_text(self.text)
        try:
            return json.loads(body)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                "FlareSolverr returned a non-JSON body "
                f"(status={self.status_code}): {self._body_snippet()}",
                e.doc,
                e.pos,
            ) from e

    def raise_for_status(self) -> None:
        if 400 <= self.status_code < 600:
            raise HTTPError(
                f"HTTP Error {self.status_code}: {self._body_snippet(200)}", 0, self
            )


def request(method: str, url: str, **kwargs):
    """
    Make a request, falling back to FlareSolverr when Cloudflare blocks us.

    Strategy:
    1. Fast path: try with curl_cffi (impersonate Chrome) using cached cookies.
    2. If blocked (403/429/503): let FlareSolverr load the ACTUAL url in a real
       browser and reuse its response.

    Replaying homepage cookies into curl_cffi is unreliable because the
    `cf_clearance` cookie is bound to the browser fingerprint/IP that solved the
    challenge. Solving the real URL in a real browser avoids that mismatch.
    """
    config = get_cookies_headers()

    if "headers" not in kwargs:
        kwargs["headers"] = {}

    # Merge cached Cookie & User-Agent into the request headers.
    for key, value in config.items():
        if value:
            kwargs["headers"][key] = value

    # Default to chrome impersonation.
    if "impersonate" not in kwargs:
        kwargs["impersonate"] = "chrome"

    try:
        # 1. Fast path
        response = requests.request(method, url, **kwargs)
        if response.status_code not in _RECOVERABLE_STATUSES:
            return response
        print(
            f"Got {response.status_code} for {url}. "
            "Retrying via FlareSolverr (real browser)..."
        )
    except Exception as e:
        print(f"Request failed ({e}). Retrying via FlareSolverr...")

    # 2. Recovery: fetch the actual URL through a real browser.
    solution = solve_request(url, method=method)
    if solution:
        # Persist any freshly issued cookies/UA for future fast-path requests.
        # Empty values are ignored so we never wipe a still-valid cf_clearance.
        save_cookies_from_response(
            {
                "cookies": format_cookies(solution.get("cookies", [])),
                "user_agent": solution.get("userAgent", ""),
            }
        )
        return FlareSolverrResponse(solution)

    # 3. Last resort: one plain retry so the caller gets a normal Response/error.
    print("FlareSolverr unavailable; returning last direct response.")
    return requests.request(method, url, **kwargs)
