
import sys
import json
from pathlib import Path

from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage, SystemMessage

from config.llm import get_llm


def extract_response_text(content):
    """Convert Gemini response content into a plain string."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))
            elif isinstance(block, str):
                text_parts.append(block)

        return "\n".join(text_parts)

    return str(content)


async def itinerary_agent(state: dict) -> dict:

    print("\n[ITINERARY AGENT] Starting...")

    request = state["trip_request"]

    destination = request.destination
    start_date = request.start_date
    end_date = request.end_date
    interests = ", ".join(request.interests)

    # Inclusive calendar days: Jan 10 to Jan 14 = 5 days.
    trip_days = max(1, (end_date - start_date).days + 1)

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

        print("[ITINERARY AGENT] Available MCP tools:")

        for tool in tools:
            print(f"- {tool.name}")

        attraction_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_attractions")
        )

        transport_tool = next(
            tool for tool in tools
            if tool.name.endswith("search_local_transport")
        )

        attraction_data = await attraction_tool.ainvoke({
            "city": destination,
            "interests": interests,
            "trip_days": trip_days
        })

        print("[ITINERARY AGENT] Attractions research completed.")

        transport_data = await transport_tool.ainvoke({
            "city": destination,
            "places": "Major tourist attractions in " + destination
        })

        print("[ITINERARY AGENT] Transport research completed.")

    llm = get_llm()

    messages = [
        SystemMessage(content=(
            "You are an expert travel itinerary planner. "
            "Create a practical day-by-day itinerary using "
            "the supplied research results. "
            "Consider travel time, geographical proximity, "
            "opening hours and user interests. "
            "Do not invent attraction details or entry fees. "
            "Return ONLY a valid JSON array. "
            "Each item must have these keys: "
            "day, title, morning, afternoon, evening, "
            "estimated_cost_inr. "
            "Create exactly the requested number of days."
        )),
        HumanMessage(content=(
            f"Create a {trip_days}-day itinerary for "
            f"{destination}, India.\n"
            f"Travel dates: {start_date} to {end_date}.\n"
            f"Interests: {interests}.\n\n"
            f"ATTRACTION RESEARCH:\n{attraction_data}\n\n"
            f"LOCAL TRANSPORT RESEARCH:\n{transport_data}\n\n"
            f"Create exactly {trip_days} daily plans. "
            "Return a JSON array only."
        ))
    ]

    response = await llm.ainvoke(messages)

    itinerary_text = extract_response_text(response.content)

    try:
        cleaned_text = itinerary_text.strip()

        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text.split("\n", 1)[1]
            cleaned_text = cleaned_text.rsplit("```", 1)[0].strip()

        itinerary = json.loads(cleaned_text)

        if not isinstance(itinerary, list):
            raise ValueError("Expected a JSON array.")

        print("[ITINERARY AGENT] JSON parsed successfully.")

    except (json.JSONDecodeError, ValueError, IndexError):
        print(
            "[ITINERARY AGENT] JSON parsing failed. "
            "Keeping the generated response as text."
        )
        itinerary = [{"day": 1, "plan": itinerary_text}]

    print("[ITINERARY AGENT] Itinerary generated.")

    return {
        "attraction_results": attraction_data,
        "transport_results": transport_data,
        "itinerary": itinerary,
        "itinerary_summary": itinerary_text
    }
