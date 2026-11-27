"""Helpers for anonymous WebUntis access (public timetable without login).

Schools can enable a public timetable in WebUntis. The web and mobile apps
access it with the special user "#anonymous#": first the school is asked for
the app shared secret (fails if public access is disabled), then a session is
created via getUserData2017 with a fixed OTP. The resulting JSESSIONID works
with the JSON-RPC API like a normal session, but only for public data
(school years, classes, class timetables).
"""

from __future__ import annotations

import time
from typing import Any

import aiohttp
from webuntis import errors
from yarl import URL

ANONYMOUS_USER = "#anonymous#"
# The OTP is constant for the anonymous user
ANONYMOUS_OTP = 100170

ANONYMOUS_USER_AGENT = "home-assistant"


async def _rpc(
    client_session: aiohttp.ClientSession,
    server: str,
    school: str,
    method: str,
    version: str,
    params: list[dict[str, Any]],
    cookies: dict[str, str] | None = None,
) -> tuple[dict[str, Any], aiohttp.ClientResponse]:
    """Send a request to the internal JSON-RPC endpoint used by the apps."""
    url = f"https://{server}/WebUntis/jsonrpc_intern.do"
    body = {
        "id": "ha-webuntis-anonymous",
        "method": method,
        "params": params,
        "jsonrpc": "2.0",
    }
    async with client_session.post(
        url,
        params={"m": method, "school": school, "v": version},
        json=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": ANONYMOUS_USER_AGENT,
        },
        cookies=cookies,
        timeout=aiohttp.ClientTimeout(total=20),
    ) as response:
        response.raise_for_status()
        data = await response.json(content_type=None)

    error = data.get("error") if isinstance(data, dict) else None
    if error:
        message = error.get("message", error) if isinstance(error, dict) else error
        code = error.get("code", "") if isinstance(error, dict) else ""
        raise errors.NotLoggedInError(f"WebUntis RPC Error ({code}): {message}")

    return data, response


def _jsessionid(response: aiohttp.ClientResponse) -> str | None:
    """Return the JSESSIONID set by a response, if any."""
    if "JSESSIONID" in response.cookies:
        return response.cookies["JSESSIONID"].value
    for header in response.headers.getall("Set-Cookie", []):
        if "JSESSIONID=" in header:
            return header.split("JSESSIONID=")[1].split(";")[0].strip()
    return None


async def async_anonymous_login(
    server: str,
    school: str,
    client_session: aiohttp.ClientSession,
) -> str:
    """Open an anonymous session and return its JSESSIONID.

    Raises NotLoggedInError if the school has no public timetable.
    """
    # Checks whether the school allows public access. The server already
    # starts the session here and may not send the cookie again later.
    _, response = await _rpc(
        client_session,
        server,
        school,
        "getAppSharedSecret",
        "i3.5",
        [{"userName": ANONYMOUS_USER, "password": ""}],
    )
    jsessionid = _jsessionid(response)
    if not jsessionid:
        # The client session may have stored the cookie in its jar
        jar_cookie = client_session.cookie_jar.filter_cookies(
            URL(f"https://{server}/WebUntis/")
        ).get("JSESSIONID")
        if jar_cookie:
            jsessionid = jar_cookie.value

    data, response = await _rpc(
        client_session,
        server,
        school,
        "getUserData2017",
        "i2.2",
        [
            {
                "auth": {
                    "clientTime": int(time.time() * 1000),
                    "user": ANONYMOUS_USER,
                    "otp": ANONYMOUS_OTP,
                }
            }
        ],
        cookies={"JSESSIONID": jsessionid} if jsessionid else None,
    )

    # A new cookie replaces the one from the first request
    jsessionid = _jsessionid(response) or jsessionid

    if not jsessionid:
        result = data.get("result")
        if isinstance(result, dict):
            jsessionid = result.get("sessionId")

    if not jsessionid:
        raise errors.RemoteError(
            "WebUntis did not return a session for anonymous access"
        )

    return jsessionid
