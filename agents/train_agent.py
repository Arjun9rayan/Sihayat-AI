
import sys
from pathlib import Path

from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, SystemMessage

from config.llm import get_llm


async def train_agent(state: dict) -> dict:
    """
    LangGraph Train Agent.

    Reads the user's travel requirements,
    searches train routes through Railway MCP,
    and updates the shared TripState.
    """

    print("\n[TRAIN AGENT] Starting...")

    # Extract user requirements
    request = state["trip_request"]

    source = request.source
    destination = request.destination

    print(f"[TRAIN AGENT] Searching {source} -> {destination}")

    # Locate Railway MCP server
    server_path = (
        Path(__file__).parent.parent
        / "mcp_servers"
        / "railway_server.py"
    ).resolve()

    config = {
        "mcpServers": {
            "railway": {
                "command": sys.executable,
                "args": [str(server_path)]
            }
        }
    }

    # Connect to Railway MCP server
    async with MCPAdapter(config) as adapter:

        # Discover MCP tools
        tools = await adapter.list_tools()

        print("[TRAIN AGENT] Available MCP tools:")

        for tool in tools:
            print(f"- {tool.name}")

        # Select the train search tool
        search_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_train_routes")
        )

        # Ask Gemini to process the user's request
        llm = get_llm()

        messages = [
            SystemMessage(
                content=(
                    "You are a railway travel assistant. "
                    "You must use the provided train search tool "
                    "to find train routes. Do not invent train data."
                )
            ),
            HumanMessage(
                content=(
                    f"Find trains from {source} to {destination}. "
                    "Use the railway search tool and summarize "
                    "the available options."
                )
            )
        ]

        # For this first implementation, invoke the MCP tool directly.
        # Gemini will summarize the retrieved data.
        train_data = await search_tool.ainvoke({
            "source": source,
            "destination": destination
        })

        print("[TRAIN AGENT] Train search completed.")

        # Gemini summarizes the retrieved train information
        response = await llm.ainvoke(
            messages + [
                HumanMessage(
                    content=f"Here are the actual tool results: {train_data}"
                )
            ]
        )

    # Update shared state
    return {
        "train_results": train_data,
        "train_summary": response.content
    }
