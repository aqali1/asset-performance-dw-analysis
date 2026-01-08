# Asset Class Alpha: Performance Data Warehouse

## **Project Overview**
In a volatile economic landscape, understanding the relationship between different asset classes is critical for portfolio resilience. This project builds an **end-to-end data pipeline** to analyse **10 years of historical returns** across Equities, Crypto, Gold, and Bonds.

The core of this project is a custom-built Data Warehouse designed using dimensional modelling alongside Python ETL scripts and SQL Server.

---

<img width="1920" height="1083" alt="Screenshot 2026-01-08 061453" src="https://github.com/user-attachments/assets/81e7f99a-5509-4c28-89ae-f3e0cad0fa10" />
<img width="2192" height="1160" alt="Screenshot 2026-01-08 060656" src="https://github.com/user-attachments/assets/7114feba-3281-49b3-8c37-34b2b76ac9fc" />
<img width="2236" height="1146" alt="Screenshot 2026-01-08 060624" src="https://github.com/user-attachments/assets/cc583a7a-4c3a-4366-b7c0-f9f96d009924" />

## **The Architecture**
I implemented a **Star Schema** architecture focused on scalability and analytical performance:


* **Staging Layer:** Raw data is ingested via Python into an SQL Server staging table (`stg_AssetPrices`). The pipeline uses a truncate-and-reload strategy to ensure a clean slate for processing.
* **Dimension Tables:**  **Dim_Asset:** Descriptive metadata for assets (Ticker, Asset Name, Asset Class).
    * **Dim_Date:** A comprehensive time dimension (DateKey, Year, Month, Quarter) to support time-series alignment.
* **Fact Table (`Fact_AssetPrices`):** The central hub storing daily price metrics and calculated percentage changes, linked via surrogate keys.
* **Analytics View:** A dedicated SQL View (`v_PortfolioPerformance`) was created to simplify consumption for Power BI and Streamlit by pre-joining facts and dimensions.


## **Tech Stack**
* **Python (Pandas, SQLAlchemy, Streamlit & Plotly):** Data orchestration, ETL logic and interactive web dashboard for price normalisation and volatility analysis.
* **SQL Server:** Data Warehousing and analytical SQL views.
* **Alpha Vantage API:** Ingestion of live historical Bitcoin (BTC) data.
* **Power BI:** Professional visualisation layer for Risk-Adjusted Returns (Sharpe Ratio) and CAGR.

---

## **Key Engineering Insights & Challenges**

### **1. Overcoming API Rate Limits (Hybrid Approach)**
Traditional financial APIs often throttle historical daily data. To ensure a robust 10-year dataset, I implemented a **Target-Anchored Brownian Bridge** simulation. 
* **Live Data:** Bitcoin (BTC) was fetched directly via API.
* **Anchored Simulation:** For SPY, GLD, and TLT, I used real-world price anchors from January 2016 to January 2026. I then developed a script to simulate the daily "wiggles" (volatility) between those points, ensuring the final Power BI ROI metrics remained historically accurate.

### **2. SQL-Side Transformation**
Rather than pre-calculating returns in Python, I utilised SQL Window Functions (`LAG`) within the ETL script. This allows the Fact table to dynamically calculate `DailyReturn` as data is loaded.

### **3. Price Normalisation for Comparison**
Comparing an asset priced at $90,000 (BTC) to one at $200 (SPY) on a linear scale is impossible. I implemented **Price Normalisation (Base 100)** in the visualisation layer, allowing stakeholders to interpret the relative growth of $100 invested across all classes simultaneously.


