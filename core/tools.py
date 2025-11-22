import json
from typing import List, Literal, Optional

from anthropic.types import ToolResultBlockParam
from mcp.types import CallToolResult, TextContent, Tool

# from anthropic.types import Message, ToolResultBlockParam
from openai.types.chat import ChatCompletion
from typing_extensions import Any

from mcp_client import MCPClient


class ToolManager:
    @classmethod
    async def get_all_tools(cls, clients: dict[str, MCPClient]) -> list[Tool]:
        """Gets all tools from the provided clients."""
        tools = []
        for client in clients.values():
            tool_models = await client.list_tools()
            tools += [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.inputSchema,
                }
                for t in tool_models
            ]
        return tools

    @classmethod
    async def _find_client_with_tool(
        cls, clients: list[MCPClient], tool_name: str
    ) -> Optional[MCPClient]:
        """Finds the first client that has the specified tool."""
        for client in clients:
            tools = await client.list_tools()
            tool = next((t for t in tools if t.name == tool_name), None)
            if tool:
                return client
        return None

    @classmethod
    def _build_tool_result_part(
        cls,
        tool_use_id: str,
        text: str,
        status: Literal["success"] | Literal["error"],
    ) -> ToolResultBlockParam:
        """Builds a tool result part dictionary."""
        return {
            "tool_use_id": tool_use_id,
            "type": "tool_result",
            "content": text,
            "is_error": status == "error",
        }

    @classmethod
    async def execute_tool_requests(
        cls, clients: dict[str, MCPClient], message: ChatCompletion
    ) -> List[dict[str, Any]]:
        """Executes a list of tool requests against the provided clients."""
        tool_calls = getattr(message.choices[0].message, "tool_calls", None)
        if not tool_calls:
            return []

        tool_results: list[dict[str, Any]] = []
        for tool_call in tool_calls:
            tool_use_id = tool_call.id
            tool_name = tool_call.function.name
            tool_input = tool_call.function.arguments
            client = await cls._find_client_with_tool(list(clients.values()), tool_name)

            if not client:
                tool_result = {
                    "tool_use_id": tool_use_id,
                    "content": "Could not find that tool",
                    "is_error": True,
                }
                tool_results.append(tool_result)
                continue

            try:
                tool_output: CallToolResult | None = await client.call_tool(
                    tool_name, tool_input
                )
                items = []
                if tool_output:
                    items = tool_output.content
                content_list = [
                    item.text for item in items if isinstance(item, TextContent)
                ]
                content_text = "\n".join(content_list) if content_list else ""
                tool_result = {
                    "tool_use_id": tool_use_id,
                    "content": content_text,
                    "is_error": tool_output.isError if tool_output else False,
                }
            except Exception as e:
                error_message = f"Error executing tool '{tool_name}': {e}"
                print(error_message)
                tool_result = {
                    "tool_use_id": tool_use_id,
                    "content": error_message,
                    "is_error": True,
                }
            tool_results.append(tool_result)
        return tool_results
