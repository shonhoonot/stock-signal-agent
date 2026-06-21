import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from agent.graph import build_graph


def run_agent():
    graph = build_graph()
    graph.invoke({"tickers": ["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"]})


scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Tokyo"))
scheduler.add_job(run_agent, "cron", hour=8, minute=0, day_of_week="mon-fri")
