"""Run each tool once against the real Apify API.

Usage: APIFY_TOKEN=... python scripts/live_check.py
The token is read from the environment and is never printed. Expected cost is about $0.01.
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

from provider.stonebridge_youtube import StonebridgeYoutubeProvider  # noqa: E402
from tools.youtube_channel import YoutubeChannelTool  # noqa: E402
from tools.youtube_comments import YoutubeCommentsTool  # noqa: E402
from tools.youtube_search import YoutubeSearchTool  # noqa: E402
from tools.youtube_transcript import YoutubeTranscriptTool  # noqa: E402
from tools.youtube_video_details import YoutubeVideoDetailsTool  # noqa: E402

CASES = [
    (
        YoutubeTranscriptTool,
        {"videos": "https://www.youtube.com/watch?v=jNQXAC9IVRw, xxxxxxxxxxx", "output_format": "text"},
    ),
    (YoutubeSearchTool, {"query": "dify workflow tutorial", "max_results": 2}),
    (YoutubeCommentsTool, {"video": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "max_comments": 3}),
    (YoutubeVideoDetailsTool, {"videos": "https://youtu.be/jNQXAC9IVRw"}),
    (YoutubeChannelTool, {"channels": "@jawed", "include_latest_videos": True}),
]


def main() -> None:
    token = os.environ["APIFY_TOKEN"]
    credentials = {"apify_api_token": token}

    provider = StonebridgeYoutubeProvider()
    provider._validate_credentials(credentials)
    print("Authorize with the real token: accepted")
    try:
        provider._validate_credentials({"apify_api_token": "not-a-real-token"})
        print("Authorize with a wrong token: accepted (unexpected)")
    except ToolProviderCredentialValidationError as e:
        print(f"Authorize with a wrong token: rejected ({e})")

    for tool_cls, params in CASES:
        started = time.time()
        messages = list(tool_cls.from_credentials(credentials)._invoke(params))
        elapsed = time.time() - started
        rows = [m.message.json_object for m in messages if m.type.value == "json"]
        text = "".join(m.message.text for m in messages if m.type.value == "text")
        assert token not in text
        print(f"\n=== {tool_cls.__name__} {params} -> {len(rows)} json row(s), {len(text)} text chars, {elapsed:.1f}s")
        print(text[:600].encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
