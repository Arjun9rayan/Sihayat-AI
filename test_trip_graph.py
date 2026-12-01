
import asyncio

from schemas.trip_models import TripRequest
from services.trip_graph import trip_graph


async def main():

    # Create the user's trip request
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

    # Illustrative budget inputs for testing only.
    # These are NOT verified live prices.
    budget_inputs = {
        "train_fare_per_person_one_way": 1500,
        "hotel_price_per_room_per_night": 2500,
        "hotel_rooms": 1,
        "food_cost_per_person_per_day": 500,
        "local_transport_per_day": 1000,
        "attraction_cost_per_person": 500
    }

    # Initialize the shared LangGraph state
    initial_state = {
        "trip_request": request,
        "budget_inputs": budget_inputs,
        "train_results": [],
        "hotel_results": [],
        "attraction_results": [],
        "transport_results": [],
        "itinerary": [],
        "errors": []
    }

    print("\n======================================")
    print("       TRIPMATE AI STARTED")
    print("======================================")

    # Execute the complete workflow
    result = await trip_graph.ainvoke(initial_state)

    print("\n======================================")
    print("       FINAL TRAVEL PLAN")
    print("======================================\n")

    print(result.get(
        "final_response",
        "No final response was generated."
    ))

    print("\n======================================")
    print("       DETERMINISTIC BUDGET RESULT")
    print("======================================")

    print(result.get("budget_breakdown", "No budget result found."))

    print("\n======================================")
    print("       WORKFLOW COMPLETED")
    print("======================================")


if __name__ == "__main__":
    asyncio.run(main())
