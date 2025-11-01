# app.py
# Streamlit simulation of an illiquid option market with a predatory algo (no chart version)

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Algo vs Human - Option Simulation", layout="wide")

st.title("💹 Illiquid Option Simulation: Algo vs Human")

st.markdown("""
This simple simulation demonstrates how an **algorithmic trader** behaves in an **illiquid option** market:
- The algo is both a buyer and a seller.
- The human tries to buy, and the algo manipulates around that activity.
- The algo buys (accumulates) until the fair price, then **dumps** inventory when the human overpays,
  and finally resets quotes back to the original wide spread.
""")

# --- Sidebar parameters ---
st.sidebar.header("Simulation Settings")

fair_price = st.sidebar.slider("Fair Price of Option", 20, 100, 40, 1)
initial_bid = st.sidebar.slider("Initial Bid", 10, fair_price, 20, 1)
initial_ask = st.sidebar.slider("Initial Ask", fair_price, 150, 80, 1)
reset_ask = st.sidebar.slider("Reset Ask After Dump", fair_price, 200, 100, 1)
human_initial_order = st.sidebar.slider("Human Initial Buy Order", 10, fair_price, 21, 1)
tick = st.sidebar.slider("Price Step (tick size)", 1, 5, 1, 1)
human_chase_percent = st.sidebar.slider("Human Chase Limit (% above fair)", 5, 50, 20, 5)

human_max_price = fair_price * (1 + human_chase_percent / 100)

# --- Simulation logic ---
events = []
time = 0
algo_inventory = 0

# Initial quotes
events.append({
    "time": time, "actor": "book", "action": "initial_quotes",
    "price": None, "bid": initial_bid, "ask": initial_ask, "algo_inventory": algo_inventory
})

# Human posts buy order
time += 1
events.append({
    "time": time, "actor": "human", "action": "post_limit_buy",
    "price": human_initial_order, "bid": initial_bid, "ask": initial_ask, "algo_inventory": algo_inventory
})

# Algo accumulates up to fair price
for p in range(int(human_initial_order + tick), int(fair_price) + 1, int(tick)):
    time += 1
    algo_inventory += 1
    events.append({
        "time": time, "actor": "algo", "action": "buy_accumulate",
        "price": float(p), "bid": None, "ask": None, "algo_inventory": algo_inventory
    })

# Human chases up to 20% above fair
for p in range(int(fair_price + tick), int(human_max_price) + 1, int(tick)):
    time += 1
    events.append({
        "time": time, "actor": "human", "action": "market_buy",
        "price": float(p), "bid": None, "ask": None, "algo_inventory": algo_inventory
    })

# Algo dumps inventory when human reaches max price
time += 1
dump_volume = algo_inventory
for i in range(dump_volume):
    events.append({
        "time": time, "actor": "algo", "action": "sell_dump_to_human",
        "price": human_max_price, "bid": None, "ask": human_max_price,
        "algo_inventory": algo_inventory - (i + 1)
    })
    time += 0.1

algo_inventory = 0

# Reset quotes
time += 1
events.append({
    "time": time, "actor": "algo", "action": "reset_quotes",
    "price": None, "bid": initial_bid, "ask": reset_ask, "algo_inventory": algo_inventory
})

# --- Convert to DataFrame ---
df = pd.DataFrame(events)
trade_df = df[df["price"].notnull()].copy()

# --- Human P&L Summary ---
human_trades = trade_df[trade_df["actor"] == "human"]
if not human_trades.empty:
    human_avg = human_trades["price"].mean()
    human_qty = len(human_trades)
    pnl_per = fair_price - human_avg
    total_pnl = pnl_per * human_qty

    st.subheader("📊 Human P&L Summary")
    st.write(f"**Average Fill Price:** {human_avg:.2f}")
    st.write(f"**Fair Value:** {fair_price:.2f}")
    st.write(f"**PnL per Contract:** {pnl_per:.2f}")
    st.write(f"**Total PnL:** {total_pnl:.2f}")
else:
    st.warning("No human trades occurred in this simulation.")

# --- Event log ---
st.subheader("🧾 Event Log (last 30 events)")
st.dataframe(df.tail(30))
