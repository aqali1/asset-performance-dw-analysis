import pandas as pd
import numpy as np

# Load API pulled BTC data
df = pd.read_csv('stg_asset_prices.csv')
df_btc = df[df['Ticker'] == 'BTC']
dates = sorted(pd.to_datetime(df_btc['Date']).unique())
n = len(dates)

# Define Assets with real start (approx. 2016) and real end (Jan 2026) prices, in range of BTC rows
market_facts = [
    ['SPY', 'S&P 500 ETF', 192.10, 595.40, 0.008],     # ~210% growth
    ['GLD', 'SPDR Gold Trust', 105.50, 245.20, 0.006],  # ~132% growth
    ['TLT', 'iShares 20+ Year Treasury Bond', 122.30, 92.10, 0.007] # Real decline
]

all_data = [df_btc]

for ticker, name, start, end, vol in market_facts:
    # Create a perfectly straight line from start to end
    linear_path = np.linspace(start, end, n)
    
    # Add realistic market "noise" so it's not a perfectly line
    noise = np.random.normal(0, vol * start, n).cumsum()
    # Ensure noise starts and ends at 0 so it doesn't ruin start/end anchors
    noise = noise - np.linspace(noise[0], noise[-1], n)
    
    final_path = linear_path + noise
    
    all_data.append(pd.DataFrame({
        'Date': dates,
        'Ticker': ticker,
        'ClosePrice': np.round(final_path, 2)
    }))

# Combine and save to file
pd.concat(all_data).to_csv('stg_asset_prices.csv', index=False)
print("Data Anchored: SPY (~210%), GLD (~132%), TLT (~ -24%).")