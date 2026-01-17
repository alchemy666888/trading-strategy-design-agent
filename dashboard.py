"""Streamlit dashboard for the Trading Strategy Designer."""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time

from config import DEFAULT_SYMBOL, DEFAULT_INTERVAL
from data_fetcher import BinanceDataFetcher
from chart_reader import ChartReader


# Page configuration
st.set_page_config(
    page_title="AI Trading Strategy Designer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "data_fetcher" not in st.session_state:
    st.session_state.data_fetcher = BinanceDataFetcher()
if "chart_reader" not in st.session_state:
    st.session_state.chart_reader = ChartReader()
if "last_update" not in st.session_state:
    st.session_state.last_update = None


def create_candlestick_chart(df: pd.DataFrame, patterns: dict = None) -> go.Figure:
    """Create an interactive candlestick chart with patterns."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=("Price Action", "Volume")
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="Price"
        ),
        row=1, col=1
    )
    
    # Add EMA
    reader = ChartReader()
    ema20 = reader.calculate_ema(df, 20)
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=ema20,
            name="EMA 20",
            line=dict(color="orange", width=1)
        ),
        row=1, col=1
    )
    
    # Add pattern markers
    if patterns:
        colors = {
            "hesitation": "yellow",
            "rejection_upper": "red",
            "rejection_lower": "green",
            "momentum_wave_bullish": "blue",
            "momentum_wave_bearish": "purple"
        }
        
        for pattern_type, instances in patterns.items():
            if pattern_type == "rejection":
                for instance in instances:
                    color = colors.get(instance.get("pattern", "rejection_upper"), "gray")
                    fig.add_trace(
                        go.Scatter(
                            x=[instance["timestamp"]],
                            y=[instance["price"]],
                            mode="markers",
                            marker=dict(size=15, color=color, symbol="diamond"),
                            name=instance.get("pattern", "rejection"),
                            text=instance["description"],
                            hovertemplate="%{text}<extra></extra>"
                        ),
                        row=1, col=1
                    )
            elif pattern_type == "momentum_wave":
                for instance in instances:
                    color = colors.get(instance.get("pattern", "momentum_wave_bullish"), "gray")
                    fig.add_trace(
                        go.Scatter(
                            x=[instance["timestamp"]],
                            y=[instance["price"]],
                            mode="markers",
                            marker=dict(size=12, color=color, symbol="star"),
                            name=instance.get("pattern", "momentum_wave"),
                            text=instance["description"],
                            hovertemplate="%{text}<extra></extra>"
                        ),
                        row=1, col=1
                    )
            else:
                for instance in instances:
                    color = colors.get(pattern_type, "gray")
                    fig.add_trace(
                        go.Scatter(
                            x=[instance["timestamp"]],
                            y=[instance["price"]],
                            mode="markers",
                            marker=dict(size=10, color=color, symbol="circle"),
                            name=pattern_type,
                            text=instance["description"],
                            hovertemplate="%{text}<extra></extra>"
                        ),
                        row=1, col=1
                    )
    
    # Volume chart
    colors_volume = ["green" if df["close"].iloc[i] >= df["open"].iloc[i] else "red" 
                     for i in range(len(df))]
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["volume"],
            name="Volume",
            marker_color=colors_volume
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        height=800,
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        template="plotly_dark"
    )
    
    fig.update_xaxes(title_text="Time", row=2, col=1)
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig


def main():
    """Main dashboard function."""
    st.title("📈 AI Trading Strategy Designer")
    st.markdown("*An AI co-pilot that dreams up trading strategies*")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        symbol = st.text_input("Symbol", value=DEFAULT_SYMBOL)
        interval = st.selectbox(
            "Interval",
            ["1m", "5m", "15m", "30m", "1h", "4h", "1d"],
            index=4 if DEFAULT_INTERVAL == "1h" else 0
        )
        
        days = st.slider("Days of History", 1, 30, 7)
        
        auto_refresh = st.checkbox("Auto Refresh", value=False)
        refresh_interval = st.slider("Refresh Interval (seconds)", 10, 300, 60)
        
        if st.button("🔄 Refresh Data"):
            st.session_state.last_update = None
    
    # Main content
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.header("📊 Market Vibe")
        
    # Fetch data
    try:
        with st.spinner("Fetching market data..."):
            fetcher = BinanceDataFetcher(symbol=symbol, interval=interval)
            df = fetcher.fetch_historical_data(days=days)
            
            if df.empty:
                st.error("No data available. Please check your connection and symbol.")
                return
                
            st.session_state.last_update = datetime.now()
            
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        st.info("Using sample data for demonstration...")
        # Generate sample data
        dates = pd.date_range(end=datetime.now(), periods=100, freq="1H")
        import numpy as np
        np.random.seed(42)
        prices = 50000 + np.cumsum(np.random.randn(100) * 100)
        df = pd.DataFrame({
            "open": prices + np.random.randn(100) * 50,
            "high": prices + abs(np.random.randn(100) * 100),
            "low": prices - abs(np.random.randn(100) * 100),
            "close": prices,
            "volume": np.random.rand(100) * 1000
        }, index=dates)
        df["open"] = df["close"] + np.random.randn(100) * 20
        df["high"] = df[["open", "close"]].max(axis=1) + abs(np.random.randn(100) * 50)
        df["low"] = df[["open", "close"]].min(axis=1) - abs(np.random.randn(100) * 50)
    
    # Analyze patterns
    with st.spinner("Analyzing patterns..."):
        reader = ChartReader()
        patterns = reader.detect_all_patterns(df)
        description = reader.describe_price_action(df)
    
    # Display price action description
    with col2:
        st.markdown("### Current Vibe")
        st.info(description)
        
        st.markdown("### Pattern Summary")
        for pattern_type, instances in patterns.items():
            if pattern_type == "rejection":
                count = len(instances)
            else:
                count = len(instances)
            if count > 0:
                st.metric(
                    pattern_type.replace("_", " ").title(),
                    count
                )
    
    # Chart
    st.header("📉 Price Chart with Pattern Detection")
    fig = create_candlestick_chart(df, patterns)
    st.plotly_chart(fig, use_container_width=True)
    
    # Pattern details
    with st.expander("🔍 Pattern Details"):
        for pattern_type, instances in patterns.items():
            if instances:
                st.subheader(pattern_type.replace("_", " ").title())
                pattern_df = pd.DataFrame(instances)
                if "timestamp" in pattern_df.columns:
                    pattern_df["timestamp"] = pd.to_datetime(pattern_df["timestamp"])
                st.dataframe(pattern_df, use_container_width=True)
    
    # Market stats
    col3, col4, col5, col6 = st.columns(4)
    with col3:
        st.metric("Current Price", f"${df['close'].iloc[-1]:,.2f}")
    with col4:
        price_change = (df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0] * 100
        st.metric("Period Change", f"{price_change:.2f}%")
    with col5:
        st.metric("Avg Volume", f"{df['volume'].mean():,.0f}")
    with col6:
        volatility = (df['high'].max() - df['low'].min()) / df['close'].mean() * 100
        st.metric("Volatility", f"{volatility:.2f}%")
    
    # Auto refresh
    if auto_refresh:
        time.sleep(refresh_interval)
        st.rerun()


if __name__ == "__main__":
    main()
