import os
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, text

load_dotenv()

# Connection config
SERVER = os.getenv('SQL_SERVER_NAME')
DATABASE = os.getenv('SQL_DB_NAME')
DRIVER = os.getenv('SQL_DRIVER_NAME')

# Create  SQLAlchemy engine
connection_string = f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver={DRIVER}&trusted_connection=yes"
engine = create_engine(connection_string)

def create_schema():
    with engine.connect() as conn:
        print("Creating tables...")
        
        # Create staging tables
        conn.execute(text("""
            IF OBJECT_ID('stg_AssetPrices', 'U') IS NOT NULL DROP TABLE stg_AssetPrices;
            CREATE TABLE stg_AssetPrices (
                Date DATETIME,
                Ticker NVARCHAR(10),
                ClosePrice FLOAT
            );
        """))

        # Create Dim_Asset
        conn.execute(text("""
            IF OBJECT_ID('Dim_Asset', 'U') IS NOT NULL DROP TABLE Dim_Asset;
            CREATE TABLE Dim_Asset (
                AssetKey INT IDENTITY(1,1) PRIMARY KEY,
                Ticker NVARCHAR(10) UNIQUE,
                AssetName NVARCHAR(100),
                AssetClass NVARCHAR(50)
            );
        """))

        # Create Dim_Date
        conn.execute(text("""
            IF OBJECT_ID('Dim_Date', 'U') IS NOT NULL DROP TABLE Dim_Date;
            CREATE TABLE Dim_Date (
                DateKey INT PRIMARY KEY,
                FullDate DATE,
                Year INT,
                Quarter INT,
                Month INT,
                MonthName NVARCHAR(15),
                DayOfWeek NVARCHAR(15),
                IsWeekend BIT
            );
        """))
        
        conn.commit()
    print("Schema created Successfully.")

def populate_static_dimensions():
    assets = pd.DataFrame([
        {'Ticker': 'SPY', 'AssetName': 'S&P 500 ETF', 'AssetClass': 'Equity'},
        {'Ticker': 'BTC', 'AssetName': 'Bitcoin', 'AssetClass': 'Crypto'},
        {'Ticker': 'GLD', 'AssetName': 'SPDR Gold Trust', 'AssetClass': 'Commodity'},
        {'Ticker': 'TLT', 'AssetName': 'iShares 20+ Year Treasury Bond', 'AssetClass': 'Fixed Income'}
    ])
    assets.to_sql('Dim_Asset', engine, if_exists='append', index=False)
    
    # Generate and Populate Dim_Date (10 year span)
    start_date = '2015-01-01'
    end_date = '2026-12-31'
    dates = pd.date_range(start_date, end_date)
    
    dim_date = pd.DataFrame({
        'DateKey': dates.strftime('%Y%m%d').astype(int),
        'FullDate': dates,
        'Year': dates.year,
        'Quarter': dates.quarter,
        'Month': dates.month,
        'MonthName': dates.month_name(),
        'DayOfWeek': dates.day_name(),
        'IsWeekend': dates.dayofweek.isin([5, 6]).astype(int)
    })
    dim_date.to_sql('Dim_Date', engine, if_exists='append', index=False)
    print("Dimensions populated.")

def create_fact_table():
    with engine.connect() as conn:
        print("Creating Fact Table...")
        conn.execute(text("""
            IF OBJECT_ID('Fact_AssetPrices', 'U') IS NOT NULL DROP TABLE Fact_AssetPrices;
            CREATE TABLE Fact_AssetPrices (
                FactKey INT IDENTITY(1,1) PRIMARY KEY,
                DateKey INT NOT NULL,     -- Links to Dim_Date
                AssetKey INT NOT NULL,    -- Links to Dim_Asset
                ClosePrice FLOAT,         -- The Metric
                DailyReturn FLOAT         -- We will calculate this during ETL
            );
        """))
        conn.commit()
    print("Fact table created.")

def create_analytics_view():
    with engine.connect() as conn:
        print("Creating Analytics View...")
        conn.execute(text("""
            CREATE OR ALTER VIEW v_PortfolioPerformance AS
            SELECT 
                d.FullDate,
                d.Year,
                d.MonthName,
                d.Quarter,
                a.AssetName,
                a.AssetClass,
                f.ClosePrice,
                f.DailyReturn
            FROM Fact_AssetPrices f
            JOIN Dim_Date d ON f.DateKey = d.DateKey
            JOIN Dim_Asset a ON f.AssetKey = a.AssetKey
        """))
        conn.commit()
    print("SQL View 'v_PortfolioPerformance' is ready.")

if __name__ == "__main__":
    create_schema()
    populate_static_dimensions()
    create_fact_table()
    create_analytics_view()
