
from services.budget_calculator import calculate_budget


def budget_node(state):
    """
    LangGraph node responsible for calculating
    the trip budget using deterministic Python logic.

    Only explicitly supplied prices are used.
    Missing prices are not invented.
    """

    print("\n[BUDGET NODE] Starting budget calculation...")

    trip_request = state["trip_request"]

    # Calculate inclusive trip duration.
    start_date = trip_request.start_date
    end_date = trip_request.end_date

    trip_days = (end_date - start_date).days + 1

    # Read explicitly supplied or verified prices.
    budget_inputs = state.get("budget_inputs", {}) or {}

    allowed_inputs = {
        "train_fare_per_person_one_way",
        "hotel_price_per_room_per_night",
        "hotel_rooms",
        "food_cost_per_person_per_day",
        "local_transport_per_day",
        "attraction_cost_per_person",
    }

    unknown_inputs = set(budget_inputs) - allowed_inputs

    if unknown_inputs:
        raise ValueError(
            f"Unsupported budget inputs: {unknown_inputs}"
        )

    # Perform deterministic calculation.
    budget_result = calculate_budget(
        travelers=trip_request.travelers,
        trip_days=trip_days,
        budget_inr=trip_request.budget_inr,
        **budget_inputs,
    )

    print("[BUDGET NODE] Budget calculation completed.")
    print(
        f"[BUDGET NODE] Status: {budget_result['status']}"
    )

    return {
        "budget_breakdown": budget_result
    }
