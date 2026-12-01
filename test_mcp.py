
import asyncio
import sys
from pathlib import Path

from langchain.mcp import MCPAdapter


async def main():

    # Locate our MCP server
    server_path = (
        Path(__file__).parent
        / "mcp_servers"
        / "railway_server.py"
    ).resolve()

    # Configure the MCP connection
    config = {
        "mcpServers": {
            "railway": {
                "command": sys.executable,
                "args": [str(server_path)]
            }
        }
    }

    # Connect to the MCP server
    async with MCPAdapter(config) as adapter:

        print("\nConnected to Railway MCP Server!")

        # Discover available tools
        tools = await adapter.list_tools()

        print("\nAvailable MCP Tools:")

        for tool in tools:
            print(f"- {tool.name}: {tool.description}")

        # Find the train search tool
        search_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_train_routes")
        )

        # Invoke the MCP tool
        print("\nSearching trains from Delhi to Pune...")

        result = await search_tool.ainvoke({
            "source": "Delhi",
            "destination": "Pune"
        })

        print("\nMCP TOOL RESULT:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
