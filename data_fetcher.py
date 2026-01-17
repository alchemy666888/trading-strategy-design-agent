"""Data fetching module for Binance market data."""
import pandas as pd
import requests
from datetime import datetime, timedelta
from typing import Optional, List
from pathlib import Path
import json

from config import RAW_DATA_DIR, DEFAULT_SYMBOL, DEFAULT_INTERVAL


class BinanceDataFetcher:
    """Fetches market data from Binance API."""
    
    BASE_URL = "https://api.binance.com/api/v3"
    
    def __init__(self, symbol: str = DEFAULT_SYMBOL, interval: str = DEFAULT_INTERVAL):
        self.symbol = symbol
        self.interval = interval
        
    def fetch_klines(
        self,
        symbol: Optional[str] = None,
        interval: Optional[str] = None,
        limit: int = 500,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Fetch candlestick data from Binance.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            interval: Kline interval (1m, 5m, 15m, 30m, 1h, 4h, 1d, etc.)
            limit: Number of candles to fetch (max 1000)
            start_time: Start datetime
            end_time: End datetime
            
        Returns:
            DataFrame with OHLCV data
        """
        symbol = symbol or self.symbol
        interval = interval or self.interval
        
        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": min(limit, 1000)
        }
        
        if start_time:
            params["startTime"] = int(start_time.timestamp() * 1000)
        if end_time:
            params["endTime"] = int(end_time.timestamp() * 1000)
            
        url = f"{self.BASE_URL}/klines"
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Convert to DataFrame
        df = pd.DataFrame(data, columns=[
            "timestamp", "open", "high", "low", "close", "volume",
            "close_time", "quote_volume", "trades", "taker_buy_base",
            "taker_buy_quote", "ignore"
        ])
        
        # Convert types
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float)
            
        df = df[["timestamp", "open", "high", "low", "close", "volume"]]
        df.set_index("timestamp", inplace=True)
        
        return df
    
    def fetch_historical_data(
        self,
        symbol: Optional[str] = None,
        interval: Optional[str] = None,
        days: int = 30
    ) -> pd.DataFrame:
        """
        Fetch historical data for a specified number of days.
        
        Args:
            symbol: Trading pair
            interval: Kline interval
            days: Number of days of history
            
        Returns:
            DataFrame with historical OHLCV data
        """
        symbol = symbol or self.symbol
        interval = interval or self.interval
        
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)
        
        all_data = []
        current_start = start_time
        
        # Fetch in batches of 1000 candles
        while current_start < end_time:
            df = self.fetch_klines(
                symbol=symbol,
                interval=interval,
                limit=1000,
                start_time=current_start,
                end_time=end_time
            )
            
            if df.empty:
                break
                
            all_data.append(df)
            current_start = df.index[-1] + timedelta(milliseconds=1)
            
            # Avoid infinite loop
            if len(all_data) > 100:
                break
                
        if not all_data:
            return pd.DataFrame()
            
        result = pd.concat(all_data)
        result = result[~result.index.duplicated(keep='first')]
        result.sort_index(inplace=True)
        
        return result
    
    def save_data(self, df: pd.DataFrame, filename: Optional[str] = None):
        """Save data to raw data directory."""
        if filename is None:
            filename = f"{self.symbol}_{self.interval}_{datetime.now().strftime('%Y%m%d')}.csv"
            
        filepath = RAW_DATA_DIR / filename
        df.to_csv(filepath)
        print(f"Data saved to {filepath}")
        
    def load_data(self, filename: str) -> pd.DataFrame:
        """Load data from raw data directory."""
        filepath = RAW_DATA_DIR / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Data file not found: {filepath}")
            
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
        return df


if __name__ == "__main__":
    # Example usage
    fetcher = BinanceDataFetcher()
    print("Fetching BTC/USDT 1h data...")
    df = fetcher.fetch_historical_data(days=7)
    print(f"Fetched {len(df)} candles")
    print(df.head())
    fetcher.save_data(df)
