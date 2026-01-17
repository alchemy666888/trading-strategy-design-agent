"""Strategy ideation module - generates trading strategy ideas using LLM."""
import json
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path

from config import DREAMS_DIR, EDGE_HYPOTHESIS_TRACKER_DIR


class StrategyIdeator:
    """Generates trading strategy ideas based on market conditions."""
    
    def __init__(self, use_local_llm: bool = True):
        self.use_local_llm = use_local_llm
        self.dreams_dir = DREAMS_DIR
        self.hypothesis_tracker_dir = EDGE_HYPOTHESIS_TRACKER_DIR
        
    def analyze_market_regime(self, df, description: str) -> Dict:
        """
        Analyze current market regime.
        
        Args:
            df: Price DataFrame
            description: Text description of price action
            
        Returns:
            Market regime analysis
        """
        # Simple regime detection
        recent = df.tail(20)
        price_change = (recent["close"].iloc[-1] - recent["close"].iloc[0]) / recent["close"].iloc[0] * 100
        
        volatility = (recent["high"].max() - recent["low"].min()) / recent["close"].mean()
        avg_volatility = (df["high"] - df["low"]).mean() / df["close"].mean()
        
        volume_trend = recent["volume"].tail(5).mean() / recent["volume"].head(5).mean()
        
        if abs(price_change) < 1 and volatility < avg_volatility * 0.8:
            regime = "ranging"
        elif price_change > 2:
            regime = "strong_uptrend"
        elif price_change < -2:
            regime = "strong_downtrend"
        elif price_change > 0:
            regime = "uptrend"
        else:
            regime = "downtrend"
            
        return {
            "regime": regime,
            "volatility": "high" if volatility > avg_volatility * 1.2 else "low" if volatility < avg_volatility * 0.8 else "normal",
            "volume_trend": "increasing" if volume_trend > 1.2 else "decreasing" if volume_trend < 0.8 else "stable",
            "description": description
        }
    
    def generate_strategy_ideas(
        self,
        market_regime: Dict,
        recent_patterns: List[Dict],
        count: int = 5
    ) -> List[Dict]:
        """
        Generate trading strategy ideas based on market conditions.
        
        Args:
            market_regime: Market regime analysis
            recent_patterns: Recently detected patterns
            count: Number of ideas to generate
            
        Returns:
            List of strategy ideas
        """
        # For now, use rule-based idea generation
        # In Phase 2, this will use an LLM
        
        ideas = []
        
        regime = market_regime["regime"]
        volatility = market_regime["volatility"]
        volume_trend = market_regime["volume_trend"]
        
        # Idea 1: Range trading in consolidation
        if regime == "ranging" and volatility == "low":
            ideas.append({
                "title": "Fade the Range",
                "concept": "Trade bounces off support and resistance in a ranging market",
                "entry_logic": "Buy near support, sell near resistance",
                "exit_logic": "Take profit at opposite boundary, stop loss outside range",
                "hypothesized_edge": "Mean reversion in low volatility environments",
                "market_condition": "ranging, low volatility",
                "confidence": 0.7,
                "visual_description": "Horizontal channel with buy at bottom, sell at top"
            })
        
        # Idea 2: Momentum continuation
        if regime in ["uptrend", "strong_uptrend"] and volume_trend == "increasing":
            ideas.append({
                "title": "Ride the Wave",
                "concept": "Enter on pullbacks in an uptrend with increasing volume",
                "entry_logic": "Buy on retest of EMA or support level",
                "exit_logic": "Trail stop or take profit at resistance",
                "hypothesized_edge": "Trend continuation with volume confirmation",
                "market_condition": "uptrend, increasing volume",
                "confidence": 0.75,
                "visual_description": "Uptrending price with pullback entries"
            })
        
        # Idea 3: Rejection fade
        if any(p.get("pattern") in ["rejection_upper", "rejection_lower"] for p in recent_patterns):
            ideas.append({
                "title": "Fade the Rejection",
                "concept": "Trade against strong rejections at key levels",
                "entry_logic": "Enter opposite direction after rejection wick",
                "exit_logic": "Quick profit target, tight stop",
                "hypothesized_edge": "Rejections often lead to reversals",
                "market_condition": "rejection patterns present",
                "confidence": 0.65,
                "visual_description": "Long wick candle followed by reversal"
            })
        
        # Idea 4: Breakout after consolidation
        if regime == "ranging" and volatility == "low" and volume_trend == "increasing":
            ideas.append({
                "title": "Breakout Hunter",
                "concept": "Trade breakouts from consolidation with volume confirmation",
                "entry_logic": "Enter on break of range with volume spike",
                "exit_logic": "Target measured move, stop below breakout level",
                "hypothesized_edge": "Compressed energy releases in direction of volume",
                "market_condition": "ranging, low vol, increasing volume",
                "confidence": 0.7,
                "visual_description": "Tight range breaking out with volume"
            })
        
        # Idea 5: Volume divergence
        if regime in ["uptrend", "downtrend"] and volume_trend == "decreasing":
            ideas.append({
                "title": "Volume Divergence Fade",
                "concept": "Fade trend when volume is decreasing (weakness signal)",
                "entry_logic": "Enter counter-trend when volume diverges from price",
                "exit_logic": "Quick reversal target, stop beyond trend line",
                "hypothesized_edge": "Trends without volume support are vulnerable",
                "market_condition": "trending with decreasing volume",
                "confidence": 0.6,
                "visual_description": "Price making new highs/lows but volume declining"
            })
        
        # Fill remaining slots with generic ideas if needed
        while len(ideas) < count:
            ideas.append({
                "title": f"Strategy Idea {len(ideas) + 1}",
                "concept": "Explore this market condition further",
                "entry_logic": "To be defined",
                "exit_logic": "To be defined",
                "hypothesized_edge": "Requires further analysis",
                "market_condition": regime,
                "confidence": 0.5,
                "visual_description": "Pending analysis"
            })
        
        return ideas[:count]
    
    def save_strategy_idea(self, idea: Dict, market_context: Dict):
        """Save a strategy idea to the dreams directory."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"strategy_idea_{timestamp}.json"
        filepath = self.dreams_dir / filename
        
        idea_export = {
            **idea,
            "created_at": datetime.now().isoformat(),
            "market_context": market_context
        }
        
        with open(filepath, "w") as f:
            json.dump(idea_export, f, indent=2)
            
        print(f"Strategy idea saved to {filepath}")
        return filepath
    
    def track_hypothesis(self, idea: Dict, test_results: Optional[Dict] = None):
        """Track a strategy hypothesis and its testing results."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"hypothesis_{timestamp}.json"
        filepath = self.hypothesis_tracker_dir / filename
        
        hypothesis = {
            "idea": idea,
            "created_at": datetime.now().isoformat(),
            "status": "testing",
            "test_results": test_results or {}
        }
        
        with open(filepath, "w") as f:
            json.dump(hypothesis, f, indent=2)
            
        return filepath


if __name__ == "__main__":
    # Example usage
    import pandas as pd
    from data_fetcher import BinanceDataFetcher
    from chart_reader import ChartReader
    
    fetcher = BinanceDataFetcher()
    df = fetcher.fetch_historical_data(days=7)
    
    reader = ChartReader()
    description = reader.describe_price_action(df)
    patterns = reader.detect_all_patterns(df)
    
    ideator = StrategyIdeator()
    regime = ideator.analyze_market_regime(df, description)
    
    # Flatten patterns list
    all_patterns = []
    for pattern_list in patterns.values():
        all_patterns.extend(pattern_list)
    
    ideas = ideator.generate_strategy_ideas(regime, all_patterns[-10:], count=5)
    
    print(f"\nMarket Regime: {regime['regime']}")
    print(f"\nGenerated {len(ideas)} strategy ideas:\n")
    
    for i, idea in enumerate(ideas, 1):
        print(f"{i}. {idea['title']}")
        print(f"   Concept: {idea['concept']}")
        print(f"   Edge: {idea['hypothesized_edge']}")
        print(f"   Confidence: {idea['confidence']:.2f}\n")
