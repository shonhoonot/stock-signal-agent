import yfinance as yf
from datetime import datetime, timedelta


def fetch_market_data(tickers: list[str]) -> dict:
    end = datetime.today()
    start = end - timedelta(days=30)
    result = {}

    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
            info = stock.fast_info

            if hist.empty:
                continue

            result[ticker] = {
                "current_price": round(float(info.last_price), 2) if hasattr(info, "last_price") else None,
                "prev_close": round(float(info.previous_close), 2) if hasattr(info, "previous_close") else None,
                "52w_high": round(float(info.year_high), 2) if hasattr(info, "year_high") else None,
                "52w_low": round(float(info.year_low), 2) if hasattr(info, "year_low") else None,
                "volume": int(hist["Volume"].iloc[-1]) if not hist.empty else None,
                "avg_volume_10d": int(hist["Volume"].tail(10).mean()) if len(hist) >= 10 else None,
                "monthly_return_pct": round(
                    (hist["Close"].iloc[-1] - hist["Close"].iloc[0]) / hist["Close"].iloc[0] * 100, 2
                ) if len(hist) >= 2 else None,
                "close_30d": hist["Close"].round(2).tolist(),
                "dates_30d": [d.strftime("%Y-%m-%d") for d in hist.index],
            }
        except Exception as e:
            result[ticker] = {"error": str(e)}

    return result
