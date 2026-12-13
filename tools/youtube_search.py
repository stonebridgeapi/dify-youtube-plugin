from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from apify_api import SEARCH_ACTOR, ApifyApiError, clamp_int, run_actor

UPLOAD_DATES = ("any", "hour", "today", "week", "month", "year")


class YoutubeSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = (tool_parameters.get("query") or "").strip()
        if not query:
            yield self.create_text_message("Please provide a search query.")
            return

        upload_date = tool_parameters.get("upload_date") or "any"
        if upload_date not in UPLOAD_DATES:
            upload_date = "any"
        include_transcripts = bool(tool_parameters.get("include_transcripts"))
        actor_input = {
            "queries": [query],
            "maxResultsPerQuery": clamp_int(tool_parameters.get("max_results"), 10, 1, 50),
            "uploadDate": upload_date,
            "includeTranscripts": include_transcripts,
        }

        try:
            rows = run_actor(SEARCH_ACTOR, actor_input, self.runtime.credentials["apify_api_token"].strip())
        except ApifyApiError as e:
            yield self.create_text_message(str(e))
            return

        results = [row for row in rows if row.get("videoId")]
        errors = [row["error"] for row in rows if row.get("error")]
        if not results:
            yield self.create_text_message(errors[0] if errors else f"No videos found for: {query}")
            return

        lines = []
        for row in results:
            yield self.create_json_message(row)
            lines.append(format_result(row, include_transcripts))
        yield self.create_text_message("\n\n".join(lines))


def format_result(row: dict[str, Any], include_transcript: bool) -> str:
    details = [
        row.get("channelName"),
        row.get("viewCountText"),
        row.get("publishedTimeText"),
        row.get("durationText"),
    ]
    text = f"{row.get('rank', '')}. {row.get('title', '')}\n{row.get('url', '')}\n" + " | ".join(
        str(d) for d in details if d
    )
    if row.get("descriptionSnippet"):
        text += f"\n{row['descriptionSnippet']}"
    if include_transcript:
        if row.get("transcriptStatus") == "ok":
            text += f"\nTranscript: {row.get('transcript', '')}"
        else:
            text += "\nTranscript: not available"
    return text
