import sqlite3
import pandas as pd
import numpy as np

# --- 1. DATA INGESTION ENGINE ---
conn = sqlite3.connect('market_data.db')
df = pd.read_sql("SELECT Date, Close FROM [RELIANCE.NS_daily] ORDER BY Date", conn)
conn.close()

# Pre-calculate baseline returns so we don't re-compute inside the loop
df['Daily_Return'] = df['Close'].pct_change()
buy_and_hold = (df['Daily_Return'] + 1).prod() - 1

print(f"Baseline Buy & Hold Return: {buy_and_hold * 100:.2f}%\n")
print("Launching Optimization Sweep across parameter grid...")

# Tracking variables for our top performer
best_return = -float('inf')
best_fast = 0
best_slow = 0

# --- 2. THE OPTIMIZATION SEARCH GRID ---
# We test Fast windows from 2 to 20 (step of 2)
# We test Slow windows from 30 to 100 (step of 5)
results = []

for fast in range(2, 21, 2):
    for slow in range(30, 101, 5):
        
        # Calculate moving averages for this specific pair
        ma_fast = df['Close'].rolling(window=fast).mean()
        ma_slow = df['Close'].rolling(window=slow).mean()
        
        # Vectorized signal assignment (1 if fast > slow else 0)
        signal = np.where(ma_fast > ma_slow, 1, 0)
        
        # Calculate strategy return (Shifted by 1 day to avoid lookahead bias)
        strategy_return = np.roll(signal, 1) * df['Daily_Return']
        
        # Compounded total return (ignoring NaN values at the start)
        total_return = np.nanprod(strategy_return + 1) - 1
        
        results.append({'Fast': fast, 'Slow': slow, 'Return': total_return})
        
        # Track the absolute best system configuration
        if total_return > best_return:
            best_return = total_return
            best_fast = fast
            best_slow = slow

# --- 3. ANALYSIS COMPILER ---
results_df = pd.DataFrame(results)

print("\n=== OPTIMIZATION SEARCH COMPLETE ===")
print(f"Total Combinations Scanned: {len(results_df)}")
print(f"Best Configuration: MA({best_fast}) crossing MA({best_slow})")
print(f"Top Optimized Return: {best_return * 100:.2f}%")
print(f"Outperformance vs Buy & Hold: {(best_return - buy_and_hold) * 100:.2f}%")