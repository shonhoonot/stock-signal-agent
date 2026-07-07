# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Stock Signal Agent — a LangGraph-based AI agent that analyzes US and Japanese stocks daily and sends a report **in Mongolian** to Telegram. Deployed on Render.com as a FastAPI web service with an in-process APScheduler cron job.

## Commands

```bash
pip install -r requirements.txt          # install dependencies
uvicorn main:app --reload                # run locally (loads .env via python-dotenv)
curl localhost:8000/run                  # trigger the full pipeline manually
curl localhost:8000/health               # health check
```

There is no test suite or linter configured.

Required environment variables (see `.env.example`): `ANTHROPIC_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`. Copy `.env.example` to `.env` for local runs — `send_message()` raises if the Telegram variables are unset, so the pipeline fails at the reporter step without them.

## Architecture

A three-node LangGraph `StateGraph` pipeline, executed linearly:

```
market_fetcher → analyst → reporter → END
```

- **`agent/state.py`** — `AgentState` TypedDict shared by all nodes: `tickers`, `market_data`, `analysis`, `report`, `sent`. Nodes return `{**state, ...updates}`.
- **`agent/nodes.py`** — the three node functions:
  - `market_fetcher`: fetches 30-day history + current price via `services/market.py` (yfinance). Per-ticker failures are stored as `{"error": ...}` in `market_data` rather than raised — downstream nodes must handle this shape.
  - `analyst`: calls the Anthropic API directly (`anthropic.Anthropic()`, model `claude-sonnet-4-6`) with a Mongolian-language prompt asking for 3 picks, catalysts, risks, and watch levels.
  - `reporter`: formats a Markdown report (Mongolian headers, per-ticker price lines) and sends it via `services/telegram.py`, which POSTs to the Telegram Bot API with `httpx` (not the `python-telegram-bot` library, despite it being in requirements).
- **`agent/graph.py`** — `build_graph()` wires the nodes and compiles the graph. The graph is rebuilt on each invocation.
- **`scheduler.py`** — module-level `BackgroundScheduler` (Asia/Tokyo) that runs the pipeline weekdays at 08:00 JST.
- **`main.py`** — FastAPI app; starts/stops the scheduler via the lifespan context manager, exposes `/health` and `/run`. `load_dotenv()` is called before importing `scheduler`/`agent` so env vars are available at import time — preserve this import order.

Default tickers (`["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"]`) are duplicated in `main.py`, `scheduler.py`, and as the fallback in `market_fetcher` — update all three if changing them.

## Conventions

- **All user-facing text is in Mongolian** — Claude prompts, Telegram reports, and error messages. Keep the financial-advice disclaimer (⚠️ Энэ нь мэдээлэл бөгөөд санхүүгийн зөвлөгөө биш) in the analyst prompt.
- Use LangGraph directly — do not introduce LangChain framework abstractions (chains, agents, etc.).
- Anthropic model: `claude-sonnet-4-6`.
- Telegram messages use `parse_mode: "Markdown"` — escape or avoid characters that break Telegram Markdown when changing report formatting.

## Deployment

Render.com web service. `Procfile`: `web: uvicorn main:app --host 0.0.0.0 --port $PORT`. Build command: `pip install -r requirements.txt`. Environment variables are set in the Render dashboard, never committed.
