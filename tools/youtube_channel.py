from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from apify_api import CHANNEL_ACTOR, MAX_INPUTS, ApifyApiError, clamp_int, run_actor, split_inputs


class YoutubeChannelTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        channels = split_inputs(tool_parameters.get("channels"))
        search_query = (tool_parameters.get("search_query") or "").strip()
        if not channels and not search_query:
            yield self.create_text_message("Please provide a channel link or handle, or a search query.")
            return
        if len(channels) > MAX_INPUTS:
            yield self.create_text_message(f"Please provide at most {MAX_INPUTS} channels per call.")
            return

        include_latest = bool(tool_parameters.get("include_latest_videos"))
        actor_input: dict[str, Any] = {
            "channels": channels,
            "searchQueries": [search_query] if search_query else [],
            "maxChannelsPerQuery": clamp_int(tool_parameters.get("max_channels"), 10, 1, 50),
            "includeLatestVideos": include_latest,
            "maxLatestVideos": 10,
        }

        try:
            rows = run_actor(CHANNEL_ACTOR, actor_input, self.runtime.credentials["apify_api_token"].strip())
        except ApifyApiError as e:
            yield self.create_text_message(str(e))
            return

        if not rows:
            yield self.create_text_message("No channels were found for this input.")
            return

        parts = []
        for row in rows:
            yield self.create_json_message(row)
            parts.append(format_channel(row))
        yield self.create_text_message("\n\n".join(parts))


def format_channel(row: dict[str, Any]) -> str:
    if row.get("status") != "ok":
        reason = row.get("error") or row.get("status") or "not available"
        return f"## {row.get('foundBy', '')}\nNot available: {reason}"
    lines = [f"## {row.get('title', '')} ({row.get('handle') or row.get('channelId', '')})", str(row.get("url", ""))]
    facts = [
        ("Subscribers", row.get("subscriberCountText") or row.get("subscriberCount")),
        ("Videos", row.get("videoCount")),
        ("Total views", row.get("viewCount")),
        ("Joined", row.get("joinedDate")),
        ("Country", row.get("country")),
    ]
    lines += [f"{label}: {value}" for label, value in facts if value not in (None, "")]
    if row.get("description"):
        lines.append(f"Description: {row['description']}")
    videos = row.get("latestVideos") or []
    if videos:
        lines.append("Latest videos:")
        for video in videos:
            if isinstance(video, dict):
                lines.append(f"- {video.get('title', '')} {video.get('url', '')}".rstrip())
    return "\n".join(lines)
