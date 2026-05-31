"""
Stock Market Analysis Dashboard
Interactive Streamlit app for visualizing stock data and analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# Page configuration
st.set_page_config(
    page_title="Stock Market Analysis Dashboard",
    page_icon="📈",
    layout="wide"
)

# Custom CSS for professional look
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">📈 Stock Market Analysis Dashboard</h1>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for filters
st.sidebar.header("🔍 Filters")

# Get available stock data files
data_dir = "data"
available_stocks = [f.replace('.csv', '') for f in os.listdir(data_dir) if f.endswith('.csv') and not f.startswith('.')]

# Stock selector
selected_stock = st.sidebar.selectbox(
    "Select Stock Symbol",
    available_stocks,
    index=0
)

# Date range selector
st.sidebar.subheader("Date Range")
min_date = pd.to_datetime('2019-01-01')
max_date = pd.to_datetime('2024-01-01')
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Moving average options
st.sidebar.subheader("Moving Averages")
show_ma50 = st.sidebar.checkbox("Show MA50", value=True)
show_ma200 = st.sidebar.checkbox("Show MA200", value=True)

# Load data
@st.cache_data
def load_stock_data(ticker):
    """Load stock data from CSV file"""
    file_path = os.path.join(data_dir, f"{ticker}.csv")
    if os.path.exists(file_path):
        df = pd.read_csv(file_path, index_col=0, parse_dates=True)
        return df
    return None

@st.cache_data
def load_summary_stats():
    """Load summary statistics"""
    file_path = "reports/summary_stats.csv"
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        return df
    return None

# Load selected stock data
df = load_stock_data(selected_stock)

if df is not None:
    # Apply date filter
    if len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df.index >= pd.to_datetime(start_date)) & (df.index <= pd.to_datetime(end_date))]
    
    # Calculate metrics
    df['Returns'] = df['Close'].pct_change()
    df['MA50'] = df['Close'].rolling(window=50).mean()
    df['MA200'] = df['Close'].rolling(window=200).mean()
    df['Volatility'] = df['Returns'].rolling(window=30).std()
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Current Price",
            value=f"${df['Close'].iloc[-1]:.2f}",
            delta=f"{((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100:.2f}%"
        )
    
    with col2:
        total_return = ((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100
        st.metric(
            label="Total Return",
            value=f"{total_return:.2f}%"
        )
    
    with col3:
        avg_volatility = df['Volatility'].mean() * 100
        st.metric(
            label="Avg Volatility (30d)",
            value=f"{avg_volatility:.2f}%"
        )
    
    with col4:
        max_drawdown = ((df['Close'] / df['Close'].cummax()) - 1).min() * 100
        st.metric(
            label="Max Drawdown",
            value=f"{max_drawdown:.2f}%"
        )
    
    st.markdown("---")
    
    # Price chart with moving averages
    st.subheader(f"📊 {selected_stock} Price Chart")
    
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.03, row_heights=[0.7, 0.3])
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Price',
            increasing_line_color='#26a69a',
            decreasing_line_color='#ef5350'
        ),
        row=1, col=1
    )
    
    # Moving averages
    if show_ma50:
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['MA50'],
                name='MA50',
                line=dict(color='#ff9800', width=1.5, dash='dash')
            ),
            row=1, col=1
        )
    
    if show_ma200:
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['MA200'],
                name='MA200',
                line=dict(color='#4caf50', width=1.5, dash='dash')
            ),
            row=1, col=1
        )
    
    # Volume chart
    colors = ['#26a69a' if row['Close'] >= row['Open'] else '#ef5350' for _, row in df.iterrows()]
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.7
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        title=f'{selected_stock} Price & Volume',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        height=800,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Returns and volatility chart
    st.subheader("📈 Returns & Volatility")
    
    fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True,
                         vertical_spacing=0.03)
    
    # Cumulative returns
    cumulative_returns = (1 + df['Returns']).cumprod() - 1
    fig2.add_trace(
        go.Scatter(
            x=df.index,
            y=cumulative_returns * 100,
            name='Cumulative Returns',
            line=dict(color='#2196f3', width=2)
        ),
        row=1, col=1
    )
    
    # Volatility
    fig2.add_trace(
        go.Scatter(
            x=df.index,
            y=df['Volatility'] * 100,
            name='30-Day Volatility',
            line=dict(color='#ff9800', width=1.5),
            fill='tozeroy'
        ),
        row=2, col=1
    )
    
    fig2.update_layout(
        title='Returns & Volatility Analysis',
        xaxis_title='Date',
        template='plotly_dark',
        height=600,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    fig2.update_yaxes(title_text="Cumulative Return (%)", row=1, col=1)
    fig2.update_yaxes(title_text="Volatility (%)", row=2, col=1)
    
    st.plotly_chart(fig2, use_container_width=True)
    
    # Display data table
    st.subheader("📋 Recent Data")
    st.dataframe(
        df.tail(10).style.format({
            'Open': '${:.2f}',
            'High': '${:.2f}',
            'Low': '${:.2f}',
            'Close': '${:.2f}',
            'Volume': '{:,.0f}',
            'Returns': '{:.2%}',
            'MA50': '${:.2f}',
            'MA200': '${:.2f}',
            'Volatility': '{:.2%}'
        }),
        use_container_width=True
    )
    
else:
    st.error(f"Could not load data for {selected_stock}. Please check the data files.")

# Summary statistics section
st.markdown("---")
st.subheader("📊 All Stocks Summary")

summary_stats = load_summary_stats()
if summary_stats is not None:
    st.dataframe(
        summary_stats.style.format({
            'Start Price': '${:.2f}',
            'End Price': '${:.2f}',
            'Total Return (%)': '{:.2f}',
            'Avg Daily Ret (%)': '{:.4f}',
            'Avg Volatility': '{:.4f}',
            'Max Drawdown (%)': '{:.2f}'
        }),
        use_container_width=True
    )
    
    # Create comparison chart
    st.subheader("📈 Total Return Comparison")
    
    fig3 = go.Figure()
    
    colors = ['#2196f3', '#4caf50', '#ff9800', '#e91e63', '#9c27b0']
    for idx, row in summary_stats.iterrows():
        fig3.add_trace(
            go.Bar(
                x=[row['Ticker']],
                y=[row['Total Return (%)']],
                name=row['Ticker'],
                marker_color=colors[idx % len(colors)]
            )
        )
    
    fig3.update_layout(
        title='Total Return Comparison by Stock',
        xaxis_title='Ticker',
        yaxis_title='Total Return (%)',
        template='plotly_dark',
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig3, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Built with ❤️ using Streamlit | Stock Market Analysis Dashboard</p>
    <p>Data covers period: 2019-01-01 to 2024-01-01</p>
</div>
""", unsafe_allow_html=True)
