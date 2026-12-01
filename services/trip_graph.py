
from langgraph.graph import StateGraph, START, END

from schemas.trip_state import TripState

from agents.train_agent import train_agent
from agents.hotel_agent import hotel_agent
from agents.itinerary_agent import itinerary_agent
from agents.final_response_agent import final_response_agent

from services.budget_node import budget_node


def build_trip_graph():

    workflow = StateGraph(TripState)

    # Register all nodes
    workflow.add_node("train_agent", train_agent)
    workflow.add_node("hotel_agent", hotel_agent)
    workflow.add_node("itinerary_agent", itinerary_agent)
    workflow.add_node("budget_node", budget_node)
    workflow.add_node("final_response_agent", final_response_agent)

    # Run research agents in parallel
    workflow.add_edge(START, "train_agent")
    workflow.add_edge(START, "hotel_agent")
    workflow.add_edge(START, "itinerary_agent")

    # Wait for all research agents before calculating the budget
    workflow.add_edge("train_agent", "budget_node")
    workflow.add_edge("hotel_agent", "budget_node")
    workflow.add_edge("itinerary_agent", "budget_node")

    # Generate the final response after budget calculation
    workflow.add_edge("budget_node", "final_response_agent")

    workflow.add_edge("final_response_agent", END)

    return workflow.compile()


trip_graph = build_trip_graph()
