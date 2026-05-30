import yfinance as yf
import sqlite3
import pandas as pd

def build_market_database(ticker_symbol):
    conn = sqlite3.connect('market_data.db')
    
    print(f"Fetching data for {ticker_symbol}...")
    ticker = yf.Ticker(ticker_symbol)
    df = ticker.history(period="5y") 
    
    # --- THE SAFETY NET ---
    # Check if the API actually gave us data before trying to clean it
    if df.empty:
        print(f"[-] ERROR: No data found for {ticker_symbol}. Skipping.\n")
        conn.close()
        return # This stops the function here and prevents the crash
    
    # If the data is good, proceed with cleaning
    df.reset_index(inplace=True) 
    df['Date'] = df['Date'].dt.tz_localize(None) 
    
    print(f"[+] Loading {ticker_symbol} into database...")
    df.to_sql(f'{ticker_symbol}_daily', conn, if_exists='replace', index=False)
    
    print(f"Success! {ticker_symbol} saved.\n")
    conn.close()

# Create a list of companies you want to track
my_portfolio = [
    "RELIANCE.NS", 
    "TCS.NS", 
    "HDFCBANK.NS",  # Added HDFC Bank
    "INFY.NS",      # Added Infosys
    "ITC.NS"        # Added ITC
]

print("=== STARTING DATA PIPELINE ===")
for ticker in my_portfolio:
    build_market_database(ticker)
print("=== PIPELINE COMPLETE ===")