
from schemas.trip_models import TripRequest
from schemas.trip_state import TripState


def main():

    # Create a sample user request
    request = TripRequest(
        source="Delhi",
        destination="Pune",
        start_date="2027-01-10",
        end_date="2027-01-14",
        travelers=2,
        budget_inr=25000,
        travel_class="3A",
        hotel_category="3-star",
        interests=["history", "food", "nature"]
    )

    print("\nTRIP REQUEST VALIDATED SUCCESSFULLY")
    print(request.model_dump())

    # Create initial shared state
    initial_state: TripState = {
        "trip_request": request,
        "train_results": [],
        "hotel_results": [],
        "attraction_results": [],
        "transport_results": [],
        "itinerary": [],
        "errors": []
    }

    print("\nINITIAL LANGGRAPH STATE")
    print(initial_state)

    print("\nAll schema tests passed!")


if __name__ == "__main__":
    main()
