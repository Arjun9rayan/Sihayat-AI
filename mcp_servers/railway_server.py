
from fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("TripMate Railway Server")

# Sample train database (fictional demonstration data)
TRAINS = [
    {
        "train_number": "DEMO001",
        "train_name": "Delhi Pune Express",
        "source": "Delhi",
        "destination": "Pune",
        "departure": "18:00",
        "arrival": "12:00",
        "duration": "18 hours",
        "estimated_fare": 1500
    },
    {
        "train_number": "DEMO002",
        "train_name": "Demo Superfast Express",
        "source": "Delhi",
        "destination": "Pune",
        "departure": "21:00",
        "arrival": "15:30",
        "duration": "18 hours 30 minutes",
        "estimated_fare": 1800
    },
    {
        "train_number": "DEMO003",
        "train_name": "Pune Mumbai Express",
        "source": "Mumbai",
        "destination": "Pune",
        "departure": "08:00",
        "arrival": "12:00",
        "duration": "4 hours",
        "estimated_fare": 500
    }
]


@mcp.tool
def search_train_routes(source: str, destination: str) -> list:
    """
    Search for trains between two cities.

    Args:
        source: Starting city.
        destination: Destination city.
    """

    results = [
        train for train in TRAINS
        if train["source"].lower() == source.lower()
        and train["destination"].lower() == destination.lower()
    ]

    if not results:
        return [
            {
                "message": f"No demonstration trains found from {source} to {destination}."
            }
        ]

    return results


@mcp.tool
def get_train_details(train_number: str) -> dict:
    """
    Get details of a train using its train number.
    """

    for train in TRAINS:
        if train["train_number"] == train_number:
            return train

    return {
        "error": f"Train {train_number} not found."
    }


if __name__ == "__main__":
    # Run MCP server using standard input/output transport
    mcp.run(transport="stdio")
