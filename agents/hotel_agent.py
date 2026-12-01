
import sys
from pathlib import Path

from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, SystemMessage

from config.llm import get_llm


async def hotel_agent(state: dict) -> dict:
    """
    LangGraph Hotel Agent.
    Searches for hotels using the Tavily MCP server
    and summarizes the results using Gemini.
    """

    print("\n[HOTEL AGENT] Starting...")

    request = state["trip_request"]

    destination = request.destination
    start_date = request.start_date
    end_date = request.end_date
    travelers = request.travelers
    hotel_category = request.hotel_category

    server_path = (
        Path(__file__).parent.parent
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

        tools = await adapter.list_tools()

        print("[HOTEL AGENT] Available MCP tools:")

        for tool in tools:
            print(f"- {tool.name}")

        search_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_hotels")
        )

        hotel_data = await search_tool.ainvoke({
            "city": destination,
            "check_in": str(start_date),
            "check_out": str(end_date),
            "guests": travelers,
            "budget_per_night": 0,
            "preferred_area": ""
        })

        print("[HOTEL AGENT] Hotel search completed.")

        llm = get_llm()

        messages = [
            SystemMessage(content=(
                "You are an expert hotel research assistant. "
                "Analyze the provided search results and summarize "
                "suitable hotels. Compare their location, price, "
                "amenities, ratings and suitability. "
                "Never invent hotel details. "
                "Clearly mention when prices or availability "
                "are not confirmed."
            )),
            HumanMessage(content=(
                f"Find suitable {hotel_category} hotels in "
                f"{destination} for {travelers} travelers, "
                f"from {start_date} to {end_date}. "
                f"Here are the actual Tavily search results:\n"
                f"{hotel_data}"
            ))
        ]

        response = await llm.ainvoke(messages)

    return {
        "hotel_results": hotel_data,
        "hotel_summary": response.content
    }
