# Quick Start Guide

## Installation

### Option 1: Using pip
```bash
pip install -r requirements.txt
```

### Option 2: Using Poetry (recommended)
```bash
poetry install
```

## Environment Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your API keys (optional for basic usage):
   - `BINANCE_API_KEY` - For live market data
   - `OPENAI_API_KEY` - For LLM-powered strategy ideation (optional)

## Running the System

### Launch the Dashboard
```bash
python main.py dashboard
```
or directly:
```bash
streamlit run dashboard.py
```

### Analyze Market
```bash
python main.py analyze
```

### Record Trading Feedback
```bash
python main.py feedback
```

### View Your Trading Style
```bash
python main.py style
```

### Run Example Workflow
```bash
python example_usage.py
```

## Project Structure

```
trading-strategy-design-agent/
├── main.py                 # Main CLI entry point
├── dashboard.py            # Streamlit dashboard
├── data_fetcher.py         # Binance API integration
├── chart_reader.py         # Pattern recognition engine
├── strategy_ideator.py     # Strategy idea generation
├── strategy_dna.py         # Strategy evolution system
├── market_regime_detector.py  # Market condition analysis
├── human_feedback.py       # Learning from your trades
├── config.py              # Configuration
└── example_usage.py       # Example workflow
```

## Features by Phase

### ✅ Phase 1: The Mimic (Completed)
- Pattern recognition: Hesitation, Rejection, Momentum Wave
- Chart reading in plain English
- Real-time data visualization

### ✅ Phase 2: The Dreamer (Completed)
- Strategy ideation based on market conditions
- Market regime detection
- Hypothesis tracking

### ✅ Phase 3: The Student (Completed)
- Human feedback collection
- Trading style learning
- Archetype identification

### ✅ Phase 4: The Evolver (Completed)
- Strategy DNA encoding
- Genetic algorithm for strategy evolution
- Strategy lifecycle management

### 🚧 Phase 5: The Partner (In Progress)
- Collaborative design studio (dashboard)
- Real-time AI observations
- Strategy canvas interface

## Next Steps

1. **Start with the Dashboard**: `python main.py dashboard`
2. **Explore Patterns**: Watch how the AI detects chart patterns
3. **Record Trades**: Use `python main.py feedback` to teach the AI your style
4. **Generate Ideas**: Let the AI suggest strategy concepts
5. **Evolve Strategies**: Use the evolution system to improve strategies

## Tips

- The system works without API keys for basic pattern detection (uses sample data)
- Start by recording a few trades to build your style profile
- Use the dashboard to visualize patterns and market conditions
- Strategy ideas are saved in `brain/dreams/` for later review

## Philosophy

Remember the core principles:
1. The AI is a mirror, not an oracle
2. Every strategy has its season
3. Simplicity emerges from complexity
4. The best edge is the one you understand
5. Profit is a byproduct of process

Enjoy your trading journey! 🚀
