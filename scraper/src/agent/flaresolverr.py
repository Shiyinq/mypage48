import html
import os
import re
from typing import Dict, Optional

from curl_cffi import requests

FLARESOLVERR_URL = os.getenv("FLARESOLVERR_URL", "http://localhost:8191/v1")


def solve_request(
    url: str,
    proxy_url: str = FLARESOLVERR_URL,
    method: str = "GET",
    max_timeout: int = 60000,
) -> Optional[Dict]:
    """
    Ask FlareSolverr to perform the request for `url` in a real browser.

    Returns the `solution` dict (with `status`, `response`, `cookies`,
    `userAgent`, `headers`, `url`) on success, or None on failure.

    Solving the ACTUAL url (instead of the homepage) is important: the
    `cf_clearance` cookie is bound to the request context, so replaying
    homepage cookies into curl_cffi would still get blocked.
    """
    try:
        payload = {
            "cmd": "request.get" if method.upper() == "GET" else "request.post",
            "url": url,
            "maxTimeout": max_timeout,
        }

        response = requests.post(
            proxy_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=max_timeout / 1000 + 15,
        )
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"FlareSolverr connection failed: {e}")
        return None

    if data.get("status") != "ok":
        print(f"FlareSolverr error: {data.get('message') or data}")
        return None

    return data.get("solution") or {}


def get_cookies_via_flaresolverr(
    url: str, proxy_url: str = FLARESOLVERR_URL
) -> Optional[Dict[str, str]]:
    """Get fresh cookies + User-Agent for `url` via FlareSolverr."""
    solution = solve_request(url, proxy_url)
    if solution is None:
        return None
    return {
        "cookies": format_cookies(solution.get("cookies", [])),
        "user_agent": solution.get("userAgent", ""),
    }


def extract_json_text(text: str) -> str:
    """
    Extract the JSON payload from a browser response body.

    Chrome renders JSON responses inside an HTML wrapper, e.g.:
        <html><head>...</head><body><pre>{...}</pre></body></html>
    so we unwrap the <pre> tag and unescape HTML entities.
    """
    if not text:
        return ""
    match = re.search(r"<pre[^>]*>(.*?)</pre>", text, re.S | re.I)
    body = match.group(1) if match else text
    return html.unescape(body).strip()


def format_cookies(cookies_list: list) -> str:
    """Format a FlareSolverr cookies list into a Cookie header string."""
    parts = []
    for c in cookies_list:
        name = c.get("name")
        value = c.get("value")
        if name and value:
            parts.append(f"{name}={value}")
    return "; ".join(parts)
