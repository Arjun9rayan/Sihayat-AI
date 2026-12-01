
from langchain_core.messages import HumanMessage, SystemMessage

from config.llm import get_llm


def extract_response_text(content) -> str:
    """Convert Gemini response content into plain text."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)

        return "\n".join(parts)

    return str(content)


def format_inr(amount) -> str:
    """Format an amount in Indian Rupees."""

    return f"₹{amount:,.2f}"


def generate_budget_section(budget_data: dict) -> str:
    """
    Generate the budget section using deterministic Python results.
    Gemini does not calculate or modify these figures.
    """

    lines = [
        "## 6. Deterministic Budget Breakdown",
        "",
        f"**User Budget:** {format_inr(budget_data['budget_inr'])}",
        "",
        "| Expense Category | Calculated Amount |",
        "|---|---:|",
    ]

    category_names = {
        "train": "Train",
        "hotel": "Hotel",
        "food": "Food",
        "local_transport": "Local Transport",
        "attractions": "Attractions",
    }

    for category, amount in budget_data.get("breakdown", {}).items():
        name = category_names.get(category, category.replace("_", " ").title())
        lines.append(f"| {name} | {format_inr(amount)} |")

    lines.extend([
        "",
        f"**Known Subtotal:** {format_inr(budget_data['known_subtotal_inr'])}",
        "",
    ])

    if budget_data.get("is_complete"):
        total = budget_data["total_estimated_cost_inr"]
        remaining = budget_data["remaining_budget_inr"]

        lines.extend([
            f"**Total Estimated Cost:** {format_inr(total)}",
            "",
            f"**Remaining Budget:** {format_inr(remaining)}",
            "",
            f"**Budget Status:** {budget_data['status']}",
            "",
        ])

    else:
        lines.extend([
            "**Total Estimated Cost:** Cannot be calculated completely.",
            "",
            "**Remaining Budget:** Cannot be calculated yet.",
            "",
            f"**Budget Status:** {budget_data['status']}",
            "",
            "**Missing price information:**",
        ])

        for category in budget_data.get("missing_categories", []):
            lines.append(f"- {category.replace('_', ' ').title()}")

        lines.append("")

    lines.extend([
        "**Calculation Assumptions:**",
    ])

    for assumption in budget_data.get("assumptions", []):
        lines.append(f"- {assumption}")

    lines.extend([
        "",
        "*These calculations use the prices supplied to the Budget Node. "
        "They are estimates, not verified live booking prices.*",
    ])

    return "\n".join(lines)


async def final_response_agent(state: dict) -> dict:
    """
    Final Response Agent.

    Gemini generates the travel recommendations.
    Python generates the authoritative budget section.
    """

    print("\n[FINAL RESPONSE AGENT] Starting...")

    request = state["trip_request"]

    source = request.source
    destination = request.destination
    start_date = request.start_date
    end_date = request.end_date
    travelers = request.travelers
    budget = request.budget_inr

    train_data = state.get("train_results", [])
    train_summary = state.get(
        "train_summary",
        "No train summary available."
    )

    hotel_data = state.get("hotel_results", [])
    hotel_summary = state.get(
        "hotel_summary",
        "No hotel summary available."
    )

    attraction_data = state.get("attraction_results", [])
    transport_data = state.get("transport_results", [])
    itinerary = state.get("itinerary", [])

    # Read the deterministic result from the Budget Node.
    budget_data = state.get("budget_breakdown")

    if not budget_data:
        raise ValueError(
            "Budget breakdown missing from LangGraph state."
        )

    llm = get_llm()

    system_prompt = """
    You are TripMate AI, an intelligent travel planning assistant.

    Create a complete and practical travel plan using the
    information provided by the research agents.

    Follow these rules:

    1. Organize the response into clear sections.
    2. Include train options and their reported fares.
    3. Compare suitable hotel options and their reported prices.
    4. Include the day-by-day itinerary.
    5. Include local transportation recommendations.
    6. Clearly identify assumptions and missing information.
    7. Never invent train schedules, hotel prices, ratings,
       availability, or attraction entry fees.
    8. If data is missing, explicitly say so.
    9. Do not claim that anything has been booked.
    10. State that search results must be verified before booking.

    IMPORTANT BUDGET RULES:

    - Do NOT create a budget breakdown.
    - Do NOT calculate a total trip cost.
    - Do NOT estimate remaining budget.
    - Do NOT decide whether the trip is within budget.
    - Do NOT invent food, hotel, transport, or attraction costs.
    - The deterministic Python Budget Node handles all budget
      calculations separately.

    Do not include estimated monetary costs in the itinerary.
    Keep the response clear, practical, and easy to understand.
    """

    user_prompt = f"""
    Create a travel plan using the following information.

    USER REQUIREMENTS
    -----------------
    Source: {source}
    Destination: {destination}
    Start date: {start_date}
    End date: {end_date}
    Travelers: {travelers}
    Total budget: INR {budget}

    TRAIN RESEARCH
    --------------
    Raw results:
    {train_data}

    Train agent summary:
    {train_summary}

    HOTEL RESEARCH
    --------------
    Raw results:
    {hotel_data}

    Hotel agent summary:
    {hotel_summary}

    ATTRACTION RESEARCH
    -------------------
    {attraction_data}

    LOCAL TRANSPORT RESEARCH
    ------------------------
    {transport_data}

    GENERATED ITINERARY
    -------------------
    {itinerary}

    Prepare these sections:

    1. Trip Overview
    2. Train Recommendations
    3. Hotel Recommendations
    4. Day-by-Day Itinerary
    5. Local Transportation
    6. Important Notes

    Do not include any budget breakdown or budget calculations.
    The Python application will append the authoritative budget
    section separately.
    """

    response = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])

    # Convert Gemini output into plain text.
    travel_plan = extract_response_text(response.content)

    # Generate the budget section using Python only.
    budget_section = generate_budget_section(budget_data)

    # Combine both sections.
    final_response = (
        travel_plan.strip()
        + "\n\n---\n\n"
        + budget_section
    )

    print("[FINAL RESPONSE AGENT] Travel plan generated.")
    print("[FINAL RESPONSE AGENT] Deterministic budget appended.")

    return {
        "final_response": final_response
    }
