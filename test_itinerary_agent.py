
import asyncio

from schemas.trip_models import TripRequest
from agents.itinerary_agent import itinerary_agent


async def main():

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

    state = {
        "trip_request": request,
        "train_results": [],
        "hotel_results": [],
        "attraction_results": [],
        "transport_results": [],
        "itinerary": [],
        "errors": []
    }

    result = await itinerary_agent(state)

    print("\n========== ITINERARY AGENT OUTPUT ==========")

    print("\nATTRACTION RESULTS:")
    print(result["attraction_results"])

    print("\nTRANSPORT RESULTS:")
    print(result["transport_results"])

    print("\nGENERATED ITINERARY:")
    print(result["itinerary_summary"])

    print("\nItinerary Agent test completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
