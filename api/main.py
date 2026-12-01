
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from pydantic import Field

from schemas.trip_models import TripRequest
from services.trip_graph import trip_graph

from pydantic import BaseModel


app = FastAPI(
    title="TripMate AI API",
    description="AI-powered multi-agent travel planner",
    version="1.0.0"
)


# Allow requests from our React frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TripGenerationRequest(TripRequest):
    """Trip details plus optional user-provided budget estimates."""

    budget_inputs: dict = Field(default_factory=dict)


@app.get("/")
async def home():
    return {
        "message": "Welcome to TripMate AI API",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "TripMate AI"
    }


@app.post("/api/trips/generate")
async def generate_trip(request: TripGenerationRequest):

    try:
        print("\n[API] Received a new trip request.")

        # Separate trip details from optional budget estimates.
        trip_data = request.model_dump(
            exclude={"budget_inputs"}
        )

        trip_request = TripRequest(**trip_data)

        # Initial shared state for LangGraph.
        initial_state = {
            "trip_request": trip_request,
            "budget_inputs": request.budget_inputs,
            "train_results": [],
            "hotel_results": [],
            "attraction_results": [],
            "transport_results": [],
            "itinerary": [],
            "errors": []
        }

        print("[API] Starting LangGraph workflow...")

        # Run the complete multi-agent workflow.
        result = await trip_graph.ainvoke(initial_state)

        print("[API] LangGraph workflow completed.")

        # Return only the fields needed by the frontend.
        response_data = {
            "status": "success",
            "final_response": result.get("final_response", ""),
            "train_summary": result.get("train_summary", ""),
            "hotel_summary": result.get("hotel_summary", ""),
            "itinerary_summary": result.get("itinerary_summary", ""),
            "itinerary": result.get("itinerary", []),
            "budget_breakdown": result.get("budget_breakdown", {})
        }

        return jsonable_encoder(response_data)

    except Exception as error:
        print(f"[API ERROR] {error}")

        raise HTTPException(
            status_code=500,
            detail=f"Trip generation failed: {str(error)}"
        )
