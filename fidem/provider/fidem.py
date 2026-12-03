from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.client import FidemError, check_key


class FidemProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # The key is optional. When one is given, a lookup of Fidem's fictitious demo shop checks it.
        try:
            check_key(credentials)
        except FidemError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
        except Exception:
            raise ToolProviderCredentialValidationError("Could not check the Fidem API key. Try again in a moment.") from None
