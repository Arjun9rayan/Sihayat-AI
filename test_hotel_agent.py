
import asyncio

from schemas.trip_models import TripRequest
from agents.hotel_agent import hotel_agent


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

    result = await hotel_agent(state)

    print("\n========== HOTEL AGENT OUTPUT ==========")

    print("\nHOTEL DATA:")
    print(result["hotel_results"])

    print("\nGEMINI SUMMARY:")
    print(result["hotel_summary"])

    print("\nHotel Agent test completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
