from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from apify_api import ApifyApiError, check_token


class StonebridgeYoutubeProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Check the Apify API token by reading its account. This starts no Actor run and costs nothing."""
        token = (credentials.get("apify_api_token") or "").strip()
        if not token:
            raise ToolProviderCredentialValidationError("Please enter your Apify API token.")
        try:
            check_token(token)
        except ApifyApiError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
