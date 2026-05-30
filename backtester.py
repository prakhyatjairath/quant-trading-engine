import sqlite3
import pandas as pd

# --- PHASE 1: LOAD THE DATA ---
print("[1/3] Loading Reliance data from local database...")
conn = sqlite3.connect('market_data.db')
# We only need the Date and the Closing price for this logic
df = pd.read_sql("SELECT Date, Close FROM [RELIANCE.NS_daily] ORDER BY Date", conn)
conn.close()

# --- PHASE 2: THE LOGIC ENGINE ---
print("[2/3] Crunching the trading logic...")
# Pandas calculates the rolling averages instantly
df['MA10'] = df['Close'].rolling(window=10).mean()
df['MA50'] = df['Close'].rolling(window=50).mean()

# Set default signal to 0 (Do not own the stock)
df['Signal'] = 0 
# Apply the rule: If MA10 > MA50, change signal to 1 (Own the stock)
df.loc[df['MA10'] > df['MA50'], 'Signal'] = 1

# --- PHASE 3: THE SCOREBOARD (PnL) ---
print("[3/3] Calculating Profit and Loss (PnL)...\n")
# Calculate how much the stock itself moved each day
df['Daily_Return'] = df['Close'].pct_change()

# Calculate our Algorithm's return
# We use .shift(1) because if our signal triggers today, we buy tomorrow.
# You cannot trade on today's closing price because the market is already closed.
df['Strategy_Return'] = df['Signal'].shift(1) * df['Daily_Return']

# Calculate total compounded returns over the 5 years
buy_and_hold_return = (df['Daily_Return'] + 1).prod() - 1
algo_return = (df['Strategy_Return'] + 1).prod() - 1

# --- OUTPUT THE RESULTS ---
print("=== FINAL SCOREBOARD (5 Years) ===")
print(f"Buy & Hold Return: {buy_and_hold_return * 100:.2f}%")
print(f"Algorithm Return:  {algo_return * 100:.2f}%")