
import asyncio
import sys
from pathlib import Path

from langchain.mcp import MCPAdapter


async def main():

    server_path = (
        Path(__file__).parent
        / "mcp_servers"
        / "tavily_server.py"
    ).resolve()

    config = {
        "mcpServers": {
            "tavily": {
                "command": sys.executable,
                "args": [str(server_path)]
            }
        }
    }

    async with MCPAdapter(config) as adapter:

        print("\nConnected to Tavily MCP Server!")

        tools = await adapter.list_tools()

        print("\nAll Available Tools:")

        for tool in tools:
            print(f"- {tool.name}")

        # Find attraction search tool
        attraction_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_attractions")
        )

        print("\nResearching Pune attractions...")

        attraction_result = await attraction_tool.ainvoke({
            "city": "Pune",
            "interests": "history, food, nature and sightseeing",
            "trip_days": 4
        })

        print("\nATTRACTION RESEARCH:")
        print(attraction_result)

        # Find local transport tool
        transport_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_local_transport")
        )

        print("\nResearching local transport...")

        transport_result = await transport_tool.ainvoke({
            "city": "Pune",
            "places": "Shaniwar Wada, Aga Khan Palace, Sinhagad Fort"
        })

        print("\nLOCAL TRANSPORT RESEARCH:")
        print(transport_result)


if __name__ == "__main__":
    asyncio.run(main())
