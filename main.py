"""Main entry point for the AI Trading Strategy Designer."""
import argparse
import sys
from pathlib import Path

from data_fetcher import BinanceDataFetcher
from chart_reader import ChartReader
from strategy_ideator import StrategyIdeator
from human_feedback import HumanFeedbackCollector
from strategy_dna import StrategyDNA, StrategyEvolver
from market_regime_detector import MarketRegimeDetector


def run_dashboard():
    """Run the Streamlit dashboard."""
    print("🚀 Launching Streamlit dashboard...")
    print("   The dashboard will open in your browser.")
    print("   Press Ctrl+C to stop.\n")
    
    import subprocess
    import sys
    
    dashboard_path = Path(__file__).parent / "dashboard.py"
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", str(dashboard_path)])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped.")
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")
        print("   Make sure Streamlit is installed: pip install streamlit")


def analyze_market():
    """Run market analysis."""
    print("🔍 Analyzing Market...")
    
    fetcher = BinanceDataFetcher()
    df = fetcher.fetch_historical_data(days=7)
    
    reader = ChartReader()
    description = reader.describe_price_action(df)
    patterns = reader.detect_all_patterns(df)
    
    print(f"\n📊 Market Description:\n{description}\n")
    
    print("🎯 Detected Patterns:")
    for pattern_type, instances in patterns.items():
        print(f"  {pattern_type}: {len(instances)} instances")
        for instance in instances[:2]:  # Show first 2
            print(f"    - {instance['description']}")
    
    # Regime detection
    detector = MarketRegimeDetector()
    regime = detector.detect_regime(df)
    print(f"\n🌊 Market Regime: {regime['regime']} (confidence: {regime['confidence']:.2f})")
    
    # Generate strategy ideas
    ideator = StrategyIdeator()
    ideas = ideator.generate_strategy_ideas(regime, [], count=3)
    
    print(f"\n💡 Strategy Ideas Generated: {len(ideas)}")
    for i, idea in enumerate(ideas, 1):
        print(f"\n  {i}. {idea['title']}")
        print(f"     Concept: {idea['concept']}")
        print(f"     Edge: {idea['hypothesized_edge']}")
        print(f"     Confidence: {idea['confidence']:.2f}")


def record_feedback():
    """Interactive feedback recording."""
    print("📝 Recording Trading Feedback")
    print("=" * 50)
    
    collector = HumanFeedbackCollector()
    
    symbol = input("Symbol (default: BTCUSDT): ").strip() or "BTCUSDT"
    price = float(input("Entry Price: "))
    pattern = input("Pattern observed (optional): ").strip() or None
    reasoning = input("Your reasoning for this trade: ").strip()
    
    trade_context = {
        "symbol": symbol,
        "price": price,
        "pattern": pattern
    }
    
    archetype = collector.identify_strategy_archetype(reasoning, trade_context)
    print(f"\n✅ Identified Strategy Archetype: {archetype}")
    
    collector.record_trade_conversation(
        trade_context=trade_context,
        user_reasoning=reasoning
    )
    
    collector.update_intuition_model(archetype, trade_context)
    
    print("\n✅ Feedback recorded!")


def show_style_summary():
    """Show trading style summary."""
    collector = HumanFeedbackCollector()
    summary = collector.get_style_summary()
    
    print("🎨 Your Trading Style Summary")
    print("=" * 50)
    
    if "message" in summary:
        print(summary["message"])
    else:
        print(f"Total Trades Recorded: {summary['total_trades_recorded']}")
        print(f"Most Used Archetype: {summary['most_used_archetype']}")
        print(f"\nStyle Description:\n{summary['style_description']}")
        print(f"\nArchetype Distribution:")
        for arch, pct in summary['archetype_distribution'].items():
            print(f"  {arch}: {pct:.1%}")


def evolve_strategies():
    """Run strategy evolution."""
    print("🧬 Evolving Strategies...")
    
    # This would load existing strategies and evolve them
    # For now, just demonstrate the concept
    evolver = StrategyEvolver()
    
    print("Strategy evolution system ready.")
    print("Load strategies and run evolution in the Strategy Design Studio.")


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="AI Trading Strategy Designer - Your trading co-pilot"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Dashboard command
    subparsers.add_parser("dashboard", help="Launch the Streamlit dashboard")
    
    # Analyze command
    subparsers.add_parser("analyze", help="Analyze current market conditions")
    
    # Feedback command
    subparsers.add_parser("feedback", help="Record trading feedback")
    
    # Style command
    subparsers.add_parser("style", help="Show your trading style summary")
    
    # Evolve command
    subparsers.add_parser("evolve", help="Evolve strategies")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "dashboard":
        run_dashboard()
    elif args.command == "analyze":
        analyze_market()
    elif args.command == "feedback":
        record_feedback()
    elif args.command == "style":
        show_style_summary()
    elif args.command == "evolve":
        evolve_strategies()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
