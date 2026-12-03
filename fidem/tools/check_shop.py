import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import clean_domain, lookup, summary


class CheckShopTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        domain = clean_domain(tool_parameters.get("domain"))
        answer = lookup(domain, self.runtime.credentials)
        yield self.create_text_message(summary(answer) + "\n" + json.dumps(answer, ensure_ascii=False))
        yield self.create_json_message(answer)
