import os
from dotenv import load_dotenv
import pandas as pd
import time
import requests

# Config Alpha Vantage key and tickers
API_KEY = os.getenv('ALPHA_VANTAGE_KEY')
tickers = ['SPY', 'BTC', 'GLD', 'TLT']
all_data = []

def fetch_data(ticker):
    print(f"Requesting {ticker}...")
    if ticker == 'BTC':
        url = f'https://www.alphavantage.co/query?function=DIGITAL_CURRENCY_DAILY&symbol=BTC&market=USD&apikey={API_KEY}'
    else:
        url = f'https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={ticker}&outputsize=full&apikey={API_KEY}'
    
    response = requests.get(url)
    data = response.json()
    

    if "Error Message" in data or "Note" in data:
        print(f"API Alert for {ticker}: {data.get('Note', data.get('Error Message'))}")
        return None

    # Handle finding the right data key
    key = next((k for k in data.keys() if "Time Series" in k), None)
    
    if key:
        df = pd.DataFrame.from_dict(data[key], orient='index')
        
        # Consider close price only
        close_col = [c for c in df.columns if 'close' in c.lower()]
        
        if close_col:
            # Take the first close price
            df = df[[close_col[0]]].reset_index()
            df.columns = ['Date', 'ClosePrice']
            df['Ticker'] = ticker
            return df
    return None

# Execute
for t in tickers:
    df = fetch_data(t)
    if df is not None:
        all_data.append(df)
        print(f"✅ Success: {len(df)} rows for {t}")
    else:
        print(f"❌ Failed: No data for {t}")
    
    # 20s delay to avoid to rate-limits
    print("Waiting 20s for API limit...")
    time.sleep(20) 

# Save to file
if all_data:
    final_df = pd.concat(all_data)
    final_df['Date'] = pd.to_datetime(final_df['Date'])
    
    # Filter for last 10 years
    ten_years_ago = pd.Timestamp.now() - pd.DateOffset(years=10)
    final_df = final_df[final_df['Date'] >= ten_years_ago]
    
    final_df.to_csv('stg_asset_prices.csv', index=False)
    print(f"'stg_asset_prices.csv' created with {len(final_df)} rows.")
else:
    print("\nNo data collected. Double check your API Key at alphavantage.co")

# BTC ONLY SUCCESS