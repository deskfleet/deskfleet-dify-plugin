"""Shared helpers for Deskfleet Dify tools."""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from .deskfleet_client import DeskfleetClient, DeskfleetError, build_client


def parse_id_list(value: Any) -> list[str] | None:
    """Accept a comma/whitespace separated string or a list and return runtime IDs."""
    if value is None:
        return None
    if isinstance(value, (list, tuple)):
        items = [str(item).strip() for item in value]
    elif isinstance(value, str):
        items = [part.strip() for part in re.split(r"[\s,\[\]\"']+", value)]
    else:
        items = [str(value).strip()]
    items = [item for item in items if item]
    return items or None


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = value.strip() if isinstance(value, str) else str(value).strip()
    return text or None


class DeskfleetTool(Tool):
    """Base class that turns Deskfleet API calls into Dify tool messages."""

    def _run(self, action: Callable[[DeskfleetClient], dict[str, Any]]) -> Generator[ToolInvokeMessage, None, None]:
        credentials = self.runtime.credentials or {}
        try:
            client = build_client(credentials.get("deskfleet_token"))
        except DeskfleetError as error:
            yield self.create_text_message(
                json.dumps({"error": {"code": error.code, "message": error.message}}, ensure_ascii=False)
            )
            return

        try:
            payload = action(client)
        except DeskfleetError as error:
            body = {"error": {"code": error.code, "status": error.status, "message": error.message}}
            yield self.create_text_message(json.dumps(body, ensure_ascii=False))
            return
        except Exception:
            body = {
                "error": {
                    "code": "deskfleet_plugin_error",
                    "message": "The Deskfleet plugin could not complete this operation.",
                }
            }
            yield self.create_text_message(json.dumps(body, ensure_ascii=False))
            return

        yield self.create_text_message(json.dumps(payload, ensure_ascii=False, indent=2))
        yield self.create_json_message(payload)
