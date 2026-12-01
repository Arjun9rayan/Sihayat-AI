
import asyncio

from datetime import date

from schemas.trip_models import TripRequest
from agents.train_agent import train_agent


async def main():

    # Create sample travel request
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

    # Create initial shared state
    state = {
        "trip_request": request,
        "train_results": [],
        "hotel_results": [],
        "attraction_results": [],
        "transport_results": [],
        "itinerary": [],
        "errors": []
    }

    # Execute Train Agent
    result = await train_agent(state)

    print("\n========== TRAIN AGENT OUTPUT ==========")

    print("\nTRAIN DATA:")
    print(result["train_results"])

    print("\nGEMINI SUMMARY:")
    print(result["train_summary"])

    print("\nTrain Agent test completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
