"""Human feedback module for learning from user's trading decisions."""
import json
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

from config import CONVERSATIONS_DIR, INTUITION_DIR


class HumanFeedbackCollector:
    """Collects and processes human feedback on trading decisions."""
    
    def __init__(self):
        self.conversations_file = CONVERSATIONS_DIR / "trade_dialogue.jsonl"
        self.intuition_file = INTUITION_DIR / "intuition_matrix.json"
        
    def record_trade_conversation(
        self,
        trade_context: Dict,
        user_reasoning: str,
        ai_question: Optional[str] = None,
        ai_understanding: Optional[str] = None
    ):
        """
        Record a conversation about a trading decision.
        
        Args:
            trade_context: Context of the trade (price, patterns, etc.)
            user_reasoning: User's explanation of their decision
            ai_question: Question the AI asked for clarification
            ai_understanding: AI's understanding of the decision
        """
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "trade_context": trade_context,
            "user_reasoning": user_reasoning,
            "ai_question": ai_question,
            "ai_understanding": ai_understanding
        }
        
        # Append to JSONL file
        with open(self.conversations_file, "a") as f:
            f.write(json.dumps(conversation) + "\n")
            
        print(f"Conversation recorded: {self.conversations_file}")
    
    def identify_strategy_archetype(self, user_reasoning: str, trade_context: Dict) -> str:
        """
        Identify the strategy archetype used in a trade.
        
        Args:
            user_reasoning: User's explanation
            trade_context: Trade context
            
        Returns:
            Strategy archetype name
        """
        reasoning_lower = user_reasoning.lower()
        
        # Simple keyword-based archetype detection
        # In Phase 3, this will use embeddings and ML
        
        if any(word in reasoning_lower for word in ["support", "resistance", "level", "bounce"]):
            return "level_bounce"
        elif any(word in reasoning_lower for word in ["trend", "momentum", "continuation"]):
            return "trend_following"
        elif any(word in reasoning_lower for word in ["reversal", "fade", "contrarian"]):
            return "mean_reversion"
        elif any(word in reasoning_lower for word in ["breakout", "break", "range"]):
            return "breakout"
        elif any(word in reasoning_lower for word in ["divergence", "volume"]):
            return "divergence"
        else:
            return "discretionary"
    
    def update_intuition_model(self, archetype: str, trade_context: Dict, outcome: Optional[str] = None):
        """
        Update the intuition model with new learning.
        
        Args:
            archetype: Strategy archetype used
            trade_context: Context of the trade
            outcome: Trade outcome (optional)
        """
        # Load existing intuition data
        if self.intuition_file.exists():
            with open(self.intuition_file, "r") as f:
                intuition_data = json.load(f)
        else:
            intuition_data = {
                "archetypes": {},
                "patterns": {},
                "risk_tolerance": {},
                "style_signature": {}
            }
        
        # Update archetype usage
        if archetype not in intuition_data["archetypes"]:
            intuition_data["archetypes"][archetype] = {
                "count": 0,
                "contexts": [],
                "outcomes": []
            }
        
        intuition_data["archetypes"][archetype]["count"] += 1
        intuition_data["archetypes"][archetype]["contexts"].append(trade_context)
        
        if outcome:
            intuition_data["archetypes"][archetype]["outcomes"].append(outcome)
        
        # Save updated intuition
        with open(self.intuition_file, "w") as f:
            json.dump(intuition_data, f, indent=2)
            
        print(f"Intuition model updated: {archetype}")
    
    def get_style_summary(self) -> Dict:
        """Get a summary of the user's trading style."""
        if not self.intuition_file.exists():
            return {"message": "No intuition data yet. Start recording trades!"}
        
        with open(self.intuition_file, "r") as f:
            intuition_data = json.load(f)
        
        archetypes = intuition_data.get("archetypes", {})
        
        if not archetypes:
            return {"message": "No archetype data yet"}
        
        # Calculate style metrics
        total_trades = sum(arch["count"] for arch in archetypes.values())
        archetype_distribution = {
            arch: data["count"] / total_trades 
            for arch, data in archetypes.items()
        }
        
        most_used = max(archetype_distribution.items(), key=lambda x: x[1])
        
        return {
            "total_trades_recorded": total_trades,
            "archetype_distribution": archetype_distribution,
            "most_used_archetype": most_used[0],
            "style_description": self._generate_style_description(archetype_distribution)
        }
    
    def _generate_style_description(self, distribution: Dict) -> str:
        """Generate a human-readable style description."""
        if not distribution:
            return "Style still forming..."
        
        descriptions = []
        
        if distribution.get("trend_following", 0) > 0.4:
            descriptions.append("You prefer trend-following strategies")
        if distribution.get("mean_reversion", 0) > 0.4:
            descriptions.append("You favor mean-reversion approaches")
        if distribution.get("breakout", 0) > 0.3:
            descriptions.append("You look for breakout opportunities")
        if distribution.get("level_bounce", 0) > 0.3:
            descriptions.append("You trade off key support/resistance levels")
        
        if not descriptions:
            descriptions.append("Your style is developing and diverse")
        
        return ". ".join(descriptions) + "."


if __name__ == "__main__":
    # Example usage
    collector = HumanFeedbackCollector()
    
    # Simulate a trade conversation
    trade_context = {
        "symbol": "BTCUSDT",
        "price": 50000,
        "pattern": "rejection_upper",
        "market_regime": "ranging"
    }
    
    user_reasoning = "I saw a rejection at resistance, so I'm fading it and going short"
    archetype = collector.identify_strategy_archetype(user_reasoning, trade_context)
    
    print(f"Identified archetype: {archetype}")
    
    collector.record_trade_conversation(
        trade_context=trade_context,
        user_reasoning=user_reasoning,
        ai_question="What made you confident this rejection would lead to a reversal?",
        ai_understanding="User is fading rejections at resistance in ranging markets"
    )
    
    collector.update_intuition_model(archetype, trade_context, outcome="pending")
    
    # Get style summary
    summary = collector.get_style_summary()
    print(f"\nStyle Summary:\n{json.dumps(summary, indent=2)}")
