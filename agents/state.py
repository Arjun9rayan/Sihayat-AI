
from typing import TypedDict

from schemas.trip import TripRequest, ItineraryPlan


class TripState(TypedDict, total=False):

    # User input
    user_input: str
    trip_request: TripRequest

    # Train Agent
    train_results: list[dict]

    # Hotel Agent
    hotel_results: list[dict]

    # Itinerary Agent
    attraction_results: list[dict]
    local_transport_results: list[dict]
    itinerary: ItineraryPlan

    # Final Response Agent
    estimated_budget: dict
    final_response: str

    # Error handling
    errors: list[str]
