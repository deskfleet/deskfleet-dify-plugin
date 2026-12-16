"""Tool provider entry point: validates the Deskfleet automation token."""

from __future__ import annotations

from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from utils.deskfleet_client import DeskfleetError, build_client


class DeskfleetProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        token = credentials.get("deskfleet_token")
        try:
            client = build_client(token)
            client.list_bots()
        except DeskfleetError as error:
            raise ToolProviderCredentialValidationError(error.message) from error
        except Exception as error:  # pragma: no cover - defensive
            raise ToolProviderCredentialValidationError(
                "Could not validate the Deskfleet automation token. Please try again."
            ) from error
