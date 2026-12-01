# Sihayat-AI ✈️

**An AI-powered multi-agent travel planner built with LangGraph, MCP,
Google Gemini, Tavily, FastAPI, and React.**

<img width="1877" height="1068" alt="image" src="https://github.com/user-attachments/assets/50a00816-18dc-4a97-90dd-4cf8a4182397" />
<img width="1906" height="830" alt="image" src="https://github.com/user-attachments/assets/777c8ed8-067d-42f8-b619-0d342520e829" />
<img width="1905" height="923" alt="image" src="https://github.com/user-attachments/assets/7218b7a6-8637-424b-a6db-2d4a1c4850bc" />




Sihayat-AI turns a user's travel preferences into a structured trip
plan. The user enters an origin, destination, dates, number of
travellers, budget, travel class, hotel category, and interests.
Specialized agents research transport, accommodation, attractions, and
local transport. A Python budget calculator estimates costs, and a final
agent combines the results into one response.

> **Project status:** Sihayat-AI is a travel-planning prototype, not a
> booking platform. The current Railway MCP server uses fictional
> demonstration train records. Tavily provides web research, not
> guaranteed live prices or availability. Budget calculations use
> estimates entered by the user.

## Contents

-   [Overview](#overview)
-   [Features](#features)
-   [Technology stack](#technology-stack)
-   [Architecture](#architecture)
-   [End-to-end workflow](#end-to-end-workflow)
-   [Agents](#agents)
-   [MCP integration](#mcp-integration)
-   [Shared state and data models](#shared-state-and-data-models)
-   [Budget calculation](#budget-calculation)
-   [Project structure](#project-structure)
-   [Setup and installation](#setup-and-installation)
-   [Environment variables](#environment-variables)
-   [Run the application](#run-the-application)
-   [API reference](#api-reference)
-   [Example request](#example-request)
-   [Testing](#testing)
-   [Limitations](#limitations)
-   [Future improvements](#future-improvements)

## Overview

Planning a trip involves researching several independent things:
transportation, hotels, attractions, local travel, and cost. Sihayat-AI
brings these tasks into one coordinated workflow.

Rather than asking one LLM prompt to handle everything, the application
separates research into specialized agents and coordinates them with
**LangGraph**.

### Features

-   Trip input: origin, destination, dates, traveller count, budget,
    travel class, hotel category, and interests.
-   Train route research through a dedicated Railway MCP server.
-   Hotel research through Tavily-powered web search.
-   Attraction research based on destination and user interests.
-   Local transportation research.
-   Gemini-generated day-wise itinerary.
-   Deterministic Python budget breakdown.
-   Consolidated travel plan.
-   React web interface with loading and error states.

## Technology stack

  -----------------------------------------------------------------------
  Technology                          Responsibility
  ----------------------------------- -----------------------------------
  Python                              Backend logic and budget
                                      calculations

  LangGraph                           Multi-agent workflow orchestration
                                      and shared state

  MCP                                 Standardized interface for external
                                      tools

  Google Gemini                       Research summarization, itinerary
                                      generation, final response

  Tavily                              Web research

  FastAPI                             REST API

  Pydantic                            Request validation and data models

  React                               Frontend

  Vite                                Frontend development and build
                                      tooling

  CSS                                 User interface styling

  uv                                  Python environment and dependency
                                      management
  -----------------------------------------------------------------------

## Architecture

Sihayat-AI has five logical layers:

1.  **Presentation:** React collects trip details and displays the
    result.
2.  **API:** FastAPI validates requests and invokes the graph.
3.  **Orchestration:** LangGraph coordinates agents and execution order.
4.  **AI and tools:** Gemini performs language-generation tasks; MCP
    exposes research tools.
5.  **Business logic:** Python calculates estimated trip costs
    deterministically.

### High-level system architecture

``` mermaid
flowchart TB
    USER["User"] --> FRONTEND["React Frontend"]
    FRONTEND --> API["FastAPI REST API"]
    API --> GRAPH["LangGraph Orchestrator"]

    GRAPH --> TRAIN["Train Agent"]
    GRAPH --> HOTEL["Hotel Agent"]
    GRAPH --> ITINERARY["Itinerary Agent"]

    TRAIN --> RAILWAY["Railway MCP Server"]
    HOTEL --> TAVILY["Tavily MCP Server"]
    ITINERARY --> TAVILY

    RAILWAY --> TRAIN_DATA["Train Research"]
    TAVILY --> HOTEL_DATA["Hotel Research"]
    TAVILY --> ATTRACTIONS["Attraction Research"]
    TAVILY --> TRANSPORT["Local Transport Research"]

    TRAIN_DATA --> BUDGET["Budget Node"]
    HOTEL_DATA --> BUDGET
    ATTRACTIONS --> BUDGET
    TRANSPORT --> BUDGET

    BUDGET --> FINAL["Final Response Agent"]
    FINAL --> API
    API --> FRONTEND
    FRONTEND --> RESULT["Travel Plan and Budget"]
```

### LangGraph workflow

The Train, Hotel, and Itinerary agents are independent research tasks.
LangGraph starts them from the same `START` node. They converge at the
Budget Node, which runs after all three branches complete. The Final
Response Agent then creates the consolidated response.

``` mermaid
flowchart TD
    START([START])
    START --> TRAIN["Train Agent"]
    START --> HOTEL["Hotel Agent"]
    START --> ITINERARY["Itinerary Agent"]

    TRAIN --> BUDGET["Budget Node"]
    HOTEL --> BUDGET
    ITINERARY --> BUDGET

    BUDGET --> FINAL["Final Response Agent"]
    FINAL --> END([END])
```

The graph is defined in `services/trip_graph.py`, compiled as
`trip_graph`, and invoked asynchronously by FastAPI using
`trip_graph.ainvoke(initial_state)`.

## End-to-end workflow

1.  The user enters trip preferences in React.
2.  React sends a JSON request to FastAPI.
3.  FastAPI validates the request using Pydantic and creates the initial
    LangGraph state.
4.  LangGraph starts the Train, Hotel, and Itinerary agents.
5.  The agents invoke MCP tools to retrieve research information.
6.  Gemini summarizes research and generates the itinerary.
7.  The Budget Node calculates estimated costs using Python.
8.  The Final Response Agent combines research, itinerary, and budget.
9.  FastAPI serializes the result as JSON.
10. React displays the generated travel plan.

## Agents

### 1. Train Agent --- `agents/train_agent.py`

**Purpose:** Retrieve and summarize train route information.

Process: 1. Reads source and destination from the trip request. 2.
Connects to the Railway MCP server through the MCP adapter. 3. Invokes
`search_train_routes(source, destination)`. 4. Receives train records
from the tool. 5. Passes the returned information to Gemini for
summarization. 6. Returns `train_results` and `train_summary` to the
shared state.

Railway MCP tools: - `search_train_routes(source, destination)` -
`get_train_details(train_number)`

**Data note:** The current Railway MCP server uses fictional
demonstration records. It is not connected to live Indian Railways data.
Train names, timings, fares, and availability must not be treated as
real.

### 2. Hotel Agent --- `agents/hotel_agent.py`

**Purpose:** Research accommodation options for the destination.

Process: 1. Reads destination, check-in and check-out dates, guest
count, and hotel preferences. 2. Connects to the Tavily MCP server. 3.
Invokes `search_hotels(...)`. 4. Receives hotel-related web research. 5.
Uses Gemini to summarize relevant findings. 6. Returns hotel results and
`hotel_summary` to the shared state.

Tavily MCP tools: - `search_hotels(...)` -
`search_hotel_details(hotel_name, city)`

Search results are not confirmed bookings or guaranteed live room prices
or availability.

### 3. Itinerary Agent --- `agents/itinerary_agent.py`

**Purpose:** Research attractions and local transportation, then
generate a day-wise itinerary.

Process: 1. Calculates the inclusive trip duration from the start and
end dates. 2. Invokes `search_attractions(city, interests, trip_days)`.
3. Invokes `search_local_transport(city, places)`. 4. Sends research and
trip preferences to Gemini. 5. Requests a structured JSON itinerary for
the trip duration. 6. Parses the generated JSON and returns itinerary,
attraction results, transport results, and summary to the shared state.

The implementation includes fallback handling for certain malformed or
unparseable model responses.

### 4. Final Response Agent --- `agents/final_response_agent.py`

**Purpose:** Turn the collected research into one readable travel plan.

It receives train, hotel, attraction, transport, itinerary, and budget
information. Gemini generates the natural-language response. The
deterministic budget section is generated by Python and appended to the
response.

## MCP integration

**MCP** means **Model Context Protocol**. It provides a standardized way
for an application to expose tools to an MCP client.

Sihayat-AI currently uses two MCP servers.

### Railway MCP server --- `mcp_servers/railway_server.py`

  --------------------------------------------------------------------------------
  Tool                                         Purpose
  -------------------------------------------- -----------------------------------
  `search_train_routes(source, destination)`   Searches the server's train route
                                               records

  `get_train_details(train_number)`            Retrieves details for a train
                                               record
  --------------------------------------------------------------------------------

The current implementation uses local demonstration records rather than
a live railway provider.

### Tavily MCP server --- `mcp_servers/tavily_server.py`

  --------------------------------------------------------------------------------------
  Tool                                               Purpose
  -------------------------------------------------- -----------------------------------
  `search_hotels(...)`                               Searches hotel-related information

  `search_hotel_details(hotel_name, city)`           Searches for details about a hotel

  `search_attractions(city, interests, trip_days)`   Researches attractions based on
                                                     destination and interests

  `search_local_transport(city, places)`             Researches local transportation
                                                     options
  --------------------------------------------------------------------------------------

### Example MCP interaction

``` mermaid
sequenceDiagram
    participant AGENT as Hotel Agent
    participant CLIENT as MCP Adapter / Client
    participant SERVER as Tavily MCP Server
    participant TAVILY as Tavily Search
    participant GEMINI as Gemini

    AGENT->>CLIENT: Connect to MCP server
    CLIENT->>SERVER: Initialize connection
    AGENT->>CLIENT: Invoke search_hotels
    CLIENT->>SERVER: Tool call and arguments
    SERVER->>TAVILY: Perform web search
    TAVILY-->>SERVER: Search results
    SERVER-->>CLIENT: MCP tool response
    CLIENT-->>AGENT: Research content
    AGENT->>GEMINI: Summarize research
    GEMINI-->>AGENT: Hotel summary
```

**Implementation detail:** Agents currently invoke their MCP tools
through the MCP adapter and then use Gemini to summarize the returned
information. They do not yet rely on Gemini to autonomously decide which
MCP tool to call.

## Shared state and data models

### Trip request --- `schemas/trip_models.py`

The `TripRequest` Pydantic model represents the user's trip details:
source, destination, dates, travellers, budget, travel class, hotel
category, and interests. It validates the date order and required
numeric constraints.

The same module defines models for train options, hotel options,
attractions, day plans, and budget breakdowns.

### LangGraph state --- `schemas/trip_state.py`

LangGraph nodes exchange information through a shared `TripState`
TypedDict.

  State field            Description
  ---------------------- ------------------------------------
  `trip_request`         Validated trip request
  `budget_inputs`        User-provided cost estimates
  `train_results`        Raw train tool results
  `train_summary`        Train summary
  `hotel_results`        Raw hotel tool results
  `hotel_summary`        Hotel summary
  `attraction_results`   Attraction research
  `transport_results`    Local transport research
  `itinerary`            Structured day-wise itinerary
  `itinerary_summary`    Itinerary summary
  `budget_breakdown`     Python-calculated budget
  `final_response`       Consolidated travel plan
  `errors`               Error information, where populated

Each agent returns the state fields it produces. LangGraph merges those
updates into the shared workflow state.

## Budget calculation

**Files:** `services/budget_calculator.py` and
`services/budget_node.py`.

Budget arithmetic is handled by Python rather than asking Gemini to
calculate totals. The calculator supports these optional user-provided
estimates:

-   `train_fare_per_person_one_way`
-   `hotel_price_per_room_per_night`
-   `hotel_rooms`
-   `food_cost_per_person_per_day`
-   `local_transport_per_day`
-   `attraction_cost_per_person`

Let `N` be the number of travellers, `D` the number of trip days, and
`R` the number of hotel rooms.

``` text
Train cost = One-way fare per person × N × 2

Hotel cost = Price per room per night × R × (D - 1)

Food cost = Food cost per person per day × N × D

Local transport cost = Local transport per day × D

Attraction cost = Attraction cost per person × N

Total estimated cost =
    Train cost
  + Hotel cost
  + Food cost
  + Local transport cost
  + Attraction cost
  + Miscellaneous cost
```

The train formula assumes two one-way journeys. Hotel nights are
calculated as trip days minus one.

The calculator returns a category breakdown, estimated total, budget
amount, remaining amount, completion status, and budget status. If
required estimates are missing, it marks the calculation incomplete
rather than presenting a partial subtotal as a complete estimate.

The Budget Node validates the supported budget input keys, calls
`calculate_budget(...)`, and stores the result in `budget_breakdown`.

**Important:** The current calculator uses user-provided estimates. It
does not automatically extract verified prices from Tavily search
results.

## Project structure

``` text
Sihayat-AI/
│
├── agents/
│   ├── train_agent.py
│   ├── hotel_agent.py
│   ├── itinerary_agent.py
│   └── final_response_agent.py
│
├── api/
│   ├── __init__.py
│   └── main.py
│
├── config/
│   └── llm.py
│
├── mcp_servers/
│   ├── railway_server.py
│   └── tavily_server.py
│
├── schemas/
│   ├── __init__.py
│   ├── trip_models.py
│   └── trip_state.py
│
├── services/
│   ├── trip_graph.py
│   ├── budget_node.py
│   └── budget_calculator.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── tests/
│   └── test_health.py
│
├── test_gemini.py
├── test_trip_graph.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

This tree shows the main files established during development. Your
local repository may contain additional files.

## Setup and installation

### Prerequisites

-   Python 3.12
-   `uv`
-   Node.js and npm
-   Google Gemini API key
-   Tavily API key

### 1. Clone the repository

``` bash
git clone https://github.com/<your-username>/Sihayat-AI.git
cd Sihayat-AI
```

Replace `<your-username>` with the GitHub account hosting the
repository.

### 2. Set up the Python environment

``` bash
uv sync
```

This installs dependencies declared in `pyproject.toml` and `uv.lock`.

### 3. Install frontend dependencies

``` bash
cd frontend
npm install
cd ..
```

## Environment variables

Create a local `.env` file in the project root. Use `.env.example` as a
template.

``` env
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Never commit the real `.env` file or publish API keys. Ensure `.env` is
ignored by Git.

## Run the application

Run the backend and frontend in two separate terminals.

### Terminal 1 --- FastAPI backend

From the project root:

``` bash
uv run uvicorn api.main:app --reload --port 8000
```

Backend URL: `http://localhost:8000`

Interactive API documentation: `http://localhost:8000/docs`

### Terminal 2 --- React frontend

From the project root:

``` bash
cd frontend
npm run dev
```

Vite typically serves the frontend at `http://localhost:5173`. Open the
URL printed in the terminal.

## API reference

  Method   Endpoint                Description
  -------- ----------------------- ---------------------------------
  `GET`    `/`                     API welcome message and status
  `GET`    `/api/health`           Backend health check
  `POST`   `/api/trips/generate`   Runs the trip-planning workflow

### Example request

Send this JSON to `POST /api/trips/generate`:

``` json
{
  "source": "Delhi",
  "destination": "Pune",
  "start_date": "2027-01-10",
  "end_date": "2027-01-14",
  "travelers": 2,
  "budget_inr": 25000,
  "travel_class": "3A",
  "hotel_category": "3-star",
  "interests": ["history", "food", "nature"],
  "budget_inputs": {
    "train_fare_per_person_one_way": 1500,
    "hotel_price_per_room_per_night": 2500,
    "hotel_rooms": 1,
    "food_cost_per_person_per_day": 500,
    "local_transport_per_day": 1000,
    "attraction_cost_per_person": 500
  }
}
```

A successful response includes `status`, `final_response`,
`train_summary`, `hotel_summary`, `itinerary_summary`, `itinerary`, and
`budget_breakdown`. Exact research content depends on the tool results
returned for the request.

## Testing

Run the graph integration test from the project root:

``` bash
uv run python test_trip_graph.py
```

Run the Gemini connectivity test:

``` bash
uv run python test_gemini.py
```

Run the current pytest suite:

``` bash
uv run pytest -v
```

The graph test exercises the agent workflow and budget node. The Gemini
test checks model connectivity. Pytest runs the tests currently present
in the repository.

## Limitations

1.  **Demonstration train data:** The Railway MCP server uses fictional
    sample records. It does not query live railway schedules, fares,
    seat availability, or bookings.
2.  **Web research is not confirmation:** Tavily results may be
    incomplete or outdated. Hotel rates, room availability, attraction
    opening hours, and transport fares should be checked with the
    relevant provider.
3.  **Manual budget estimates:** The calculator uses user-provided
    estimates. Search results are not automatically converted into
    verified budget inputs.
4.  **No booking functionality:** The application generates a plan; it
    does not book trains, hotels, tickets, or transport.
5.  **Tool selection:** Agents currently invoke MCP tools through the
    adapter and use Gemini to summarize results. They do not yet
    autonomously select tools through an LLM tool-calling loop.
6.  **Research quality:** Search results and generated summaries can be
    incomplete or inaccurate. Verify important travel details
    independently.

## Future improvements

-   Integrate a legitimate live transport data provider.
-   Add source links and timestamps to research results.
-   Extract candidate prices from research and validate them before
    using them in a budget.
-   Add confidence indicators and clearer handling of missing
    information.
-   Add agent-level retries, timeouts, and graceful degradation when a
    research service fails.
-   Persist trip plans so users can revisit previous trips.
-   Add human approval before any future booking or external action.
-   Expand automated API and agent tests.
-   Add structured logs and per-agent execution timing.

## Summary

Sihayat-AI combines multi-agent orchestration, MCP-based tool
integration, LLM-powered research summarization, itinerary generation,
and deterministic budget calculations.

**LangGraph coordinates the workflow, MCP connects agents to tools,
Gemini handles language-generation tasks, FastAPI exposes the backend,
React provides the user interface, and Python performs budget
calculations.**




## 🛠️ Software, Technologies & Tools Used

The following technologies and software tools are used to develop and run **Sihayat-AI**.

### 1. Programming Language & Development Environment

| Technology | Purpose |
|---|---|
| Python 3.12 | Primary programming language for backend development and agent implementation |
| Visual Studio Code | Code editor and development environment |
| Windows | Development operating system |
| uv | Python package management and virtual environment management |
| Git | Version control and source code management |
| GitHub | Source code hosting and project collaboration |
| Command Prompt (CMD) | Running commands and managing the development environment |

### 2. Backend Frameworks & Libraries

| Technology | Purpose |
|---|---|
| LangGraph | Multi-agent workflow orchestration, shared state management and parallel execution |
| LangChain | Integration with language models and external tools |
| FastMCP | Development of custom MCP servers |
| MCP Python SDK | Communication between MCP clients and servers |
| FastAPI | Building REST API endpoints and handling trip-generation requests |
| Pydantic | Input validation and structured data modelling |
| Uvicorn | ASGI server for running the FastAPI application |
| langchain-google-genai | Integration of Google Gemini with LangChain |
| tavily-python | Python integration with the Tavily Search API |
| python-dotenv | Loading environment variables and API credentials from `.env` |

### 3. AI Models & External Services

| Technology | Purpose |
|---|---|
| Google Gemini API | LLM-powered research summarization, itinerary generation and final travel plan generation |
| Gemini 3.5 Flash Lite | Language model configured for AI-powered tasks |
| Tavily Search API | Web research for hotels, tourist attractions and local transportation |

### 4. Protocols & Data Formats

| Technology | Purpose |
|---|---|
| Model Context Protocol (MCP) | Standardized communication between Python agents and external tool servers |
| REST API | Exposing the travel-planning workflow through HTTP endpoints |
| HTTP | Communication between API clients and the backend |
| JSON | Structured data exchange and itinerary generation |
| ASGI | Asynchronous server interface used by FastAPI and Uvicorn |

### 5. Testing & Documentation Tools

| Technology | Purpose |
|---|---|
| pytest | Testing Python modules and application functionality |
| Swagger UI / OpenAPI | Interactive API documentation and endpoint testing through FastAPI |
| Mermaid | Creating architecture diagrams and workflow visualizations in the README |
| Markdown | Project documentation |

### 6. Configuration & Dependency Management

| Technology | Purpose |
|---|---|
| `.env` | Securely storing API keys and environment-specific configuration |
| `.gitignore` | Excluding sensitive files and unnecessary files from version control |
| `pyproject.toml` | Managing Python project configuration and dependencies |
| `uv.lock` | Maintaining reproducible dependency versions |
| `.venv` | Isolated Python virtual environment for project dependencies |

---

### Core Technology Stack

The primary technologies powering Sihayat-AI are:

- **Language:** Python
- **Agent Orchestration:** LangGraph
- **LLM Framework:** LangChain
- **Agent Communication:** Model Context Protocol (MCP)
- **MCP Server Development:** FastMCP
- **LLM:** Google Gemini 3.5 Flash Lite
- **Web Research:** Tavily Search API
- **Backend API:** FastAPI
- **Data Validation:** Pydantic
- **ASGI Server:** Uvicorn
- **Package Management:** uv
- **Version Control:** Git and GitHub

### Development Notes

- The Railway MCP server currently uses predefined mock train records rather than a live railway API.
- Tavily is used to retrieve web-based information; hotel prices and availability are not guaranteed.
- Budget calculations are performed using deterministic Python logic rather than relying on LLM-generated arithmetic.
- API credentials are stored in environment variables and should never be committed to the public GitHub repository.
