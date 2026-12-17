from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.base import DeskfleetMixin, clean_text


class DeskfleetGetCallTool(DeskfleetMixin, Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        call_id = clean_text(tool_parameters.get("callId")) or ""
        yield from self._run(lambda client: client.get_call(call_id))
