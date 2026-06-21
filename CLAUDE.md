# Stock Signal Agent — Claude Code Instructions

## Төслийн тухай
**Нэр:** Stock Signal Agent  
**Зориулалт:** Өдөр бүр хувьцааны дохио шинжилж Telegram-д Монголоор илгээх AI Agent  
**Stack:** Python 3.11 · LangGraph · Claude API · yfinance · Telegram Bot API · APScheduler  
**Deploy:** Render.com  

---

## Архитектур — LangGraph Multi-Agent

```
┌─────────────────────────────────────────────┐
│           LangGraph StateGraph               │
│                                              │
│  [market_fetcher] → [analyst] → [reporter]  │
│                                              │
│  Telegram Cron (APScheduler 08:00 JST)      │
└─────────────────────────────────────────────┘
```

### Агентууд (Nodes)
1. **market_fetcher** — yfinance-аас өгөгдөл татах (US + JP хувьцаа)
2. **analyst** — Claude Sonnet-аар техникийн шинжилгээ хийх
3. **reporter** — Монголоор тайлан бэлдэж Telegram-д илгээх

### State (TypedDict)
```python
class AgentState(TypedDict):
    tickers: list[str]
    market_data: dict
    analysis: str
    report: str
    sent: bool
```

---

## Файлын бүтэц

```
stock-signal-agent/
├── main.py              # FastAPI app + health endpoint
├── agent/
│   ├── __init__.py
│   ├── graph.py         # LangGraph StateGraph тодорхойлолт
│   ├── nodes.py         # market_fetcher, analyst, reporter nodes
│   └── state.py         # AgentState TypedDict
├── services/
│   ├── market.py        # yfinance wrapper
│   └── telegram.py      # Telegram Bot API
├── scheduler.py         # APScheduler — өдөр бүр 08:00 JST
├── requirements.txt
├── .env.example
├── .gitignore
├── Procfile             # Render deploy
└── README.md
```

---

## Хийх зүйлс — дараалал

### 1. Үндсэн бүтэц үүсгэх
- Дээрх файлуудыг бүгдийг үүсгэ
- `requirements.txt` бэлдэ

### 2. LangGraph graph.py
```python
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
```

### 3. market_fetcher node
- `yfinance` ашиглан тикер жагсаалт татах
- Default tickers: `["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"]`
- 1 сарын өгөгдөл + өнөөдрийн үнэ

### 4. analyst node
- Claude `claude-sonnet-4-6` ашиглах
- Монголоор шинжилгээ хийх
- Prompt:
```
Та хувьцааны мэргэжилтэн. Доорх өгөгдлийг шинжилж:
- Өсөх боломжтой 3 хувьцаа сонго
- Яагаад сонирхолтой вэ (катализатор)
- Анхаарах эрсдэл
- Watch level (ажиглах үнийн түвшин)
Монголоор бич. Мэргэжлийн, товч байх.
⚠️ Энэ нь мэдээлэл бөгөөд санхүүгийн зөвлөгөө биш.
```

### 5. reporter node
- Telegram Bot API-аар илгээх
- `TELEGRAM_BOT_TOKEN` болон `TELEGRAM_CHAT_ID` env-аас авах
- Markdown format ашиглах

### 6. scheduler.py
```python
from apscheduler.schedulers.background import BackgroundScheduler
import pytz

scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Tokyo"))
scheduler.add_job(run_agent, "cron", hour=8, minute=0, 
                  day_of_week="mon-fri")
```

### 7. main.py
```python
from fastapi import FastAPI
from scheduler import scheduler
from agent.graph import build_graph

app = FastAPI()

@app.on_event("startup")
async def startup():
    scheduler.start()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/run")
async def run_now():
    graph = build_graph()
    result = graph.invoke({"tickers": ["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"]})
    return {"status": "sent", "report": result["report"]}
```

---

## Requirements.txt

```
fastapi==0.115.0
uvicorn==0.30.0
langgraph==0.2.0
langchain-anthropic==0.2.0
anthropic==0.40.0
yfinance==0.2.40
python-telegram-bot==21.0
apscheduler==3.10.4
pytz==2024.1
python-dotenv==1.0.0
```

---

## Environment Variables (.env.example)

```
ANTHROPIC_API_KEY=sk-ant-...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

---

## Procfile (Render deploy)

```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

---

## .gitignore

```
.env
__pycache__/
*.pyc
.DS_Store
venv/
```

---

## Хориглох зүйлс
- `.env` файлыг GitHub-д push хийхгүй
- API key-г кодонд шууд бичихгүй
- LangChain framework ашиглахгүй — LangGraph шууд ашиглах

---

## Deploy — Render.com
1. GitHub-д push хийх
2. Render → New Web Service → repo холбох
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Environment variables нэмэх

## GitHub
Repo нэр: `stock-signal-agent`
Profile: github.com/shonhoonot