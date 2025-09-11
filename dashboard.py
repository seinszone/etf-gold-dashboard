import streamlit as st
import yfinance as yf
import pandas as pd
import time

# --- Einstellungen ---
TICKERS = {
    "Blockchain ETFs": ["BLOK", "LEGR", "KOIN"],  # Beispiele
    "Gold": ["GLD", "IAU"]
}

st.set_page_config(page_title="ETF & Gold Live Dashboard", layout="wide")
st.title("📊 ETF & Gold Live-Tracking mit Pivot-Levels")

# --- Refresh-Rate ---
refresh_rate = st.sidebar.slider("🔄 Refresh-Rate (Sekunden)", 30, 300, 60, step=30)

@st.cache_data(ttl=300)
def load_data(tickers):
    data = {}
    for t in tickers:
        try:
            df = yf.download(t, period="5d", interval="15m", progress=False)
            if not df.empty:
                data[t] = df
        except Exception:
            pass
    return data

def calculate_pivots(df):
    """ Berechnet Pivot-Levels aus letzter Candle """
    if df.empty:
        return None
    last = df.iloc[-1]
    high, low, close = last["High"], last["Low"], last["Close"]
    pivot = (high + low + close) / 3
    r1 = 2 * pivot - low
    s1 = 2 * pivot - high
    return {"Pivot": round(pivot, 2), "R1": round(r1, 2), "S1": round(s1, 2)}

# --- Daten laden ---
all_data = load_data([t for group in TICKERS.values() for t in group])

# --- Anzeige ---
for group, tickers in TICKERS.items():
    st.subheader(group)
    for t in tickers:
        if t in all_data:
            pivots = calculate_pivots(all_data[t])
            if pivots:
                last_price = all_data[t].iloc[-1]["Close"]
                col1, col2 = st.columns(2)
                col1.metric(t, f"{last_price:.2f} USD")
                col2.json(pivots)
        else:
            st.error(f"⚠️ Keine Daten für {t}")

# --- Refresh Feedback ---
st.success(f"✅ Letztes Update: {time.strftime('%H:%M:%S')}")
time.sleep(refresh_rate)
st.experimental_rerun()