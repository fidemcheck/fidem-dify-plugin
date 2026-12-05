"""Calls to the Fidem lookup API. The only host the plugin contacts is fidemcheck.com."""
from __future__ import annotations

import re
import time
from typing import Any, Callable, Optional

import httpx

API = "https://fidemcheck.com/api/v1/shop"
VERSION = "0.0.2"
CONNECT_TIMEOUT = 10.0
READ_TIMEOUT = 20.0
MAX_WAIT = 45.0
DEMO_DOMAIN = "tienda-demo.fidemcheck.com"

_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")


class FidemError(Exception):
    """An error safe to show: it never contains the API key."""


def clean_domain(value: Any) -> str:
    """Accept a bare domain or a URL and return the host in lower case. Refuse anything that is not a public domain name:
    no IP addresses, no localhost, no credentials, no ports."""
    text = str(value or "").strip().lower()
    if not text:
        raise FidemError("Give the shop's domain, for example shop.com.")
    if len(text) > 2048:
        raise FidemError("The domain is too long.")
    text = re.sub(r"^[a-z][a-z0-9+.-]*://", "", text)
    text = text.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if "@" in text:
        raise FidemError("Give the shop's domain without a user name or password.")
    text = text.split(":", 1)[0].rstrip(".")
    if text.startswith("www."):
        text = text[4:]
    labels = text.split(".")
    if len(text) > 253 or len(labels) < 2 or not all(_LABEL.match(x) for x in labels):
        raise FidemError(f"'{text}' is not a shop domain. Give one such as shop.com.")
    if labels[-1].isdigit():
        raise FidemError("Give the shop's domain name, not an IP address.")
    if labels[-1] in ("local", "internal", "localhost", "lan", "home", "corp", "test", "invalid", "example"):
        raise FidemError("Give a public shop domain.")
    return text


def _key(credentials: Optional[dict]) -> str:
    return str((credentials or {}).get("api_key") or "").strip()


def _get(domain: str, api_key: str) -> tuple[int, Any]:
    headers = {"Accept": "application/json", "User-Agent": f"dify-fidem/{VERSION}"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    try:
        r = httpx.get(API, params={"domain": domain}, headers=headers, follow_redirects=False,
                      timeout=httpx.Timeout(READ_TIMEOUT, connect=CONNECT_TIMEOUT))
    except httpx.HTTPError:
        raise FidemError("Could not reach fidemcheck.com. Try again in a moment.") from None
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, None


def lookup(domain: str, credentials: Optional[dict] = None, max_wait: float = MAX_WAIT,
           get: Callable[[str, str], tuple[int, Any]] = _get, sleep: Callable[[float], None] = time.sleep) -> dict:
    """Look up a shop. A domain Fidem has never seen can first answer lookup_status "in_progress": wait retry_after_seconds
    and ask again, up to max_wait, so the agent does not act on a partial answer."""
    api_key = _key(credentials)
    deadline = time.monotonic() + max_wait
    while True:
        status, body = get(domain, api_key)
        if status == 401:
            raise FidemError("Fidem did not accept the API key. Check it, or remove it to use the free lookup.")
        if status == 429:
            if isinstance(body, dict) and body.get("error") == "monthly_quota_exceeded":
                raise FidemError("This API key has used its checks for the month.")
            raise FidemError("Too many lookups from this connection today. Add a free Fidem API key or try tomorrow.")
        if not isinstance(body, dict):
            raise FidemError(f"Fidem answered with status {status} and no readable data. Try again in a moment.")
        if body.get("error"):
            detail = str(body.get("detail") or body.get("error"))
            if api_key:
                detail = detail.replace(api_key, "***")
            raise FidemError(f"Fidem could not check {domain}: {detail}")
        partial = body.get("lookup_status") in ("in_progress", "busy")
        try:
            wait = min(float(body.get("retry_after_seconds") or 15), 60.0)
        except (TypeError, ValueError):
            wait = 15.0
        if not partial or time.monotonic() + wait > deadline:
            return body
        sleep(wait)


def check_key(credentials: Optional[dict], get: Callable[[str, str], tuple[int, Any]] = _get) -> None:
    """With a key, one lookup of Fidem's fictitious demo shop confirms the key works. Without a key, nothing to check."""
    if not _key(credentials):
        return
    lookup(DEMO_DOMAIN, credentials, max_wait=0, get=get)


def summary(answer: dict) -> str:
    """One plain line for the model, before the full JSON."""
    domain = answer.get("domain", "")
    decision = answer.get("decision", "no_data")
    if decision == "verified" and answer.get("identity_verified") is True:
        line = f"{domain}: identity verified and signed by Fidem."
    elif decision == "fictitious_demo":
        line = f"{domain}: Fidem's fictitious demo shop. Never pay it."
    elif decision in ("revoked", "expired", "invalid_file"):
        line = f"{domain}: there was a verification and it no longer holds ({decision})."
    else:
        line = f"{domain}: identity not verified ({decision}). This is not a sign of fraud: most shops have not done it."
    lists = answer.get("phishing_lists")
    if isinstance(lists, dict) and lists.get("code") == "listed":
        line += " The domain is on an open list of active phishing sites: do not pay."
    if answer.get("lookup_status") in ("in_progress", "busy"):
        line += " The lookup had not finished: some facts may be missing."
    return line
