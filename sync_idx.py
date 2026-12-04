from datetime import datetime
import numpy as np
import pandas as pd
import pytz
import requests
import yfinance as yf

FIREBASE_URL = "https://portal-rt-05-default-rtdb.asia-southeast1.firebasedatabase.app/jidx_v1/market_sync.json"

ROSTER = [
    # BAKRIE (5)
    {"ticker": "BUMI.JK", "code": "BUMI", "name": "Bumi Resources", "sector": "BAKRIE"},
    {"ticker": "BRMS.JK", "code": "BRMS", "name": "Bumi Resources Minerals", "sector": "BAKRIE"},
    {"ticker": "ENRG.JK", "code": "ENRG", "name": "Energi Mega Persada", "sector": "BAKRIE"},
    {"ticker": "BNBR.JK", "code": "BNBR", "name": "Bakrie & Brothers", "sector": "BAKRIE"},
    {"ticker": "VKTR.JK", "code": "VKTR", "name": "VKTR Teknologi Mobilitas", "sector": "BAKRIE"},
    # PRAJOGO PANGESTU (5)
    {"ticker": "BRPT.JK", "code": "BRPT", "name": "Barito Pacific", "sector": "PRAJOGO"},
    {"ticker": "TPIA.JK", "code": "TPIA", "name": "Chandra Asri Pacific", "sector": "PRAJOGO"},
    {"ticker": "BREN.JK", "code": "BREN", "name": "Barito Renewables", "sector": "PRAJOGO"},
    {"ticker": "CUAN.JK", "code": "CUAN", "name": "Petrindo Jaya Kreasi", "sector": "PRAJOGO"},
    {"ticker": "PTRO.JK", "code": "PTRO", "name": "Petrosea", "sector": "PRAJOGO"},
    # DANANTARA / BUMN (5)
    {"ticker": "BMRI.JK", "code": "BMRI", "name": "Bank Mandiri", "sector": "DANANTARA"},
    {"ticker": "BBRI.JK", "code": "BBRI", "name": "Bank Rakyat Indonesia", "sector": "DANANTARA"},
    {"ticker": "BBNI.JK", "code": "BBNI", "name": "Bank Negara Indonesia", "sector": "DANANTARA"},
    {"ticker": "TLKM.JK", "code": "TLKM", "name": "Telkom Indonesia", "sector": "DANANTARA"},
    {"ticker": "ANTM.JK", "code": "ANTM", "name": "Aneka Tambang (MIND ID)", "sector": "DANANTARA"},
    # ASTRA (5)
    {"ticker": "ASII.JK", "code": "ASII", "name": "Astra International", "sector": "ASTRA"},
    {"ticker": "UNTR.JK", "code": "UNTR", "name": "United Tractors", "sector": "ASTRA"},
    {"ticker": "AUTO.JK", "code": "AUTO", "name": "Astra Otoparts", "sector": "ASTRA"},
    {"ticker": "AALI.JK", "code": "AALI", "name": "Astra Agro Lestari", "sector": "ASTRA"},
    {"ticker": "ASGR.JK", "code": "ASGR", "name": "Astra Graphia", "sector": "ASTRA"},
    # SALIM (5)
    {"ticker": "INDF.JK", "code": "INDF", "name": "Indofood Sukses Makmur", "sector": "SALIM"},
    {"ticker": "ICBP.JK", "code": "ICBP", "name": "Indofood CBP", "sector": "SALIM"},
    {"ticker": "AMMN.JK", "code": "AMMN", "name": "Amman Mineral", "sector": "SALIM"},
    {"ticker": "SIMP.JK", "code": "SIMP", "name": "Salim Ivomas Pratama", "sector": "SALIM"},
    {"ticker": "LSIP.JK", "code": "LSIP", "name": "PP London Sumatra", "sector": "SALIM"},
    # DJARUM (5)
    {"ticker": "BBCA.JK", "code": "BBCA", "name": "Bank Central Asia", "sector": "DJARUM"},
    {"ticker": "TOWR.JK", "code": "TOWR", "name": "Sarana Menara Nusantara", "sector": "DJARUM"},
    {"ticker": "BELI.JK", "code": "BELI", "name": "Blibli (Global Digital)", "sector": "DJARUM"},
    {"ticker": "HEAL.JK", "code": "HEAL", "name": "Medikaloka Hermina", "sector": "DJARUM"},
    {"ticker": "DATA.JK", "code": "DATA", "name": "Remala Abadi", "sector": "DJARUM"},
    # THOHIR (5)
    {"ticker": "ADRO.JK", "code": "ADRO", "name": "Alamtri Resources", "sector": "THOHIR"},
    {"ticker": "ADMR.JK", "code": "ADMR", "name": "Adaro Minerals Indonesia", "sector": "THOHIR"},
    {"ticker": "AADI.JK", "code": "AADI", "name": "Adaro Andalan Indonesia", "sector": "THOHIR"},
    {"ticker": "MDKA.JK", "code": "MDKA", "name": "Merdeka Copper Gold", "sector": "THOHIR"},
    {"ticker": "ESSA.JK", "code": "ESSA", "name": "ESSA Industries", "sector": "THOHIR"},
    # H. ISAM / JHONLIN (4)
    {"ticker": "JARR.JK", "code": "JARR", "name": "Jhonlin Agro Raya", "sector": "H. ISAM"},
    {"ticker": "PGUN.JK", "code": "PGUN", "name": "Pradiksi Gunatama", "sector": "H. ISAM"},
    {"ticker": "TEBE.JK", "code": "TEBE", "name": "Dana Brata Luhur", "sector": "H. ISAM"},
    {"ticker": "PACK.JK", "code": "PACK", "name": "Abadi Nusantara Hijau", "sector": "H. ISAM"},
    # SINARMAS (5)
    {"ticker": "DSSA.JK", "code": "DSSA", "name": "Dian Swastatika Sentosa", "sector": "SINARMAS"},
    {"ticker": "INKP.JK", "code": "INKP", "name": "Indah Kiat Pulp & Paper", "sector": "SINARMAS"},
    {"ticker": "TKIM.JK", "code": "TKIM", "name": "Pabrik Kertas Tjiwi Kimia", "sector": "SINARMAS"},
    {"ticker": "BSDE.JK", "code": "BSDE", "name": "Bumi Serpong Damai", "sector": "SINARMAS"},
    {"ticker": "DMAS.JK", "code": "DMAS", "name": "Puradelta Lestari", "sector": "SINARMAS"},
    # HAPPY HAPSORO (5)
    {"ticker": "RAJA.JK", "code": "RAJA", "name": "Rukun Raharja", "sector": "HAPSORO"},
    {"ticker": "RATU.JK", "code": "RATU", "name": "Raharja Energi Cepu", "sector": "HAPSORO"},
    {"ticker": "BUVA.JK", "code": "BUVA", "name": "Bukit Uluwatu Villa", "sector": "HAPSORO"},
    {"ticker": "MINA.JK", "code": "MINA", "name": "Sanurhasta Mitra", "sector": "HAPSORO"},
    {"ticker": "ARKO.JK", "code": "ARKO", "name": "Arkora Hydro", "sector": "HAPSORO"},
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
        tk_jk = yf.Ticker("^JKSE")
        df_jk_d = tk_jk.history(period="3mo", interval="1d").ffill()
        df_jk_i = tk_jk.history(period="5d", interval="15m").ffill()
        if len(df_jk_d) >= 20:
            ema20 = df_jk_d["Close"].ewm(span=20, adjust=False).mean().iloc[-1]
            prev_c = float(df_jk_d["Close"].iloc[-2]) if len(df_jk_d) >= 2 else float(df_jk_d["Close"].iloc[-1])
            last_c = float(df_jk_i["Close"].iloc[-1]) if len(df_jk_i) >= 1 else float(df_jk_d["Close"].iloc[-1])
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
        resp_fx = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10)
        if resp_fx.status_code == 200:
            idr_rate = resp_fx.json().get("rates", {}).get("IDR")
            if idr_rate:
                usdidr = {"price": round(float(idr_rate), 0), "chgPct": 0.0}
    except Exception:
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


def analyze_stock(meta, ihsg_score, fx_idr=16000.0):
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

        # VWAP (20-bar institutional anchor) & Chaikin Money Flow (CMF 20)
        tp_series = (df_h1["High"] + df_h1["Low"] + df_h1["Close"]) / 3.0
        vol_sum20 = df_h1["Volume"].rolling(20).sum().iloc[-1]
        vwap = float((tp_series * df_h1["Volume"]).rolling(20).sum().iloc[-1] / vol_sum20) if vol_sum20 and vol_sum20 > 0 else float(df_h1["Close"].iloc[-1])

        hl_span = (df_h1["High"] - df_h1["Low"]).replace(0, np.nan)
        mf_mult = ((df_h1["Close"] - df_h1["Low"]) - (df_h1["High"] - df_h1["Close"])) / hl_span
        mf_vol = mf_mult.fillna(0) * df_h1["Volume"]
        cmf = float(mf_vol.rolling(20).sum().iloc[-1] / vol_sum20) if vol_sum20 and vol_sum20 > 0 else 0.0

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

        # Dividend extraction from yfinance (Ex-Dividend Date, Nominal Rp/lbr, TTM & Yield %)
        div_date = "-"
        div_nominal = 0.0
        div_ttm = 0.0
        div_yield = 0.0
        try:
            divs = tk.dividends
            if divs is not None and len(divs) > 0:
                divs_clean = divs[divs > 0]
                if len(divs_clean) > 0:
                    last_dt = divs_clean.index[-1]
                    div_date = last_dt.strftime("%d %b %Y")
                    div_nominal = round(float(divs_clean.iloc[-1]), 2)
                    cutoff = pd.Timestamp.now(tz=last_dt.tz) - pd.Timedelta(days=365)
                    div_ttm = round(float(divs_clean[divs_clean.index >= cutoff].sum()), 2)
                    curr_p = float(last["Close"])
                    if curr_p > 0 and div_ttm > 0:
                        div_yield = round((div_ttm / curr_p) * 100, 2)
        except Exception:
            pass

        # Fundamental Ratios from yfinance (PER, PBV, ROE %)
        per_val = None
        pbv_val = None
        roe_val = None
        try:
            info = tk.info or {}
            curr_p = float(last["Close"])
            fin_curr = str(info.get("financialCurrency") or "IDR").upper()
            tr_curr = str(info.get("currency") or "IDR").upper()
            is_usd_report = (fin_curr == "USD" and tr_curr == "IDR" and fx_idr > 1000)

            pe = info.get("trailingPE") or info.get("forwardPE")
            if not pe and info.get("trailingEps") and float(info["trailingEps"]) != 0:
                eps_val = float(info["trailingEps"]) * (fx_idr if is_usd_report else 1.0)
                pe = curr_p / eps_val
            elif pe and is_usd_report and float(pe) > 1000:
                pe = float(pe) / fx_idr

            pb = info.get("priceToBook")
            if not pb and info.get("bookValue") and float(info["bookValue"]) > 0:
                bv_val = float(info["bookValue"]) * (fx_idr if is_usd_report else 1.0)
                pb = curr_p / bv_val
            elif pb and is_usd_report and float(pb) > 100:
                pb = float(pb) / fx_idr

            roe = info.get("returnOnEquity")
            if isinstance(pe, (int, float)) and not np.isnan(pe):
                per_val = round(float(pe), 2)
            if isinstance(pb, (int, float)) and not np.isnan(pb):
                pbv_val = round(float(pb), 2)
            if isinstance(roe, (int, float)) and not np.isnan(roe):
                roe_val = round(float(roe) * 100, 2)
        except Exception:
            pass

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
            "VWAP": round(vwap, 0),
            "CMF": round(cmf, 2),
            "MTF": f"{d1_trend} | {h4_trend} | {h1_trend}",
            "TECH_SCORE": int(tech_score),
            "IHSG_BIAS": ihsg_score,
            "SWING_HIGH": round(swing_high, 0),
            "SWING_LOW": round(swing_low, 0),
            "DIV_DATE": div_date,
            "DIV_NOMINAL": div_nominal,
            "DIV_TTM": div_ttm,
            "DIV_YIELD": div_yield,
            "PER": per_val,
            "PBV": pbv_val,
            "ROE": roe_val,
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


import math


def sanitize_json(obj):
    if isinstance(obj, dict):
        return {k: sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_json(v) for v in obj]
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    return obj


def main():
    ihsg, usdidr = fetch_macro_benchmarks()
    stocks_summary = []
    candles_map = {}

    for meta in ROSTER:
        item = analyze_stock(meta, ihsg["score"], usdidr.get("price") or 16000.0)
        if item:
            c_data = item.pop("candles", None)
            if c_data:
                candles_map[item["CODE"]] = c_data
            stocks_summary.append(item)

    now_wib = datetime.now(pytz.timezone("Asia/Jakarta"))
    payload = sanitize_json({
        "updatedAt": int(now_wib.timestamp() * 1000),
        "updatedWib": now_wib.strftime("%d %b %Y • %H:%M:%S WIB"),
        "dataFeedSource": "YFINANCE IDX REAL",
        "ihsg": ihsg,
        "usdidr": usdidr,
        "biRate": 6.00,
        "stocks": stocks_summary,
    })
    if not stocks_summary:
        raise RuntimeError("No stocks fetched from yfinance; aborting Firebase overwrite.")
    resp = requests.put(FIREBASE_URL, json=payload, timeout=25)
    print(f"Firebase IDX summary sync: {resp.status_code} | stocks: {len(stocks_summary)} | IHSG: {ihsg['price']}")
    resp.raise_for_status()

    candles_url = "https://portal-rt-05-default-rtdb.asia-southeast1.firebasedatabase.app/jidx_v1/candles.json"
    c_resp = requests.put(candles_url, json=sanitize_json(candles_map), timeout=30)
    print(f"Firebase IDX candles sync: {c_resp.status_code} | count: {len(candles_map)}")
    c_resp.raise_for_status()


if __name__ == "__main__":
    main()
