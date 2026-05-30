import sqlite3
import pandas as pd

# 1. Connect to the database
conn = sqlite3.connect('market_data.db')

print("--- SCANNING LOCAL DATABASE ---")

# 2. Ask SQLite for the names of all tables ending in '_daily'
query = "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%_daily'"
# This extracts the names into a clean Python list
tables = [row[0] for row in conn.execute(query).fetchall()]

if not tables:
    print("No tables found. Did you run pipeline.py?")
else:
    print(f"Found {len(tables)} tables: {tables}\n")

# 3. Loop through every table and print a 3-row preview
for table in tables:
    print(f"=== {table.upper()} (First 3 Rows) ===")
    
    # We use brackets [ ] around the table name because of the period in '.NS'
    preview_query = f"SELECT Date, Open, Close, Volume FROM [{table}] LIMIT 3"
    df_preview = pd.read_sql(preview_query, conn)
    
    print(df_preview)
    print("\n" + "-"*50 + "\n") # Prints a divider line

conn.close()
print("--- DATABASE CHECK COMPLETE ---")