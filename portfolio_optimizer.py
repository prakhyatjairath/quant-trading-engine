import sqlite3
import pandas as pd
import numpy as np

def optimize_stock(table_name, conn):
    # Extract ticker name from table name (e.g., "RELIANCE.NS_daily" -> "RELIANCE.NS")
    ticker = table_name.replace('_daily', '')
    
    # Load data for this specific stock
    df = pd.read_sql(f"SELECT Date, Close FROM [{table_name}] ORDER BY Date", conn)
    
    if len(df) < 100: # Safety check for insufficient data
        return None
        
    df['Daily_Return'] = df['Close'].pct_change()
    buy_and_hold = (df['Daily_Return'] + 1).prod() - 1
    
    best_return = -float('inf')
    best_fast = 0
    best_slow = 0
    
    # Run the parameter sweep
    for fast in range(2, 21, 2):
        for slow in range(30, 101, 5):
            ma_fast = df['Close'].rolling(window=fast).mean()
            ma_slow = df['Close'].rolling(window=slow).mean()
            
            signal = np.where(ma_fast > ma_slow, 1, 0)
            strategy_return = np.roll(signal, 1) * df['Daily_Return']
            total_return = np.nanprod(strategy_return + 1) - 1
            
            if total_return > best_return:
                best_return = total_return
                best_fast = fast
                best_slow = slow
                
    return {
        'Ticker': ticker,
        'Buy_Hold_Return': buy_and_hold * 100,
        'Algo_Return': best_return * 100,
        'Best_Fast': best_fast,
        'Best_Slow': best_slow,
        'Alpha': (best_return - buy_and_hold) * 100
    }

# --- MAIN EXECUTION PIPELINE ---
conn = sqlite3.connect('market_data.db')

print("[1/3] Querying database schema for active tables...")
# This master query asks SQLite for the names of all tables ending in '_daily'
query = "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%_daily'"
tables = [row[0] for row in conn.execute(query).fetchall()]

print(f"Found {len(tables)} asset tables: {tables}\n")
print("[2/3] Executing parallel parameter sweeps...")

portfolio_results = []
for table in tables:
    result = optimize_stock(table, conn)
    if result:
        portfolio_results.append(result)

conn.close()

# --- 3. AGGREGATION & REPORTING ---
print("[3/3] Compiling portfolio performance report...\n")
summary_df = pd.DataFrame(portfolio_results)

# Format the dataframe for a clean terminal output
print("============================ SYSTEM PERFORMANCE MATRIX ============================")
print(summary_df.to_string(index=False, formatters={
    'Buy_Hold_Return': '{:.2f}%'.format,
    'Algo_Return': '{:.2f}%'.format,
    'Alpha': '{:+.2f}%'.format
}))
print("===================================================================================")

# --- 4. THE OUTPUT LAYER (EXPORT TO FILE) ---
print("\n[4/4] Exporting system results to CSV...")

# Save the dataframe to a CSV file in the current directory
export_filename = "optimization_results.csv"
summary_df.to_csv(export_filename, index=False)

print(f"Success! Report saved locally as '{export_filename}'.")
print("=== SYSTEM SHUTDOWN ===")