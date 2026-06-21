from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

from scheduler import scheduler
from agent.graph import build_graph


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/run")
async def run_now():
    graph = build_graph()
    result = graph.invoke({"tickers": ["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"]})
    return {"status": "sent", "report": result["report"]}
