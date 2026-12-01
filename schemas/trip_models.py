
from datetime import date
from pydantic import BaseModel, Field, model_validator


class TripRequest(BaseModel):
    """Validates the user's travel requirements."""

    source: str = Field(
        min_length=2,
        description="Starting city"
    )

    destination: str = Field(
        min_length=2,
        description="Destination city"
    )

    start_date: date

    end_date: date

    travelers: int = Field(
        default=1,
        ge=1,
        description="Number of travellers"
    )

    budget_inr: float = Field(
        gt=0,
        description="Total trip budget in INR"
    )

    travel_class: str = "3A"

    hotel_category: str = "3-star"

    interests: list[str] = Field(
        default_factory=lambda: ["sightseeing", "food"]
    )

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError(
                "End date must be after start date."
            )

        return self


class TrainOption(BaseModel):
    """Structured train information."""

    train_number: str
    train_name: str
    departure: str
    arrival: str
    duration: str
    estimated_fare: float


class HotelOption(BaseModel):
    """Structured hotel information."""

    hotel_name: str
    location: str
    estimated_price_per_night: float
    rating: str = "Not available"
    booking_url: str = ""


class AttractionOption(BaseModel):
    """Structured tourist attraction information."""

    name: str
    location: str
    description: str = ""
    estimated_visit_duration: str = "Not available"
    entry_fee: str = "Not available"


class DayPlan(BaseModel):
    """One day's travel itinerary."""

    day: int
    title: str
    activities: list[str]
    estimated_cost: float = 0


class BudgetBreakdown(BaseModel):
    """Estimated trip budget."""

    train_cost: float = 0
    hotel_cost: float = 0
    food_cost: float = 0
    local_transport_cost: float = 0
    attraction_cost: float = 0
    miscellaneous_cost: float = 0
    total_estimated_cost: float = 0
