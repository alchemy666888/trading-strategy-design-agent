"""Chart reader module - translates price action into plain English."""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import json
from pathlib import Path

from config import PATTERN_SCRAPBOOK_DIR


class ChartReader:
    """Reads charts and identifies patterns in plain English."""
    
    def __init__(self, lookback_periods: int = 20):
        self.lookback_periods = lookback_periods
        
    def calculate_ema(self, df: pd.DataFrame, period: int, column: str = "close") -> pd.Series:
        """Calculate Exponential Moving Average."""
        return df[column].ewm(span=period, adjust=False).mean()
    
    def describe_price_action(self, df: pd.DataFrame, recent_periods: int = 10) -> str:
        """
        Describe recent price action in plain English.
        
        Args:
            df: DataFrame with OHLCV data
            recent_periods: Number of recent candles to analyze
            
        Returns:
            Plain English description of price action
        """
        if len(df) < recent_periods:
            recent_periods = len(df)
            
        recent = df.tail(recent_periods)
        
        # Calculate basic metrics
        price_change = (recent["close"].iloc[-1] - recent["close"].iloc[0]) / recent["close"].iloc[0] * 100
        avg_volume = recent["volume"].mean()
        recent_volume = recent["volume"].tail(3).mean()
        volume_trend = "increasing" if recent_volume > avg_volume * 1.2 else "decreasing" if recent_volume < avg_volume * 0.8 else "stable"
        
        # Calculate volatility
        volatility = recent["high"].max() - recent["low"].min()
        avg_range = (recent["high"] - recent["low"]).mean()
        volatility_desc = "high" if volatility > avg_range * 1.5 else "low" if volatility < avg_range * 0.5 else "normal"
        
        # Determine trend
        if price_change > 2:
            trend = "strongly bullish"
        elif price_change > 0.5:
            trend = "bullish"
        elif price_change < -2:
            trend = "strongly bearish"
        elif price_change < -0.5:
            trend = "bearish"
        else:
            trend = "ranging"
            
        # Describe wicks
        last_candle = recent.iloc[-1]
        upper_wick = last_candle["high"] - max(last_candle["open"], last_candle["close"])
        lower_wick = min(last_candle["open"], last_candle["close"]) - last_candle["low"]
        body = abs(last_candle["close"] - last_candle["open"])
        
        wick_desc = ""
        if upper_wick > body * 2:
            wick_desc = " with a long upper wick (rejection)"
        elif lower_wick > body * 2:
            wick_desc = " with a long lower wick (support)"
            
        description = (
            f"Price is {trend} over the last {recent_periods} candles, "
            f"moving {abs(price_change):.2f}%. "
            f"Volume is {volume_trend} and volatility is {volatility_desc}. "
            f"The last candle{wick_desc}."
        )
        
        return description
    
    def detect_hesitation(self, df: pd.DataFrame, threshold: float = 0.02) -> List[Dict]:
        """
        Detect "The Hesitation" pattern - consolidation near a level.
        
        Pattern: Price consolidates near a support/resistance level with decreasing volatility.
        
        Returns:
            List of detected pattern instances
        """
        patterns = []
        
        if len(df) < self.lookback_periods:
            return patterns
            
        # Calculate EMA as reference level
        ema20 = self.calculate_ema(df, 20)
        
        for i in range(self.lookback_periods, len(df)):
            window = df.iloc[i - self.lookback_periods:i]
            current_price = df.iloc[i]["close"]
            ema_value = ema20.iloc[i]
            
            # Check if price is hugging the EMA
            price_distance = abs(current_price - ema_value) / ema_value
            
            if price_distance < threshold:
                # Check for decreasing volatility (consolidation)
                recent_volatility = window.tail(4)["high"].max() - window.tail(4)["low"].min()
                earlier_volatility = window.head(4)["high"].max() - window.head(4)["low"].min()
                
                if recent_volatility < earlier_volatility * 0.7:
                    # Check for low volume
                    recent_volume = window.tail(4)["volume"].mean()
                    avg_volume = window["volume"].mean()
                    
                    if recent_volume < avg_volume * 1.2:
                        patterns.append({
                            "timestamp": df.index[i],
                            "pattern": "hesitation",
                            "description": f"Price consolidating near {ema_value:.2f} with decreasing volatility",
                            "price": current_price,
                            "level": ema_value,
                            "confidence": 0.7
                        })
                        
        return patterns
    
    def detect_rejection(self, df: pd.DataFrame, wick_ratio: float = 2.0) -> List[Dict]:
        """
        Detect "The Rejection" pattern - wicky candle at resistance/support.
        
        Pattern: Candle with long wick at a key level, indicating rejection.
        
        Returns:
            List of detected pattern instances
        """
        patterns = []
        
        if len(df) < 10:
            return patterns
            
        # Calculate support/resistance levels (recent highs and lows)
        lookback = 20
        
        for i in range(lookback, len(df)):
            candle = df.iloc[i]
            window = df.iloc[i - lookback:i]
            
            # Calculate wicks
            body = abs(candle["close"] - candle["open"])
            upper_wick = candle["high"] - max(candle["open"], candle["close"])
            lower_wick = min(candle["open"], candle["close"]) - candle["low"]
            
            # Check for upper rejection (at resistance)
            if upper_wick > body * wick_ratio and body > 0:
                resistance = window["high"].max()
                if abs(candle["high"] - resistance) / resistance < 0.01:  # Within 1% of resistance
                    patterns.append({
                        "timestamp": df.index[i],
                        "pattern": "rejection_upper",
                        "description": f"Upper rejection at {resistance:.2f} with {upper_wick/body:.1f}x wick",
                        "price": candle["close"],
                        "level": resistance,
                        "wick_ratio": upper_wick / body,
                        "confidence": min(0.9, 0.5 + (upper_wick / body) / 10)
                    })
                    
            # Check for lower rejection (at support)
            if lower_wick > body * wick_ratio and body > 0:
                support = window["low"].min()
                if abs(candle["low"] - support) / support < 0.01:  # Within 1% of support
                    patterns.append({
                        "timestamp": df.index[i],
                        "pattern": "rejection_lower",
                        "description": f"Lower rejection at {support:.2f} with {lower_wick/body:.1f}x wick",
                        "price": candle["close"],
                        "level": support,
                        "wick_ratio": lower_wick / body,
                        "confidence": min(0.9, 0.5 + (lower_wick / body) / 10)
                    })
                    
        return patterns
    
    def detect_momentum_wave(self, df: pd.DataFrame, min_candles: int = 4) -> List[Dict]:
        """
        Detect "The Momentum Wave" pattern - series of trending candles.
        
        Pattern: Consecutive candles moving in the same direction with increasing volume.
        
        Returns:
            List of detected pattern instances
        """
        patterns = []
        
        if len(df) < min_candles + 5:
            return patterns
            
        i = min_candles
        while i < len(df):
            window = df.iloc[i - min_candles:i]
            
            # Check if all candles are bullish
            bullish_count = sum(window["close"] > window["open"])
            bearish_count = sum(window["close"] < window["open"])
            
            if bullish_count >= min_candles - 1:
                # Check for increasing volume
                volumes = window["volume"].values
                volume_increasing = all(volumes[j] >= volumes[j-1] * 0.9 for j in range(1, len(volumes)))
                
                if volume_increasing:
                    price_change = (window["close"].iloc[-1] - window["close"].iloc[0]) / window["close"].iloc[0] * 100
                    patterns.append({
                        "timestamp": df.index[i],
                        "pattern": "momentum_wave_bullish",
                        "description": f"Bullish momentum wave: {min_candles} consecutive bullish candles, {price_change:.2f}% move",
                        "price": window["close"].iloc[-1],
                        "candles": min_candles,
                        "price_change_pct": price_change,
                        "confidence": min(0.9, 0.6 + price_change / 10)
                    })
                    i += min_candles  # Skip ahead
                    continue
                    
            elif bearish_count >= min_candles - 1:
                # Check for increasing volume
                volumes = window["volume"].values
                volume_increasing = all(volumes[j] >= volumes[j-1] * 0.9 for j in range(1, len(volumes)))
                
                if volume_increasing:
                    price_change = (window["close"].iloc[-1] - window["close"].iloc[0]) / window["close"].iloc[0] * 100
                    patterns.append({
                        "timestamp": df.index[i],
                        "pattern": "momentum_wave_bearish",
                        "description": f"Bearish momentum wave: {min_candles} consecutive bearish candles, {price_change:.2f}% move",
                        "price": window["close"].iloc[-1],
                        "candles": min_candles,
                        "price_change_pct": price_change,
                        "confidence": min(0.9, 0.6 + abs(price_change) / 10)
                    })
                    i += min_candles  # Skip ahead
                    continue
                    
            i += 1
            
        return patterns
    
    def detect_all_patterns(self, df: pd.DataFrame) -> Dict[str, List[Dict]]:
        """Detect all three core patterns."""
        return {
            "hesitation": self.detect_hesitation(df),
            "rejection": self.detect_rejection(df),
            "momentum_wave": self.detect_momentum_wave(df)
        }
    
    def save_pattern(self, pattern_data: Dict, df_snippet: pd.DataFrame):
        """Save a detected pattern to the scrapbook."""
        timestamp_str = pattern_data["timestamp"].strftime("%Y%m%d_%H%M%S")
        filename = f"{pattern_data['pattern']}_{timestamp_str}.json"
        filepath = PATTERN_SCRAPBOOK_DIR / filename
        
        # Save pattern metadata
        pattern_export = {
            **pattern_data,
            "timestamp": pattern_data["timestamp"].isoformat(),
            "data_points": len(df_snippet)
        }
        
        with open(filepath, "w") as f:
            json.dump(pattern_export, f, indent=2)
            
        # Save associated price data
        csv_filename = f"{pattern_data['pattern']}_{timestamp_str}.csv"
        csv_filepath = PATTERN_SCRAPBOOK_DIR / csv_filename
        df_snippet.to_csv(csv_filepath)
        
        print(f"Pattern saved to {filepath}")


if __name__ == "__main__":
    # Example usage
    from data_fetcher import BinanceDataFetcher
    
    fetcher = BinanceDataFetcher()
    print("Fetching data...")
    df = fetcher.fetch_historical_data(days=7)
    
    reader = ChartReader()
    print("\nPrice action description:")
    print(reader.describe_price_action(df))
    
    print("\nDetecting patterns...")
    patterns = reader.detect_all_patterns(df)
    
    for pattern_type, instances in patterns.items():
        print(f"\n{pattern_type}: {len(instances)} instances")
        for instance in instances[:3]:  # Show first 3
            print(f"  - {instance['description']}")
