
from typing import TypedDict, Any
from schemas.trip_models import TripRequest


class TripState(TypedDict, total=False):

    # Original user request
    trip_request: TripRequest

    # Budget inputs
    budget_inputs: dict

    # Train Agent
    train_results: Any
    train_summary: str

    # Hotel Agent
    hotel_results: Any
    hotel_summary: str

    # Itinerary Agent
    attraction_results: Any
    transport_results: Any
    itinerary: Any
    itinerary_summary: str

    # Budget Node
    budget_breakdown: Any

    # Final Response Agent
    final_response: str

    # Error tracking
    errors: list[str]
