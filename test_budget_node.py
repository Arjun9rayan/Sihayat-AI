
from datetime import date

from schemas.trip_models import TripRequest
from services.budget_node import budget_node


trip_request = TripRequest(
    source="Delhi",
    destination="Pune",
    start_date=date(2027, 1, 10),
    end_date=date(2027, 1, 14),
    travelers=2,
    budget_inr=25000,
    travel_class="3A",
    hotel_category="3-star",
    interests=["history", "food", "nature"]
)


# Illustrative test values only.
budget_inputs = {
    "train_fare_per_person_one_way": 1500,
    "hotel_price_per_room_per_night": 2500,
    "hotel_rooms": 1,
    "food_cost_per_person_per_day": 500,
    "local_transport_per_day": 1000,
    "attraction_cost_per_person": 500
}


initial_state = {
    "trip_request": trip_request,
    "budget_inputs": budget_inputs
}


result = budget_node(initial_state)

print("\n========== BUDGET NODE RESULT ==========")

for key, value in result["budget_breakdown"].items():
    print(f"{key}: {value}")
