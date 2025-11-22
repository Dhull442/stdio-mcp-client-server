import asyncio
import os
import sys
from contextlib import AsyncExitStack

from dotenv import load_dotenv

from core.cli import CliApp
from core.cli_chat import CliChat

# from core.claude import Claude
from core.openrouter import OpenRouter
from mcp_client import MCPClient

load_dotenv()

# Anthropic Config
claude_model = os.getenv("MODEL", "")
anthropic_api_key = os.getenv("OPENROUTER_API_KEY", "")


assert claude_model, "Error: MODEL cannot be empty. Update .env"
assert anthropic_api_key, "Error: OPENROUTER_API_KEY cannot be empty. Update .env"


async def main():
    llm_service = OpenRouter(model=claude_model)

    server_scripts = sys.argv[1:]
    clients = {}

    command, args = (
        ("uv", ["run", "mcp_server.py"])
        if os.getenv("USE_UV", "0") == "1"
        else ("python", ["mcp_server.py"])
    )

    async with AsyncExitStack() as stack:
        doc_client = await stack.enter_async_context(
            MCPClient(command=command, args=args)
        )
        clients["doc_client"] = doc_client

        for i, server_script in enumerate(server_scripts):
            client_id = f"client_{i}_{server_script}"
            client = await stack.enter_async_context(
                MCPClient(command="uv", args=["run", server_script])
            )
            clients[client_id] = client

        chat = CliChat(
            doc_client=doc_client,
            clients=clients,
            llm_service=llm_service,
        )

        cli = CliApp(chat)
        await cli.initialize()
        await cli.run()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
