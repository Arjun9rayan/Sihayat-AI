
from math import ceil


def calculate_budget(
    travelers: int,
    trip_days: int,
    budget_inr: float,
    train_fare_per_person_one_way: float | None = None,
    hotel_price_per_room_per_night: float | None = None,
    hotel_rooms: int | None = None,
    food_cost_per_person_per_day: float | None = None,
    local_transport_per_day: float | None = None,
    attraction_cost_per_person: float | None = None,
):
    """
    Calculates a trip budget using explicitly supplied prices.

    Missing prices are not guessed. The result distinguishes
    a complete estimate from a partial estimate.
    """

    if travelers < 1:
        raise ValueError("Travelers must be at least 1.")

    if trip_days < 1:
        raise ValueError("Trip days must be at least 1.")

    if budget_inr < 0:
        raise ValueError("Budget cannot be negative.")

    nights = max(0, trip_days - 1)

    # Validate supplied costs
    costs = {
        "train_fare_per_person_one_way": train_fare_per_person_one_way,
        "hotel_price_per_room_per_night": hotel_price_per_room_per_night,
        "food_cost_per_person_per_day": food_cost_per_person_per_day,
        "local_transport_per_day": local_transport_per_day,
        "attraction_cost_per_person": attraction_cost_per_person,
    }

    for name, value in costs.items():
        if value is not None and value < 0:
            raise ValueError(f"{name} cannot be negative.")

    breakdown = {}
    missing = []

    # Train: assumes a return journey (two one-way trips)
    if train_fare_per_person_one_way is not None:
        breakdown["train"] = (
            train_fare_per_person_one_way * travelers * 2
        )
    else:
        missing.append("train")

    # Hotel: requires the number of rooms to be specified
    if hotel_price_per_room_per_night is not None:
        if hotel_rooms is None or hotel_rooms < 1:
            raise ValueError(
                "Provide hotel_rooms when supplying a hotel price."
            )

        breakdown["hotel"] = (
            hotel_price_per_room_per_night * hotel_rooms * nights
        )
    else:
        missing.append("hotel")

    # Food: calculated per traveler per day
    if food_cost_per_person_per_day is not None:
        breakdown["food"] = (
            food_cost_per_person_per_day * travelers * trip_days
        )
    else:
        missing.append("food")

    # Local transport: supplied amount is for the whole group per day
    if local_transport_per_day is not None:
        breakdown["local_transport"] = (
            local_transport_per_day * trip_days
        )
    else:
        missing.append("local_transport")

    # Attractions: supplied amount is per traveler for the entire trip
    if attraction_cost_per_person is not None:
        breakdown["attractions"] = (
            attraction_cost_per_person * travelers
        )
    else:
        missing.append("attractions")

    known_subtotal = sum(breakdown.values())
    is_complete = len(missing) == 0

    if is_complete:
        total = known_subtotal
        remaining_budget = budget_inr - total

        if total > budget_inr:
            status = "Over budget"
        else:
            status = "Within budget"
    else:
        total = None
        remaining_budget = None
        status = "Incomplete estimate: some prices are missing."

    return {
        "currency": "INR",
        "breakdown": breakdown,
        "known_subtotal_inr": round(known_subtotal, 2),
        "total_estimated_cost_inr": (
            round(total, 2) if total is not None else None
        ),
        "budget_inr": budget_inr,
        "remaining_budget_inr": (
            round(remaining_budget, 2)
            if remaining_budget is not None else None
        ),
        "status": status,
        "missing_categories": missing,
        "is_complete": is_complete,
        "assumptions": [
            "Train fare is one-way per traveler; return travel is calculated as two one-way journeys.",
            "Hotel cost is per room per night.",
            "Food cost is per traveler per day.",
            "Local transport cost is for the entire group per day.",
            "Attraction cost is per traveler for the entire trip.",
            "Hotel nights are calculated as trip days minus one."
        ]
    }
