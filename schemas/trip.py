
from datetime import date
from pydantic import BaseModel, Field, model_validator


class TripRequest(BaseModel):
    """Validated travel requirements supplied by the user."""

    source_city: str = Field(min_length=2)
    destination_city: str = Field(min_length=2)

    start_date: date
    end_date: date

    guests: int = Field(default=1, ge=1)
    budget_inr: float = Field(gt=0)

    interests: list[str] = Field(
        default_factory=lambda: ["sightseeing"]
    )

    preferred_hotel_area: str | None = None
    hotel_category: str = "3-star"

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError(
                "End date must be after start date."
            )
        return self

    @property
    def trip_days(self) -> int:
        return (self.end_date - self.start_date).days



class TrainOption(BaseModel):
    train_number: str
    train_name: str
    source: str
    destination: str
    departure: str | None = None
    arrival: str | None = None
    duration: str | None = None
    estimated_fare_inr: float | None = None


class HotelOption(BaseModel):
    name: str
    location: str | None = None
    price_per_night_inr: float | None = None
    rating: float | None = None
    booking_url: str | None = None
    amenities: list[str] = Field(default_factory=list)


class Attraction(BaseModel):
    name: str
    location: str | None = None
    description: str | None = None
    estimated_visit_hours: float | None = None
    entry_fee_inr: float | None = None
    source_url: str | None = None


class DayPlan(BaseModel):
    day_number: int = Field(ge=1)
    theme: str
    activities: list[Attraction]


class ItineraryPlan(BaseModel):
    days: list[DayPlan]
