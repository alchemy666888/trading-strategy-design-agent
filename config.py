"""Configuration module for the Trading Strategy Designer."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EMOTIONS_DATA_DIR = DATA_DIR / "emotions"

STRATEGIES_DIR = PROJECT_ROOT / "strategies"
ACTIVE_STRATEGIES_DIR = STRATEGIES_DIR / "active"
INCUBATING_STRATEGIES_DIR = STRATEGIES_DIR / "incubating"
ARCHIVED_STRATEGIES_DIR = STRATEGIES_DIR / "archived"
EXPERIMENTAL_STRATEGIES_DIR = STRATEGIES_DIR / "experimental"

BRAIN_DIR = PROJECT_ROOT / "brain"
MEMORY_DIR = BRAIN_DIR / "memory"
INTUITION_DIR = BRAIN_DIR / "intuition"
DREAMS_DIR = BRAIN_DIR / "dreams"

JOURNAL_DIR = PROJECT_ROOT / "journal"
DAILY_JOURNAL_DIR = JOURNAL_DIR / "daily"
INSIGHTS_DIR = JOURNAL_DIR / "insights"
CONVERSATIONS_DIR = JOURNAL_DIR / "conversations"

PATTERN_SCRAPBOOK_DIR = PROJECT_ROOT / "pattern_scrapbook"
EDGE_HYPOTHESIS_TRACKER_DIR = PROJECT_ROOT / "edge_hypothesis_tracker"
STYLE_MIRROR_DIR = PROJECT_ROOT / "style_mirror"
MARKET_REGIME_DETECTOR_DIR = PROJECT_ROOT / "market_regime_detector"
ANALOGY_ENGINE_DIR = PROJECT_ROOT / "analogy_engine"

# API Configuration
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Trading Configuration
DEFAULT_SYMBOL = os.getenv("DEFAULT_SYMBOL", "BTCUSDT")
DEFAULT_INTERVAL = os.getenv("DEFAULT_INTERVAL", "1h")

# Create directories if they don't exist
for directory in [
    RAW_DATA_DIR, PROCESSED_DATA_DIR, EMOTIONS_DATA_DIR,
    ACTIVE_STRATEGIES_DIR, INCUBATING_STRATEGIES_DIR,
    ARCHIVED_STRATEGIES_DIR, EXPERIMENTAL_STRATEGIES_DIR,
    MEMORY_DIR, INTUITION_DIR, DREAMS_DIR,
    DAILY_JOURNAL_DIR, INSIGHTS_DIR, CONVERSATIONS_DIR,
    PATTERN_SCRAPBOOK_DIR, EDGE_HYPOTHESIS_TRACKER_DIR,
    STYLE_MIRROR_DIR, MARKET_REGIME_DETECTOR_DIR, ANALOGY_ENGINE_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)
