from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from apify_api import COMMENTS_ACTOR, ApifyApiError, clamp_int, run_actor

SORT_ORDERS = ("top", "newest")


class YoutubeCommentsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        video = (tool_parameters.get("video") or "").strip()
        if not video:
            yield self.create_text_message("Please provide a YouTube video link or video ID.")
            return

        sort_by = tool_parameters.get("sort_by") or "top"
        if sort_by not in SORT_ORDERS:
            sort_by = "top"
        actor_input = {
            "videos": [video],
            "maxComments": clamp_int(tool_parameters.get("max_comments"), 50, 1, 500),
            "sortBy": sort_by,
            "includeReplies": bool(tool_parameters.get("include_replies")),
        }

        try:
            rows = run_actor(COMMENTS_ACTOR, actor_input, self.runtime.credentials["apify_api_token"].strip())
        except ApifyApiError as e:
            yield self.create_text_message(str(e))
            return

        comments = [row for row in rows if row.get("commentId")]
        errors = [row["error"] for row in rows if row.get("error")]
        if not comments:
            yield self.create_text_message(errors[0] if errors else "No comments were found for this video.")
            return

        lines = []
        for row in comments:
            yield self.create_json_message(row)
            lines.append(format_comment(row))
        if errors:
            lines.append(f"Note: {errors[0]}")
        yield self.create_text_message("\n\n".join(lines))


def format_comment(row: dict[str, Any]) -> str:
    prefix = "  reply " if row.get("isReply") else ""
    meta = [f"{row.get('likeCount', 0)} likes"]
    if row.get("replyCount"):
        meta.append(f"{row['replyCount']} replies")
    if row.get("publishedTimeText"):
        meta.append(str(row["publishedTimeText"]))
    if row.get("isPinned"):
        meta.append("pinned")
    return f"{prefix}{row.get('author', '')} ({', '.join(meta)}):\n{prefix}{row.get('text', '')}"
