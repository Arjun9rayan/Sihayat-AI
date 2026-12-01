
import os
from dotenv import load_dotenv
from fastmcp import FastMCP
from tavily import TavilyClient

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env")

tavily = TavilyClient(api_key=TAVILY_API_KEY)

mcp = FastMCP("TripMate Tavily Search Server")


def perform_search(query: str, max_results: int = 5) -> list:
    """Perform a Tavily web search and return relevant results."""

    response = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False
    )

    return [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
            "score": item.get("score")
        }
        for item in response.get("results", [])
    ]


@mcp.tool
def search_hotels(
    city: str,
    check_in: str,
    check_out: str,
    guests: int = 2,
    budget_per_night: int = 0,
    preferred_area: str = ""
) -> dict:
    """Search for hotels matching the user's travel requirements."""

    query = (
        f"Hotels in {city}, India, check-in {check_in}, "
        f"check-out {check_out}, for {guests} guests"
    )

    if budget_per_night > 0:
        query += f", budget around INR {budget_per_night} per night"

    if preferred_area:
        query += f", preferably in {preferred_area}"

    query += (
        ". Include hotel names, locations, approximate prices, "
        "amenities, ratings and booking links."
    )

    return {
        "search_query": query,
        "results": perform_search(query, 5),
        "notice": "Prices and availability are not confirmed."
    }


@mcp.tool
def search_hotel_details(hotel_name: str, city: str) -> dict:
    """Research a specific hotel's facilities, location and reviews."""

    query = (
        f"{hotel_name} hotel in {city}, India: location, facilities, "
        "guest reviews, ratings, pros and cons, official website."
    )

    return {
        "search_query": query,
        "results": perform_search(query, 5)
    }


@mcp.tool
def search_attractions(
    city: str,
    interests: str = "popular tourist attractions",
    trip_days: int = 4
) -> dict:
    """Research tourist attractions and activities in a destination."""

    query = (
        f"Best tourist attractions, sightseeing places and activities "
        f"in {city}, India for a {trip_days}-day trip. "
        f"Interests: {interests}. Include opening hours, entry fees, "
        "locations, recommended visit duration and official websites."
    )

    return {
        "city": city,
        "interests": interests,
        "results": perform_search(query, 7),
        "notice": "Verify opening hours and entry fees before visiting."
    }


@mcp.tool
def search_local_transport(city: str, places: str = "") -> dict:
    """Research local transportation options in a destination."""

    query = (
        f"Local transportation in {city}, India. "
        f"Places to travel between: {places}. "
        "Research metro, buses, local trains, auto-rickshaws, taxis, "
        "approximate fares and practical travel advice."
    )

    return {
        "city": city,
        "results": perform_search(query, 5),
        "notice": "Verify current fares and schedules before travelling."
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
