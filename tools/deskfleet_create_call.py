from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.base import DeskfleetMixin, clean_text, parse_id_list


class DeskfleetCreateCallTool(DeskfleetMixin, Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        title = clean_text(tool_parameters.get("title")) or ""
        objective = clean_text(tool_parameters.get("objective")) or ""
        pull_request_url = clean_text(tool_parameters.get("pullRequestUrl"))
        expected_head_sha = clean_text(tool_parameters.get("expectedHeadSha"))

        if bool(pull_request_url) != bool(expected_head_sha):
            yield self.create_text_message(
                json.dumps(
                    {
                        "error": {
                            "code": "invalid_call_repository_context",
                            "message": "Provide both pullRequestUrl and expectedHeadSha for an exact-commit Call, or neither for an unbound Call.",
                        }
                    },
                    ensure_ascii=False,
                )
            )
            return

        repository_context = (
            {"pullRequestUrl": pull_request_url, "expectedHeadSha": expected_head_sha}
            if pull_request_url and expected_head_sha
            else None
        )
        runtime_ids = parse_id_list(tool_parameters.get("runtimeIds"))
        coordination_mode = clean_text(tool_parameters.get("coordinationMode"))
        continues_call_id = clean_text(tool_parameters.get("continuesCallId"))

        authorization: dict[str, Any] = {"mode": "owner_away"}
        owner_away_until = clean_text(tool_parameters.get("ownerAwayUntil"))
        if owner_away_until:
            authorization["ownerAwayUntil"] = owner_away_until

        yield from self._run(
            lambda client: client.create_call(
                title=title,
                objective=objective,
                runtime_ids=runtime_ids,
                coordination_mode=coordination_mode,
                repository_context=repository_context,
                continues_call_id=continues_call_id,
                authorization=authorization,
            )
        )
