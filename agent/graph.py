from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import market_fetcher, analyst, reporter


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("market_fetcher", market_fetcher)
    graph.add_node("analyst", analyst)
    graph.add_node("reporter", reporter)
    graph.set_entry_point("market_fetcher")
    graph.add_edge("market_fetcher", "analyst")
    graph.add_edge("analyst", "reporter")
    graph.add_edge("reporter", END)
    return graph.compile()
