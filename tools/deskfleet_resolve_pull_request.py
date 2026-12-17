from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.base import DeskfleetMixin, clean_text


class DeskfleetResolvePullRequestTool(DeskfleetMixin, Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        pull_request_url = clean_text(tool_parameters.get("pullRequestUrl")) or ""
        yield from self._run(lambda client: client.resolve_pull_request(pull_request_url))
