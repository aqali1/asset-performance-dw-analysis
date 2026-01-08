import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
import plotly.express as px
from sqlalchemy import create_engine
import plotly.graph_objects as go

load_dotenv()

# Connection config
SERVER = os.getenv('SQL_SERVER_NAME')
DATABASE = os.getenv('SQL_DB_NAME')
DRIVER = os.getenv('SQL_DRIVER_NAME')

engine = create_engine(f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver={DRIVER}&trusted_connection=yes")

st.set_page_config(page_title="Asset Class Alpha", layout="wide")
st.title("📈 Asset Class Alpha: Performance Analytics")

# Load data from View
@st.cache_data
def get_data():
    query = "SELECT * FROM v_PortfolioPerformance"
    return pd.read_sql(query, engine)

df = get_data()

# Sidebar filters
assets = st.sidebar.multiselect("Select Assets", df['AssetName'].unique(), default=df['AssetName'].unique())
filtered_df = df[df['AssetName'].isin(assets)].sort_values(['AssetName', 'FullDate'])

# Calculate annual percentage change
# 252-day rolling window to represent one trading year
filtered_df['YoY_Change'] = filtered_df.groupby('AssetName')['ClosePrice'].pct_change(periods=252) * 100

st.subheader("Annual Percentage Change (%)")

fig_yoy = px.line(
    filtered_df.dropna(), 
    x='FullDate', 
    y='YoY_Change', 
    color='AssetName',
    labels={'YoY_Change': 'Year-over-Year Change (%)'},
    template="plotly_dark"
)

# Add a horizontal line at 0% for reference
fig_yoy.add_hline(y=0, line_dash="dash", line_color="white", opacity=0.5)

st.plotly_chart(fig_yoy, width='stretch')

# Correlation matrix
st.subheader("Asset Correlation Matrix")
matrix_df = df.pivot(index='FullDate', columns='AssetName', values='DailyReturn').corr()
fig_heatmap = px.imshow(
    matrix_df, 
    text_auto=".2f", 
    color_continuous_scale='RdBu_r', 
    aspect="auto",
    range_color=[-1, 1]
)
st.plotly_chart(fig_heatmap, width='stretch')