from typing import TypedDict


class AgentState(TypedDict):
    tickers: list[str]
    market_data: dict
    analysis: str
    report: str
    sent: bool
