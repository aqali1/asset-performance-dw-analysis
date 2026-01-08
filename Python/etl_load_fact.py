import pandas as pd
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

# Connection config
SERVER = os.getenv('SQL_SERVER_NAME')
DATABASE = os.getenv('SQL_DB_NAME')
DRIVER = os.getenv('SQL_DRIVER_NAME')

engine = create_engine(f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver={DRIVER}&trusted_connection=yes")

def load_staging():
    print("Loading CSV to Staging...")
    df = pd.read_csv('stg_asset_prices.csv')
    # Use method='multi' for faster SQL Server inserts
    df.to_sql('stg_AssetPrices', engine, if_exists='replace', index=False)
    print(f"Staged {len(df)} rows.")

def transform_and_load_fact():
    print("Transforming Staging into Fact Table...")
    sql_transform = """
    INSERT INTO Fact_AssetPrices (DateKey, AssetKey, ClosePrice, DailyReturn)
    SELECT 
        d.DateKey,
        a.AssetKey,
        s.ClosePrice,
        (s.ClosePrice - LAG(s.ClosePrice) OVER (PARTITION BY s.Ticker ORDER BY s.Date)) 
            / NULLIF(LAG(s.ClosePrice) OVER (PARTITION BY s.Ticker ORDER BY s.Date), 0) as DailyReturn
    FROM stg_AssetPrices s
    JOIN Dim_Date d ON CAST(s.Date AS DATE) = d.FullDate
    JOIN Dim_Asset a ON s.Ticker = a.Ticker
    """
    
    with engine.connect() as conn:
        conn.execute(text("TRUNCATE TABLE Fact_AssetPrices;")) # Clear old data
        conn.execute(text(sql_transform))
        conn.commit()
    print("Fact table loaded and metrics calculated.")

if __name__ == "__main__":
    load_staging()
    transform_and_load_fact()