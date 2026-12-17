from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.base import DeskfleetMixin, clean_text, parse_id_list


class DeskfleetSendTurnTool(DeskfleetMixin, Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        call_id = clean_text(tool_parameters.get("callId")) or ""
        content = clean_text(tool_parameters.get("content")) or ""
        kind = clean_text(tool_parameters.get("kind")) or "task"
        target_runtime_ids = parse_id_list(tool_parameters.get("targetRuntimeIds"))

        yield from self._run(
            lambda client: client.send_turn(
                call_id,
                content=content,
                kind=kind,
                target_runtime_ids=target_runtime_ids,
            )
        )
