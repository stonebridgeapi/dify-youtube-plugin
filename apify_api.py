import re
from typing import Any

import requests

API_BASE_URL = "https://api.apify.com/v2"
USER_AGENT = "stonebridge-dify-plugin/0.1.0"

TRANSCRIPT_ACTOR = "stonebridgeapi~youtube-transcript-api"
SEARCH_ACTOR = "stonebridgeapi~youtube-search-scraper"
COMMENTS_ACTOR = "stonebridgeapi~youtube-comments-scraper"
VIDEO_DETAILS_ACTOR = "stonebridgeapi~youtube-video-details-scraper"
CHANNEL_ACTOR = "stonebridgeapi~youtube-channel-scraper"

# Apify waits up to 300 seconds for a synchronous run. The run itself is stopped after
# RUN_TIMEOUT_SECONDS so that it cannot keep running (and charging) after the wait ends.
RUN_TIMEOUT_SECONDS = 290
HTTP_TIMEOUT = (15, 320)
MAX_INPUTS = 50


class ApifyApiError(RuntimeError):
    """An Apify API or transport error with a message that is safe to show the user."""


def run_actor(actor: str, actor_input: dict[str, Any], token: str) -> list[dict[str, Any]]:
    """Run an Actor on Apify, wait for it to finish, and return its dataset items."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/acts/{actor}/run-sync-get-dataset-items",
            params={"timeout": RUN_TIMEOUT_SECONDS},
            json=actor_input,
            headers={"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT},
            timeout=HTTP_TIMEOUT,
        )
    except requests.RequestException as e:
        raise ApifyApiError(f"Could not reach the Apify API: {type(e).__name__}") from e
    if not response.ok:
        raise ApifyApiError(build_error_message(response))
    try:
        items = response.json()
    except ValueError as e:
        raise ApifyApiError("The Apify API returned a response that is not JSON.") from e
    if not isinstance(items, list):
        raise ApifyApiError("The Apify API returned an unexpected response.")
    return [item for item in items if isinstance(item, dict)]


def check_token(token: str) -> None:
    """Check an Apify API token by reading the account it belongs to. This starts no run and costs nothing."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/users/me",
            headers={"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT},
            timeout=15,
        )
    except requests.RequestException as e:
        raise ApifyApiError(f"Could not reach the Apify API: {type(e).__name__}") from e
    if not response.ok:
        raise ApifyApiError(build_error_message(response))


def build_error_message(response: requests.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        body = {}
    error = body.get("error") if isinstance(body, dict) else None
    message = error.get("message", "") if isinstance(error, dict) else ""
    if response.status_code == 401:
        message = message or "The Apify API token is not valid."
    elif response.status_code == 408:
        message = "The run took too long. Ask for fewer videos or results."
    label = f"Apify API error ({response.status_code})"
    return f"{label}: {message}" if message else label


def split_inputs(value: Any) -> list[str]:
    """Split a text field with one or more links, IDs or handles separated by commas or new lines."""
    if isinstance(value, list):
        parts = [str(v) for v in value]
    else:
        parts = re.split(r"[\n,]+", str(value or ""))
    seen: list[str] = []
    for part in parts:
        part = part.strip()
        if part and part not in seen:
            seen.append(part)
    return seen


def clamp_int(value: Any, default: int, low: int, high: int) -> int:
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        return default
    return max(low, min(number, high))
