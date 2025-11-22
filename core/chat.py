from anthropic.types import MessageParam

# from core.claude import Claude
from core.openrouter import OpenRouter
from core.tools import ToolManager
from mcp_client import MCPClient


class Chat:
    def __init__(self, llm_service: OpenRouter, clients: dict[str, MCPClient]):
        self.llm_service = llm_service
        self.clients: dict[str, MCPClient] = clients
        self.messages: list[MessageParam] = []

    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

    async def run(
        self,
        query: str,
    ) -> str:
        final_text_response = ""

        await self._process_query(query)

        while True:
            response = self.llm_service.chat(
                messages=self.messages,
                tools=await ToolManager.get_all_tools(self.clients),
            )

            self.llm_service.add_assistant_message(self.messages, response)

            choice = response.choices[0]
            if choice.finish_reason == "tool_calls" or (
                hasattr(choice.message, "tool_calls") and choice.message.tool_calls
            ):
                print(self.llm_service.text_from_message(response))
                tool_results = await ToolManager.execute_tool_requests(
                    self.clients, response
                )
                for tool_result in tool_results:
                    self.llm_service.add_tool_result_message(
                        self.messages,
                        tool_result["tool_use_id"],
                        tool_result["content"],
                        tool_result["is_error"],
                    )
            else:
                final_text_response = self.llm_service.text_from_message(response)
                break

        return final_text_response
