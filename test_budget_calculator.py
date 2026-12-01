
from services.budget_calculator import calculate_budget


def main():

    print("\n========== COMPLETE BUDGET TEST ==========")

    complete_budget = calculate_budget(
        travelers=2,
        trip_days=4,
        budget_inr=25000,
        train_fare_per_person_one_way=1500,
        hotel_price_per_room_per_night=2500,
        hotel_rooms=1,
        food_cost_per_person_per_day=500,
        local_transport_per_day=1000,
        attraction_cost_per_person=500
    )

    for key, value in complete_budget.items():
        print(f"{key}: {value}")

    print("\n========== INCOMPLETE BUDGET TEST ==========")

    incomplete_budget = calculate_budget(
        travelers=2,
        trip_days=4,
        budget_inr=25000,
        train_fare_per_person_one_way=1500,
        hotel_price_per_room_per_night=2500,
        hotel_rooms=1
    )

    for key, value in incomplete_budget.items():
        print(f"{key}: {value}")

    print("\nBudget calculator tests completed!")


if __name__ == "__main__":
    main()
