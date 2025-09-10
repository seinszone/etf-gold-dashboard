import streamlit as st
import yfinance as yf
import requests
import pandas as pd
import plotly.graph_objs as go

# -----------------------------------------
# SETTINGS
# -----------------------------------------
st.set_page_config(page_title="ETF & Gold Dashboard", layout="wide")
st.title("📊 ETF, Gold & AI16z Dashboard")

# ETF-Watchlists
blockchain_etfs = ["IBIT", "ARKB", "BTCE", "BLCN"]
gold_etfs = ["GLD", "IAU", "PAXG", "SGOL"]
crypto_coins = {"AI16z": "ai16z", "Bitcoin": "bitcoin", "Ethereum": "ethereum"}

# -----------------------------------------
# FETCH ETF DATA
# -----------------------------------------
def fetch_etf_data(tickers):
    data = yf.download(tickers, period="1mo", interval="1d")
    closes = data["Close"]
    return closes

st.subheader("📌 Blockchain ETFs")
blockchain_df = fetch_etf_data(blockchain_etfs)
st.line_chart(blockchain_df)

st.subheader("🥇 Gold ETFs")
gold_df = fetch_etf_data(gold_etfs)
st.line_chart(gold_df)

# -----------------------------------------
# FETCH CRYPTO DATA (CoinGecko)
# -----------------------------------------
def fetch_crypto_price(coin_id):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd"
    try:
        r = requests.get(url).json()
        return r[coin_id]["usd"]
    except:
        return None

st.subheader("🔹 Krypto-Livepreise")
crypto_prices = {}
for name, cid in crypto_coins.items():
    crypto_prices[name] = fetch_crypto_price(cid)

crypto_df = pd.DataFrame.from_dict(crypto_prices, orient="index", columns=["USD-Preis"])
st.table(crypto_df)

# -----------------------------------------
# PIVOT-LEVELS
# -----------------------------------------
def calculate_pivots(df):
    pivots = {}
    for ticker in df.columns:
        last_candle = df[ticker].dropna().iloc[-1]
        high = df[ticker].max()
        low = df[ticker].min()
        pivot = (high + low + last_candle) / 3
        pivots[ticker] = pivot
    return pd.DataFrame.from_dict(pivots, orient="index", columns=["Pivot-Level"])

st.subheader("🎯 Pivot-Levels (AI16z & ETFs)")
pivots_df = calculate_pivots(blockchain_df.join(gold_df, how="outer"))
st.table(pivots_df)

# -----------------------------------------
# HEATMAP
# -----------------------------------------
st.subheader("🔥 Kapitalfluss-Heatmap")
returns = (blockchain_df.pct_change().mean() * 100).append(gold_df.pct_change().mean() * 100)
fig = go.Figure(data=go.Heatmap(
    z=[returns.values],
    x=returns.index,
    y=["Kapitalzufluss %"],
    colorscale="RdYlGn"
))
st.plotly_chart(fig, use_container_width=True)

st.success("✅ Dashboard fertig geladen! Einfach oben in Streamlit Cloud deployen.")
