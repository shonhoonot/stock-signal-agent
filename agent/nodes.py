import json
import anthropic
from agent.state import AgentState
from services.market import fetch_market_data
from services.telegram import send_message


def market_fetcher(state: AgentState) -> AgentState:
    tickers = state.get("tickers", ["NVDA", "AAPL", "MSFT", "7203.T", "9984.T"])
    market_data = fetch_market_data(tickers)
    return {**state, "market_data": market_data}


def analyst(state: AgentState) -> AgentState:
    market_data = state["market_data"]

    data_summary = []
    for ticker, data in market_data.items():
        if "error" in data:
            data_summary.append(f"{ticker}: алдаа — {data['error']}")
        else:
            data_summary.append(
                f"{ticker}: Өнөөдрийн үнэ ${data['current_price']}, "
                f"1 сарын өөрчлөлт {data['monthly_return_pct']}%, "
                f"52 долоо хоногийн дээд ${data['52w_high']}, "
                f"52 долоо хоногийн доод ${data['52w_low']}, "
                f"Эзлэхүүн {data['volume']:,}"
            )

    data_text = "\n".join(data_summary)

    prompt = f"""Та хувьцааны мэргэжилтэн. Доорх өгөгдлийг шинжилж:
- Өсөх боломжтой 3 хувьцаа сонго
- Яагаад сонирхолтой вэ (катализатор)
- Анхаарах эрсдэл
- Watch level (ажиглах үнийн түвшин)
Монголоор бич. Мэргэжлийн, товч байх.
⚠️ Энэ нь мэдээлэл бөгөөд санхүүгийн зөвлөгөө биш.

Өгөгдөл:
{data_text}
"""

    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    analysis = message.content[0].text
    return {**state, "analysis": analysis}


def reporter(state: AgentState) -> AgentState:
    analysis = state["analysis"]
    market_data = state["market_data"]

    lines = ["📊 *Өдрийн Хувьцааны Тайлан*\n"]
    for ticker, data in market_data.items():
        if "error" not in data:
            change = data["monthly_return_pct"]
            arrow = "📈" if change and change > 0 else "📉"
            lines.append(f"{arrow} *{ticker}*: ${data['current_price']} ({change:+.2f}%)")

    lines.append("\n---\n")
    lines.append(analysis)

    report = "\n".join(lines)

    sent = send_message(report)
    return {**state, "report": report, "sent": sent}
