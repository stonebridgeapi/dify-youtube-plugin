from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from apify_api import MAX_INPUTS, VIDEO_DETAILS_ACTOR, ApifyApiError, clamp_int, run_actor, split_inputs


class YoutubeVideoDetailsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        videos = split_inputs(tool_parameters.get("videos"))
        if not videos:
            yield self.create_text_message("Please provide at least one YouTube video link or video ID.")
            return
        if len(videos) > MAX_INPUTS:
            yield self.create_text_message(f"Please provide at most {MAX_INPUTS} links or IDs per call.")
            return

        include_transcripts = bool(tool_parameters.get("include_transcripts"))
        actor_input = {
            "videos": videos,
            "maxVideosPerSource": clamp_int(tool_parameters.get("max_videos"), 10, 1, 100),
            "includeTranscripts": include_transcripts,
        }

        try:
            rows = run_actor(VIDEO_DETAILS_ACTOR, actor_input, self.runtime.credentials["apify_api_token"].strip())
        except ApifyApiError as e:
            yield self.create_text_message(str(e))
            return

        if not rows:
            yield self.create_text_message("No videos were found for this input.")
            return

        parts = []
        for row in rows:
            yield self.create_json_message(row)
            parts.append(format_video(row, include_transcripts))
        yield self.create_text_message("\n\n".join(parts))


def format_video(row: dict[str, Any], include_transcript: bool) -> str:
    if row.get("status") != "ok":
        reason = row.get("error") or row.get("status") or "not available"
        return f"## {row.get('input') or row.get('videoId', '')}\nNot available: {reason}"
    lines = [f"## {row.get('title', '')}", str(row.get("url", ""))]
    facts = [
        ("Channel", row.get("channelName")),
        ("Subscribers", row.get("channelSubscriberCountText")),
        ("Published", row.get("publishDate")),
        ("Duration", row.get("durationText")),
        ("Views", row.get("viewCount")),
        ("Likes", row.get("likeCount")),
        ("Comments", row.get("commentCountText") or row.get("commentCount")),
    ]
    lines += [f"{label}: {value}" for label, value in facts if value not in (None, "")]
    if row.get("description"):
        lines.append(f"Description:\n{row['description']}")
    if include_transcript:
        if row.get("transcriptStatus") == "ok":
            lines.append(f"Transcript:\n{row.get('transcript', '')}")
        else:
            lines.append("Transcript: not available")
    return "\n".join(lines)
