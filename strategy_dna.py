"""Strategy DNA module - encodes strategies as mutable genes for evolution."""
import json
import random
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
import hashlib

from config import ACTIVE_STRATEGIES_DIR, ARCHIVED_STRATEGIES_DIR, EXPERIMENTAL_STRATEGIES_DIR


class StrategyDNA:
    """Represents a strategy as mutable DNA that can evolve."""
    
    def __init__(
        self,
        name: str,
        entry_genes: Dict,
        exit_genes: Dict,
        risk_genes: Dict,
        personality: str = "balanced",
        generation: int = 1,
        parent_ids: List[str] = None
    ):
        self.name = name
        self.entry_genes = entry_genes  # Entry logic parameters
        self.exit_genes = exit_genes    # Exit logic parameters
        self.risk_genes = risk_genes    # Risk management parameters
        self.personality = personality  # aggressive, patient, opportunistic, balanced
        self.generation = generation
        self.parent_ids = parent_ids or []
        self.id = self._generate_id()
        self.created_at = datetime.now().isoformat()
        self.performance_metrics = {}
        self.status = "experimental"  # experimental, incubating, active, archived
        
    def _generate_id(self) -> str:
        """Generate unique ID for this strategy."""
        content = f"{self.name}{self.entry_genes}{self.exit_genes}{self.created_at}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def to_dict(self) -> Dict:
        """Convert strategy DNA to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "entry_genes": self.entry_genes,
            "exit_genes": self.exit_genes,
            "risk_genes": self.risk_genes,
            "personality": self.personality,
            "generation": self.generation,
            "parent_ids": self.parent_ids,
            "created_at": self.created_at,
            "performance_metrics": self.performance_metrics,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "StrategyDNA":
        """Create StrategyDNA from dictionary."""
        strategy = cls(
            name=data["name"],
            entry_genes=data["entry_genes"],
            exit_genes=data["exit_genes"],
            risk_genes=data["risk_genes"],
            personality=data.get("personality", "balanced"),
            generation=data.get("generation", 1),
            parent_ids=data.get("parent_ids", [])
        )
        strategy.id = data["id"]
        strategy.created_at = data.get("created_at", datetime.now().isoformat())
        strategy.performance_metrics = data.get("performance_metrics", {})
        strategy.status = data.get("status", "experimental")
        return strategy
    
    def mutate(self, mutation_rate: float = 0.1) -> "StrategyDNA":
        """
        Create a mutated version of this strategy.
        
        Args:
            mutation_rate: Probability of each gene mutating
            
        Returns:
            New mutated StrategyDNA
        """
        new_entry = self._mutate_genes(self.entry_genes.copy(), mutation_rate)
        new_exit = self._mutate_genes(self.exit_genes.copy(), mutation_rate)
        new_risk = self._mutate_genes(self.risk_genes.copy(), mutation_rate)
        
        # Occasionally change personality
        new_personality = self.personality
        if random.random() < mutation_rate:
            personalities = ["aggressive", "patient", "opportunistic", "balanced"]
            new_personality = random.choice([p for p in personalities if p != self.personality])
        
        child = StrategyDNA(
            name=f"{self.name}_mutated",
            entry_genes=new_entry,
            exit_genes=new_exit,
            risk_genes=new_risk,
            personality=new_personality,
            generation=self.generation + 1,
            parent_ids=[self.id]
        )
        
        return child
    
    def _mutate_genes(self, genes: Dict, mutation_rate: float) -> Dict:
        """Mutate a gene dictionary."""
        for key, value in genes.items():
            if random.random() < mutation_rate:
                if isinstance(value, (int, float)):
                    # Mutate numeric values by ±20%
                    mutation_factor = 1 + (random.random() - 0.5) * 0.4
                    genes[key] = value * mutation_factor
                    # Round if it was an int
                    if isinstance(value, int):
                        genes[key] = int(genes[key])
                elif isinstance(value, bool):
                    genes[key] = not value
                elif isinstance(value, list) and len(value) > 0:
                    # Mutate list by changing one element
                    idx = random.randint(0, len(value) - 1)
                    if isinstance(value[idx], (int, float)):
                        genes[key][idx] = value[idx] * (1 + (random.random() - 0.5) * 0.4)
        return genes
    
    def crossover(self, other: "StrategyDNA") -> "StrategyDNA":
        """
        Create a child strategy by crossing over with another strategy.
        
        Args:
            other: Another StrategyDNA to crossover with
            
        Returns:
            New StrategyDNA combining traits from both parents
        """
        # Combine entry genes (take from either parent)
        new_entry = {}
        for key in set(list(self.entry_genes.keys()) + list(other.entry_genes.keys())):
            new_entry[key] = random.choice([
                self.entry_genes.get(key),
                other.entry_genes.get(key)
            ])
        
        # Combine exit genes
        new_exit = {}
        for key in set(list(self.exit_genes.keys()) + list(other.exit_genes.keys())):
            new_exit[key] = random.choice([
                self.exit_genes.get(key),
                other.exit_genes.get(key)
            ])
        
        # Combine risk genes (average numeric values)
        new_risk = {}
        for key in set(list(self.risk_genes.keys()) + list(other.risk_genes.keys())):
            val1 = self.risk_genes.get(key, 0)
            val2 = other.risk_genes.get(key, 0)
            if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
                new_risk[key] = (val1 + val2) / 2
            else:
                new_risk[key] = random.choice([val1, val2])
        
        # Inherit personality from better performing parent (or random)
        new_personality = random.choice([self.personality, other.personality])
        
        child = StrategyDNA(
            name=f"{self.name}_x_{other.name}",
            entry_genes=new_entry,
            exit_genes=new_exit,
            risk_genes=new_risk,
            personality=new_personality,
            generation=max(self.generation, other.generation) + 1,
            parent_ids=[self.id, other.id]
        )
        
        return child
    
    def save(self, directory: Optional[Path] = None):
        """Save strategy DNA to file."""
        if directory is None:
            if self.status == "active":
                directory = ACTIVE_STRATEGIES_DIR
            elif self.status == "archived":
                directory = ARCHIVED_STRATEGIES_DIR
            else:
                directory = EXPERIMENTAL_STRATEGIES_DIR
        
        filename = f"{self.id}_{self.name}.json"
        filepath = directory / filename
        
        with open(filepath, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
        
        return filepath
    
    @classmethod
    def load(cls, filepath: Path) -> "StrategyDNA":
        """Load strategy DNA from file."""
        with open(filepath, "r") as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    def update_performance(self, metrics: Dict):
        """Update performance metrics."""
        self.performance_metrics.update(metrics)
    
    def get_fitness_score(self) -> float:
        """Calculate fitness score based on performance metrics."""
        if not self.performance_metrics:
            return 0.0
        
        # Simple fitness calculation
        # In production, this would be more sophisticated
        win_rate = self.performance_metrics.get("win_rate", 0)
        profit_factor = self.performance_metrics.get("profit_factor", 1.0)
        sharpe_ratio = self.performance_metrics.get("sharpe_ratio", 0)
        
        # Weighted fitness score
        fitness = (win_rate * 0.3 + min(profit_factor / 2, 1.0) * 0.4 + min(sharpe_ratio / 2, 1.0) * 0.3)
        
        return fitness


class StrategyEvolver:
    """Manages strategy evolution through genetic algorithms."""
    
    def __init__(self):
        self.population: List[StrategyDNA] = []
        
    def evolve_generation(
        self,
        strategies: List[StrategyDNA],
        top_n: int = 3,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.5
    ) -> List[StrategyDNA]:
        """
        Evolve a new generation of strategies.
        
        Args:
            strategies: Current generation of strategies
            top_n: Number of top performers to keep
            mutation_rate: Probability of mutation
            crossover_rate: Probability of crossover vs mutation
            
        Returns:
            New generation of strategies
        """
        # Sort by fitness
        strategies_with_fitness = [(s, s.get_fitness_score()) for s in strategies]
        strategies_with_fitness.sort(key=lambda x: x[1], reverse=True)
        
        new_generation = []
        
        # Keep top performers
        top_strategies = [s for s, _ in strategies_with_fitness[:top_n]]
        new_generation.extend(top_strategies)
        
        # Generate offspring
        while len(new_generation) < len(strategies):
            if random.random() < crossover_rate and len(top_strategies) >= 2:
                # Crossover two top strategies
                parent1, parent2 = random.sample(top_strategies, 2)
                child = parent1.crossover(parent2)
                new_generation.append(child)
            else:
                # Mutate a top strategy
                parent = random.choice(top_strategies)
                child = parent.mutate(mutation_rate)
                new_generation.append(child)
        
        return new_generation
    
    def archive_strategy(self, strategy: StrategyDNA, reason: str = "underperformance"):
        """Archive a strategy."""
        strategy.status = "archived"
        strategy.performance_metrics["archived_reason"] = reason
        strategy.performance_metrics["archived_at"] = datetime.now().isoformat()
        strategy.save(ARCHIVED_STRATEGIES_DIR)
        print(f"Archived strategy {strategy.name}: {reason}")


if __name__ == "__main__":
    # Example usage
    # Create initial strategies
    strategy1 = StrategyDNA(
        name="EMA_Crossover",
        entry_genes={"fast_ema": 10, "slow_ema": 20, "volume_threshold": 1.2},
        exit_genes={"take_profit_pct": 2.0, "stop_loss_pct": 1.0, "trail_stop": True},
        risk_genes={"position_size": 0.02, "max_drawdown": 0.1},
        personality="aggressive"
    )
    
    strategy2 = StrategyDNA(
        name="Support_Bounce",
        entry_genes={"support_lookback": 20, "bounce_threshold": 0.5, "rsi_oversold": 30},
        exit_genes={"take_profit_pct": 1.5, "stop_loss_pct": 0.8, "trail_stop": False},
        risk_genes={"position_size": 0.015, "max_drawdown": 0.08},
        personality="patient"
    )
    
    # Simulate performance
    strategy1.update_performance({
        "win_rate": 0.55,
        "profit_factor": 1.8,
        "sharpe_ratio": 1.2
    })
    
    strategy2.update_performance({
        "win_rate": 0.60,
        "profit_factor": 2.1,
        "sharpe_ratio": 1.5
    })
    
    print(f"Strategy 1 fitness: {strategy1.get_fitness_score():.3f}")
    print(f"Strategy 2 fitness: {strategy2.get_fitness_score():.3f}")
    
    # Evolve
    evolver = StrategyEvolver()
    new_generation = evolver.evolve_generation([strategy1, strategy2], top_n=2)
    
    print(f"\nEvolved {len(new_generation)} strategies")
    for s in new_generation:
        print(f"  - {s.name} (gen {s.generation}, parents: {s.parent_ids})")
