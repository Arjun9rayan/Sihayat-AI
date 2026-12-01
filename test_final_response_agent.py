
import asyncio

from schemas.trip_models import TripRequest
from agents.final_response_agent import final_response_agent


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

    # Sample data to test the final agent.
    # The train example is mock data, not a live schedule.

    state = {
        "trip_request": request,

        "train_results": [
            {
                "train_name": "Delhi Pune Express",
                "fare_inr": 1500,
                "notice": "Mock demonstration data"
            }
        ],

        "train_summary": (
            "A demonstration train option is available "
            "in the mock Railway MCP dataset."
        ),

        "hotel_results": [
            {
                "hotel_name": "Example Pune Hotel",
                "price": "Not verified",
                "notice": "Sample test data"
            }
        ],

        "hotel_summary": (
            "Hotel search results need verification "
            "for actual prices and availability."
        ),

        "attraction_results": [
            "Shaniwar Wada",
            "Aga Khan Palace",
            "Sinhagad Fort"
        ],

        "transport_results": [
            "Local buses",
            "Auto-rickshaws",
            "Taxi services"
        ],

        "itinerary": [
            {
                "day": 1,
                "title": "Historical Pune",
                "morning": "Visit Shaniwar Wada",
                "afternoon": "Explore nearby attractions",
                "evening": "Explore local food"
            }
        ],

        "errors": []
    }

    result = await final_response_agent(state)

    print("\n========== FINAL TRIP PLAN ==========\n")

    print(result["final_response"])

    print("\nFinal Response Agent test completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
