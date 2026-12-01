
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

        print("\nAvailable MCP Tools:")

        for tool in tools:
            print(f"- {tool.name}: {tool.description}")

        hotel_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_hotels")
        )

        print("\nSearching hotels in Pune...")

        result = await hotel_tool.ainvoke({
            "city": "Pune",
            "check_in": "2027-01-10",
            "check_out": "2027-01-14",
            "guests": 2,
            "budget_per_night": 3000,
            "preferred_area": "Koregaon Park"
        })

        print("\nTAVILY SEARCH RESULTS:")
        print(result)


@mcp.tool
def search_attractions(
    city: str,
    interests: str = "popular tourist attractions",
    trip_days: int = 4
) -> dict:
    """
    Research tourist attractions and activities for a destination.

    Args:
        city: Destination city.
        interests: User interests, such as history, food, nature, shopping.
        trip_days: Number of days in the trip.
    """

    query = (
        f"Best tourist attractions, sightseeing places and activities "
        f"in {city}, India for a {trip_days}-day trip. "
        f"Interests: {interests}. "
        "Include opening hours, entry fees if available, location, "
        "recommended visit duration and official websites."
    )

    response = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=7,
        include_answer=False
    )

    return {
        "city": city,
        "interests": interests,
        "results": [
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "score": item.get("score")
            }
            for item in response.get("results", [])
        ],
        "notice": "Verify opening hours and entry fees before visiting."
    }


@mcp.tool
def search_local_transport(
    city: str,
    places: str = ""
) -> dict:
    """
    Research local transportation options in a destination.

    Args:
        city: Destination city.
        places: Attractions or areas the user wants to visit.
    """

    query = (
        f"Local transportation in {city}, India. "
        f"Places to travel between: {places}. "
        "Research metro, buses, local trains, auto-rickshaws, "
        "taxis, approximate fares and practical travel advice."
    )

    response = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=5,
        include_answer=False
    )

    return {
        "city": city,
        "results": [
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "score": item.get("score")
            }
            for item in response.get("results", [])
        ],
        "notice": "Transport fares and schedules may change. Verify before travel."
    }


if __name__ == "__main__":
    asyncio.run(main())
