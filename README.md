# AI Trading Strategy Designer

> *"An AI co-pilot that doesn't just backtest strategies, but dreams them up — learning market rhythms, evolving its intuition, and whispering trade ideas that feel human but are born from data rivers."*

## Project Vibe

This is a conversational AI system designed to be your trading partner. It learns to see markets like you do, generates strategy ideas, adapts to your style, and evolves strategies over time.

## Quick Start

### Setup

```bash
# Install dependencies (using Poetry)
poetry install

# Or using pip
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Run the Dashboard

```bash
streamlit run dashboard.py
```

### Run Jupyter Lab

```bash
jupyter lab
```

## Project Structure

```
trading-strategy-design-agent/
├── data/              # Market data (raw, processed, emotions)
├── strategies/        # Strategy library (active, incubating, archived, experimental)
├── brain/            # AI memory, intuition, and dreams
├── journal/          # Trading journal and conversations
├── pattern_scrapbook/ # Chart patterns the AI notices
├── edge_hypothesis_tracker/ # Strategy ideas being tested
├── style_mirror/     # Visualization of your trading style
├── market_regime_detector/ # Market condition analysis
└── analogy_engine/   # Market analogies and comparisons
```

## Development Phases

- **Phase 1: The Mimic** - Pattern recognition engine
- **Phase 2: The Dreamer** - Strategy ideation module
- **Phase 3: The Student** - Intuition model
- **Phase 4: The Evolver** - Strategy evolution system
- **Phase 5: The Partner** - Collaborative design studio

## Philosophy

1. The AI is a mirror, not an oracle
2. Every strategy has its season
3. Simplicity emerges from complexity
4. The best edge is the one you understand
5. Profit is a byproduct of process
