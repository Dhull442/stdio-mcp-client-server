import json
import os
from typing import Any, Dict, List, Optional

from openai import OpenAI
from openai.types.chat import ChatCompletion


class OpenRouter:
    def __init__(self, model: str):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )
        self.model = model

    def add_user_message(self, messages: list, content: str):
        user_message = {
            "role": "user",
            "content": content,
        }
        messages.append(user_message)

    def add_assistant_message(self, messages: list, response: ChatCompletion):
        choice = response.choices[0]
        message = choice.message
        if hasattr(message, "tool_calls") and message.tool_calls:
            assistant_message = {
                "role": "assistant",
                "tool_calls": message.tool_calls,
            }
        else:
            assistant_message = {
                "role": "assistant",
                "content": message.content,
            }
        messages.append(assistant_message)

    def add_tool_result_message(
        self, messages: list, tool_call_id: str, content: str, is_error: bool = False
    ):
        tool_result_message = {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": content,
            "error": is_error,
        }
        messages.append(tool_result_message)

    def text_from_message(self, message: ChatCompletion) -> str:
        return message.choices[0].message.content or ""

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=[],
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ) -> ChatCompletion:
        # Prepare messages with system message if provided
        # api_messages = messages.copy()
        if system and (hasattr(messages[0], "role") and messages[0].role != "system"):
            messages.insert(0, {"role": "system", "content": system})

        # Prepare request payload
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        if stop_sequences:
            params["stop"] = stop_sequences

        # Add tools if provided
        if tools:
            openai_tools = []
            for tool in tools:
                openai_tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool["name"],
                            "description": tool["description"],
                            "parameters": tool["input_schema"],
                        },
                    }
                )
            params["tools"] = openai_tools

        # Note: OpenRouter doesn't have a direct "thinking" parameter
        # This would need to be implemented differently if needed

        message = self.client.chat.completions.create(**params)
        return message
