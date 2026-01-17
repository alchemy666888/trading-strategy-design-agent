"""Market regime detection module."""
import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime

from config import MARKET_REGIME_DETECTOR_DIR


class MarketRegimeDetector:
    """Detects and classifies market regimes."""
    
    def __init__(self):
        self.regime_history = []
        
    def detect_regime(self, df: pd.DataFrame, lookback: int = 50) -> Dict:
        """
        Detect current market regime.
        
        Args:
            df: Price DataFrame
            lookback: Number of periods to analyze
            
        Returns:
            Regime classification with confidence
        """
        if len(df) < lookback:
            lookback = len(df)
            
        recent = df.tail(lookback)
        
        # Calculate metrics
        price_change = (recent["close"].iloc[-1] - recent["close"].iloc[0]) / recent["close"].iloc[0] * 100
        
        # Volatility
        returns = recent["close"].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252) if len(returns) > 1 else 0
        
        # Trend strength (ADX-like calculation)
        high_low = recent["high"] - recent["low"]
        high_close = abs(recent["high"] - recent["close"].shift())
        low_close = abs(recent["low"] - recent["close"].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(14).mean().iloc[-1] if len(tr) >= 14 else tr.mean()
        
        # Trend direction
        ema_fast = recent["close"].ewm(span=10).mean()
        ema_slow = recent["close"].ewm(span=20).mean()
        trend_direction = 1 if ema_fast.iloc[-1] > ema_slow.iloc[-1] else -1
        
        # Volume trend
        volume_ma = recent["volume"].rolling(20).mean()
        recent_volume = recent["volume"].tail(5).mean()
        volume_ratio = recent_volume / volume_ma.iloc[-1] if volume_ma.iloc[-1] > 0 else 1
        
        # Classify regime
        if abs(price_change) < 2 and volatility < 0.3:
            regime = "ranging"
            confidence = 0.8 if abs(price_change) < 1 else 0.6
        elif price_change > 5 and trend_direction > 0:
            regime = "strong_uptrend"
            confidence = 0.9
        elif price_change < -5 and trend_direction < 0:
            regime = "strong_downtrend"
            confidence = 0.9
        elif price_change > 2 and trend_direction > 0:
            regime = "uptrend"
            confidence = 0.75
        elif price_change < -2 and trend_direction < 0:
            regime = "downtrend"
            confidence = 0.75
        elif volatility > 0.5:
            regime = "high_volatility"
            confidence = 0.7
        else:
            regime = "transitioning"
            confidence = 0.5
        
        regime_data = {
            "regime": regime,
            "confidence": confidence,
            "price_change_pct": price_change,
            "volatility": volatility,
            "trend_direction": "up" if trend_direction > 0 else "down",
            "volume_ratio": volume_ratio,
            "atr": atr,
            "timestamp": df.index[-1] if isinstance(df.index[-1], datetime) else datetime.now()
        }
        
        self.regime_history.append(regime_data)
        return regime_data
    
    def get_regime_history(self, limit: int = 100) -> List[Dict]:
        """Get recent regime history."""
        return self.regime_history[-limit:]
    
    def is_suitable_for_strategy(self, regime: str, strategy_personality: str) -> bool:
        """
        Check if a market regime is suitable for a strategy personality.
        
        Args:
            regime: Current market regime
            strategy_personality: Strategy personality type
            
        Returns:
            True if regime suits the strategy
        """
        suitability_map = {
            "aggressive": ["strong_uptrend", "strong_downtrend", "uptrend", "downtrend"],
            "patient": ["ranging", "transitioning"],
            "opportunistic": ["high_volatility", "transitioning", "ranging"],
            "balanced": ["uptrend", "downtrend", "ranging"]
        }
        
        suitable_regimes = suitability_map.get(strategy_personality, [])
        return regime in suitable_regimes


if __name__ == "__main__":
    # Example usage
    from data_fetcher import BinanceDataFetcher
    
    fetcher = BinanceDataFetcher()
    df = fetcher.fetch_historical_data(days=7)
    
    detector = MarketRegimeDetector()
    regime = detector.detect_regime(df)
    
    print(f"Current Regime: {regime['regime']}")
    print(f"Confidence: {regime['confidence']:.2f}")
    print(f"Price Change: {regime['price_change_pct']:.2f}%")
    print(f"Volatility: {regime['volatility']:.2f}")
    print(f"Volume Ratio: {regime['volume_ratio']:.2f}")
    
    # Check suitability
    print(f"\nSuitability for 'patient' strategy: {detector.is_suitable_for_strategy(regime['regime'], 'patient')}")
