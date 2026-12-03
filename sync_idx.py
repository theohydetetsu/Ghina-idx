from datetime import datetime
import numpy as np
import pandas as pd
import pytz
import requests
import yfinance as yf

FIREBASE_URL = "https://portal-rt-05-default-rtdb.asia-southeast1.firebasedatabase.app/jidx_v1/market_sync.json"

ROSTER = [
    {"ticker": "BBCA.JK", "code": "BBCA", "name": "Bank Central Asia", "sector": "BIG BANK"},
    {"ticker": "BBRI.JK", "code": "BBRI", "name": "Bank Rakyat Indonesia", "sector": "BIG BANK"},
    {"ticker": "BMRI.JK", "code": "BMRI", "name": "Bank Mandiri", "sector": "BIG BANK"},
    {"ticker": "BBNI.JK", "code": "BBNI", "name": "Bank Negara Indonesia", "sector": "BIG BANK"},
    {"ticker": "TLKM.JK", "code": "TLKM", "name": "Telkom Indonesia", "sector": "BLUECHIP"},
    {"ticker": "ASII.JK", "code": "ASII", "name": "Astra International", "sector": "BLUECHIP"},
    {"ticker": "UNTR.JK", "code": "UNTR", "name": "United Tractors", "sector": "BLUECHIP"},
    {"ticker": "ICBP.JK", "code": "ICBP", "name": "Indofood CBP (Salim)", "sector": "BLUECHIP"},
    {"ticker": "ADRO.JK", "code": "ADRO", "name": "Alamtri Resources", "sector": "KONGLO"},
    {"ticker": "AMMN.JK", "code": "AMMN", "name": "Amman Mineral", "sector": "KONGLO"},
    {"ticker": "TPIA.JK", "code": "TPIA", "name": "Chandra Asri (Barito)", "sector": "KONGLO"},
    {"ticker": "BREN.JK", "code": "BREN", "name": "Barito Renewables", "sector": "KONGLO"},
]


def detect_fvg(df):
    if len(df) < 3:
        return "NONE", 0.0
    c1, c2, c3 = df.iloc[-3], df.iloc[-2], df.iloc[-1]
    if c1["High"] < c3["Low"] and c2["Close"] > c2["Open"]:
        return "BULLISH_FVG", float(c3["Low"])
    if c1["Low"] > c3["High"] and c2["Close"] < c2["Open"]:
        return "BEARISH_FVG", float(c3["High"])
    return "NONE", 0.0


def serialize_candles(df):
    out = []
    for idx, row in df.tail(60).iterrows():
        ts = int(idx.timestamp() * 1000) if hasattr(idx, "timestamp") else 0
        out.append({
            "t": ts,
            "Open": round(float(row["Open"]), 2),
            "High": round(float(row["High"]), 2),
            "Low": round(float(row["Low"]), 2),
            "Close": round(float(row["Close"]), 2),
            "Volume": int(row["Volume"]) if not pd.isna(row["Volume"]) else 0,
        })
    return out


def fetch_macro_benchmarks():
    ihsg = {"price": 0.0, "chgPct": 0.0, "trend": "NEUTRAL", "score": 0}
    usdidr = {"price": 15900.0, "chgPct": 0.0}
    try:
        df_jk = yf.Ticker("^JKSE").history(period="3mo", interval="1d").ffill()
        if len(df_jk) >= 20:
            ema20 = df_jk["Close"].ewm(span=20, adjust=False).mean().iloc[-1]
            last_c = float(df_jk["Close"].iloc[-1])
            prev_c = float(df_jk["Close"].iloc[-2])
            chg = ((last_c - prev_c) / prev_c) * 100 if prev_c else 0.0
            trend = "BULLISH" if last_c > ema20 else "BEARISH"
            ihsg = {
                "price": round(last_c, 2),
                "chgPct": round(chg, 2),
                "trend": trend,
                "score": 15 if trend == "BULLISH" else -15,
            }
    except Exception:
        pass

    try:
        df_fx = yf.Ticker("IDR=X").history(period="5d", interval="1d").ffill()
        if len(df_fx) >= 2:
            last_fx = float(df_fx["Close"].iloc[-1])
            prev_fx = float(df_fx["Close"].iloc[-2])
            chg_fx = ((last_fx - prev_fx) / prev_fx) * 100 if prev_fx else 0.0
            usdidr = {"price": round(last_fx, 0), "chgPct": round(chg_fx, 2)}
    except Exception:
        pass

    return ihsg, usdidr


def analyze_stock(meta, ihsg_score):
    try:
        tk = yf.Ticker(meta["ticker"])
        df_h1 = tk.history(period="2mo", interval="1h").ffill()
        if len(df_h1) < 30:
            df_h1 = tk.history(period="6mo", interval="1d").ffill()
        if len(df_h1) < 30:
            return None

        df_m15 = tk.history(period="5d", interval="15m").ffill()
        df_d1 = tk.history(period="6mo", interval="1d").ffill()
        df_h4 = df_h1.resample("4h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()

        fvg_type, fvg_price = detect_fvg(df_h1)
        avg_vol = df_h1["Volume"].rolling(20).mean().iloc[-1]
        curr_vol = df_h1["Volume"].iloc[-1]
        rvol = float(curr_vol / avg_vol) if avg_vol and avg_vol > 0 else 1.0
        vol_spike = rvol > 1.5

        swing_high = float(df_h1["High"].rolling(20).max().iloc[-2])
        swing_low = float(df_h1["Low"].rolling(20).min().iloc[-2])

        df_h1["EMA20"] = df_h1["Close"].ewm(span=20, adjust=False).mean()
        df_h1["EMA50"] = df_h1["Close"].ewm(span=50, adjust=False).mean()

        delta = df_h1["Close"].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        df_h1["RSI"] = 100 - (100 / (1 + gain / (loss + 1e-10)))

        df_h1["MACD"] = df_h1["Close"].ewm(span=12, adjust=False).mean() - df_h1["Close"].ewm(span=26, adjust=False).mean()
        df_h1["Signal"] = df_h1["MACD"].ewm(span=9, adjust=False).mean()

        tr = np.maximum(
            df_h1["High"] - df_h1["Low"],
            np.maximum(np.abs(df_h1["High"] - df_h1["Close"].shift()), np.abs(df_h1["Low"] - df_h1["Close"].shift())),
        )
        df_h1["ATR"] = pd.Series(tr, index=df_h1.index).rolling(14).mean()

        high_diff = df_h1["High"].diff()
        low_diff = df_h1["Low"].shift() - df_h1["Low"]
        df_h1["+DM"] = np.where((high_diff > low_diff) & (high_diff > 0), high_diff, 0.0)
        df_h1["-DM"] = np.where((low_diff > high_diff) & (low_diff > 0), low_diff, 0.0)
        df_h1["+DI"] = 100 * (df_h1["+DM"].ewm(alpha=1 / 14, adjust=False).mean() / (df_h1["ATR"] + 1e-10))
        df_h1["-DI"] = 100 * (df_h1["-DM"].ewm(alpha=1 / 14, adjust=False).mean() / (df_h1["ATR"] + 1e-10))
        df_h1["DX"] = 100 * np.abs(df_h1["+DI"] - df_h1["-DI"]) / (df_h1["+DI"] + df_h1["-DI"] + 1e-10)
        df_h1["ADX"] = df_h1["DX"].ewm(alpha=1 / 14, adjust=False).mean()

        df_h4["EMA20"] = df_h4["Close"].ewm(span=20, adjust=False).mean()
        df_d1["EMA20"] = df_d1["Close"].ewm(span=20, adjust=False).mean()

        last = df_h1.iloc[-1]
        last_h4 = df_h4.iloc[-1] if not df_h4.empty else last
        last_d1 = df_d1.iloc[-1] if not df_d1.empty else last

        h1_trend = "UP" if last["Close"] > last["EMA20"] else "DOWN"
        h4_trend = "UP" if last_h4["Close"] > last_h4["EMA20"] else "DOWN"
        d1_trend = "UP" if last_d1["Close"] > last_d1["EMA20"] else "DOWN"

        tech_score = 0
        if h1_trend == h4_trend == d1_trend == "UP":
            tech_score += 30
        elif h1_trend == h4_trend == d1_trend == "DOWN":
            tech_score -= 30

        if last["EMA20"] > last["EMA50"]:
            tech_score += 15
        elif last["EMA20"] < last["EMA50"]:
            tech_score -= 15

        if last["MACD"] > last["Signal"]:
            tech_score += 15
        elif last["MACD"] < last["Signal"]:
            tech_score -= 15

        if 40 <= last["RSI"] <= 68 and tech_score > 0:
            tech_score += 10
        elif 32 <= last["RSI"] <= 60 and tech_score < 0:
            tech_score -= 10

        if vol_spike and tech_score > 0:
            tech_score += 15
        elif vol_spike and tech_score < 0:
            tech_score -= 15

        if last["ADX"] > 25:
            tech_score = int(tech_score * 1.25)
            regime = "📈 TRENDING"
        elif last["ADX"] < 20:
            tech_score = int(tech_score * 0.4)
            regime = "⚠️ CHOPPY"
        else:
            regime = "🔄 NEUTRAL"

        prev_d1 = float(df_d1["Close"].iloc[-2]) if len(df_d1) >= 2 else float(last["Close"])
        chg_pct = ((float(last["Close"]) - prev_d1) / prev_d1) * 100 if prev_d1 else 0.0

        return {
            "TICKER": meta["ticker"],
            "CODE": meta["code"],
            "NAME": meta["name"],
            "SECTOR": meta["sector"],
            "PRICE": round(float(last["Close"]), 0),
            "CHG_PCT": round(chg_pct, 2),
            "EMA20": round(float(last["EMA20"]), 2),
            "EMA50": round(float(last["EMA50"]), 2),
            "RSI": round(float(last["RSI"]), 2),
            "ADX": round(float(last["ADX"]), 2),
            "RVOL": round(rvol, 2),
            "VOL_SPIKE": vol_spike,
            "REGIME": regime,
            "ATR": round(float(last["ATR"]), 2),
            "MTF": f"{d1_trend} | {h4_trend} | {h1_trend}",
            "TECH_SCORE": int(tech_score),
            "IHSG_BIAS": ihsg_score,
            "SWING_HIGH": round(swing_high, 0),
            "SWING_LOW": round(swing_low, 0),
            "FVG_TYPE": fvg_type,
            "FVG_PRICE": round(float(fvg_price), 0),
            "candles": {
                "15m": serialize_candles(df_m15 if len(df_m15) >= 20 else df_h1),
                "1h": serialize_candles(df_h1),
                "1d": serialize_candles(df_d1 if len(df_d1) >= 20 else df_h1),
            },
        }
    except Exception as exc:
        print(f"Error {meta['ticker']}: {exc}")
        return None


def main():
    ihsg, usdidr = fetch_macro_benchmarks()
    stocks = []
    for meta in ROSTER:
        item = analyze_stock(meta, ihsg["score"])
        if item:
            stocks.append(item)

    now_wib = datetime.now(pytz.timezone("Asia/Jakarta"))
    payload = {
        "updatedAt": int(now_wib.timestamp() * 1000),
        "updatedWib": now_wib.strftime("%d %b %Y • %H:%M:%S WIB"),
        "dataFeedSource": "YFINANCE IDX REAL",
        "ihsg": ihsg,
        "usdidr": usdidr,
        "biRate": 6.00,
        "stocks": stocks,
    }
    resp = requests.put(FIREBASE_URL, json=payload, timeout=20)
    print(f"Firebase IDX sync: {resp.status_code} | stocks: {len(stocks)} | IHSG: {ihsg['price']}")
    resp.raise_for_status()


if __name__ == "__main__":
    main()
