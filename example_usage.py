"""Example usage of the AI Trading Strategy Designer."""
from data_fetcher import BinanceDataFetcher
from chart_reader import ChartReader
from strategy_ideator import StrategyIdeator
from market_regime_detector import MarketRegimeDetector
from human_feedback import HumanFeedbackCollector


def example_workflow():
    """Demonstrate a complete workflow."""
    print("🚀 AI Trading Strategy Designer - Example Workflow\n")
    
    # Step 1: Fetch market data
    print("1️⃣ Fetching market data...")
    fetcher = BinanceDataFetcher(symbol="BTCUSDT", interval="1h")
    try:
        df = fetcher.fetch_historical_data(days=7)
        print(f"   ✅ Fetched {len(df)} candles")
    except Exception as e:
        print(f"   ⚠️  Error fetching data: {e}")
        print("   Using sample data for demonstration...")
        import pandas as pd
        import numpy as np
        dates = pd.date_range(end=pd.Timestamp.now(), periods=100, freq="1H")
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
    
    # Step 2: Read chart and detect patterns
    print("\n2️⃣ Analyzing chart patterns...")
    reader = ChartReader()
    description = reader.describe_price_action(df)
    patterns = reader.detect_all_patterns(df)
    
    print(f"   📊 {description}")
    print(f"   🎯 Patterns detected:")
    for pattern_type, instances in patterns.items():
        print(f"      - {pattern_type}: {len(instances)} instances")
    
    # Step 3: Detect market regime
    print("\n3️⃣ Detecting market regime...")
    detector = MarketRegimeDetector()
    regime = detector.detect_regime(df)
    print(f"   🌊 Regime: {regime['regime']} (confidence: {regime['confidence']:.2f})")
    print(f"   📈 Price change: {regime['price_change_pct']:.2f}%")
    print(f"   📊 Volatility: {regime['volatility']:.2f}")
    
    # Step 4: Generate strategy ideas
    print("\n4️⃣ Generating strategy ideas...")
    ideator = StrategyIdeator()
    all_patterns = []
    for pattern_list in patterns.values():
        all_patterns.extend(pattern_list)
    
    ideas = ideator.generate_strategy_ideas(regime, all_patterns[-10:], count=3)
    print(f"   💡 Generated {len(ideas)} strategy ideas:")
    for i, idea in enumerate(ideas, 1):
        print(f"\n   Idea {i}: {idea['title']}")
        print(f"      Concept: {idea['concept']}")
        print(f"      Edge: {idea['hypothesized_edge']}")
        print(f"      Confidence: {idea['confidence']:.2f}")
    
    # Step 5: Record feedback (example)
    print("\n5️⃣ Recording feedback example...")
    collector = HumanFeedbackCollector()
    trade_context = {
        "symbol": "BTCUSDT",
        "price": df["close"].iloc[-1],
        "pattern": "momentum_wave" if ideas else None
    }
    user_reasoning = "I see a momentum wave forming, entering long position"
    archetype = collector.identify_strategy_archetype(user_reasoning, trade_context)
    print(f"   ✅ Identified archetype: {archetype}")
    
    collector.record_trade_conversation(
        trade_context=trade_context,
        user_reasoning=user_reasoning,
        ai_question="What made you confident in this momentum wave?",
        ai_understanding="User is following momentum patterns in trending markets"
    )
    
    collector.update_intuition_model(archetype, trade_context)
    
    # Step 6: Show style summary
    print("\n6️⃣ Trading style summary...")
    summary = collector.get_style_summary()
    if "message" not in summary:
        print(f"   📊 Total trades: {summary['total_trades_recorded']}")
        print(f"   🎨 Style: {summary['style_description']}")
    
    print("\n✅ Workflow complete!")
    print("\n💡 Next steps:")
    print("   - Run 'python main.py dashboard' to launch the interactive dashboard")
    print("   - Run 'python main.py analyze' for market analysis")
    print("   - Run 'python main.py feedback' to record more trades")


if __name__ == "__main__":
    example_workflow()
