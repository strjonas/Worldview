"""
Philosophical Worldview Coherence Engine - MVP
==============================================

A hybrid reasoning system combining:
- Bayesian credence networks
- Logical constraints (necessities)
- Argumentation frameworks
- Coherence analysis

Author: Research Project
Version: 1.0 (MVP)
"""

import numpy as np
from typing import Dict, List, Set, Tuple, Optional, Callable
from dataclasses import dataclass, field
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
#  CORE DATA STRUCTURES
# ============================================================================

@dataclass
class Belief:
    """Represents a proposition with probabilistic and logical properties."""
    name: str
    description: str
    credence: float = 0.5  # Degree of belief [0, 1]
    is_observed: bool = False  # Fixed by observation
    is_necessary: bool = False  # Logically necessary
    dependencies: Dict[str, float] = field(default_factory=dict)  # parent -> strength
    
    def __hash__(self):
        return hash(self.name)


@dataclass
class Argument:
    """Represents an argument with premises, conclusion, and strength."""
    name: str
    premises: List[str]
    conclusion: str
    strength: float = 0.8  # Base strength [0, 1]
    description: str = ""
    attacks: List[str] = field(default_factory=list)
    attacked_by: List[str] = field(default_factory=list)


@dataclass
class Evidence:
    """Represents observational evidence supporting/opposing a belief."""
    target: str
    likelihood_ratio: float  # How much more likely if true vs false
    description: str = ""


# ============================================================================
#  BAYESIAN REASONING ENGINE
# ============================================================================

class BayesianLayer:
    """Handles probabilistic inference using simplified Bayesian networks."""
    
    def __init__(self):
        self.beliefs: Dict[str, Belief] = {}
        self.evidence: List[Evidence] = []
        
    def add_belief(self, belief: Belief):
        self.beliefs[belief.name] = belief
        
    def add_dependency(self, child: str, parent: str, strength: float):
        """Child's credence depends on parent with given strength."""
        if child in self.beliefs:
            self.beliefs[child].dependencies[parent] = strength
            
    def add_evidence(self, evidence: Evidence):
        self.evidence.append(evidence)
        
    def compute_credences(self, max_iterations: int = 50) -> Dict[str, float]:
        """Iteratively propagate credences until convergence."""
        credences = {name: b.credence for name, b in self.beliefs.items()}
        
        for iteration in range(max_iterations):
            old_credences = credences.copy()
            
            # Update each belief based on its dependencies
            for name, belief in self.beliefs.items():
                if belief.is_observed:
                    continue  # Don't update fixed beliefs
                
                if belief.is_necessary:
                    credences[name] = 1.0
                    continue
                    
                # Base credence
                new_credence = belief.credence
                
                # Apply dependencies (simplified noisy-OR)
                for parent, strength in belief.dependencies.items():
                    if parent in credences:
                        parent_cred = credences[parent]
                        # Contribution: parent's credence scaled by dependency strength
                        contribution = parent_cred * strength
                        # Combine using noisy-OR: P(C) = 1 - (1-base)(1-contrib)
                        new_credence = 1 - (1 - new_credence) * (1 - contribution)
                
                credences[name] = np.clip(new_credence, 0, 1)
            
            # Apply evidence using Bayes' theorem (simplified)
            for ev in self.evidence:
                if ev.target in credences:
                    prior = credences[ev.target]
                    # Bayes update: P(H|E) ∝ P(E|H) * P(H)
                    # Using likelihood ratio: LR = P(E|H) / P(E|¬H)
                    posterior = (prior * ev.likelihood_ratio) / \
                               (prior * ev.likelihood_ratio + (1 - prior))
                    credences[ev.target] = np.clip(posterior, 0, 1)
            
            # Check convergence
            max_change = max(abs(credences[k] - old_credences[k]) 
                           for k in credences)
            if max_change < 0.001:
                break
                
        return credences


# ============================================================================
#  ARGUMENTATION ENGINE
# ============================================================================

class ArgumentationLayer:
    """Handles argument attack/support relationships."""
    
    def __init__(self):
        self.arguments: Dict[str, Argument] = {}
        
    def add_argument(self, argument: Argument):
        self.arguments[argument.name] = argument
        
    def add_attack(self, attacker: str, target: str):
        """Argument 'attacker' defeats argument 'target'."""
        if attacker in self.arguments and target in self.arguments:
            self.arguments[attacker].attacks.append(target)
            self.arguments[target].attacked_by.append(attacker)
    
    def compute_argument_strength(self, credences: Dict[str, float]) -> Dict[str, float]:
        """Compute effective strength of arguments based on credences and attacks."""
        strengths = {name: arg.strength for name, arg in self.arguments.items()}
        
        # Iterative refinement
        for _ in range(20):
            new_strengths = {}
            
            for name, arg in self.arguments.items():
                # Base strength from premises
                premise_support = 1.0
                for premise in arg.premises:
                    if premise in credences:
                        premise_support *= credences[premise]
                
                base_strength = arg.strength * premise_support
                
                # Reduce strength based on attackers
                attack_weight = sum(strengths.get(att, 0) for att in arg.attacked_by)
                
                # Combined strength: base reduced by attacks
                effective_strength = base_strength / (1 + attack_weight)
                new_strengths[name] = np.clip(effective_strength, 0, 1)
            
            strengths = new_strengths
        
        return strengths
    
    def get_accepted_arguments(self, strengths: Dict[str, float], 
                               threshold: float = 0.5) -> Set[str]:
        """Return arguments that exceed acceptance threshold."""
        return {name for name, strength in strengths.items() if strength >= threshold}


# ============================================================================
#  LOGICAL CONSTRAINT CHECKER
# ============================================================================

class LogicalLayer:
    """Handles hard logical constraints (necessities, impossibilities)."""
    
    def __init__(self):
        self.constraints: List[Tuple[str, Callable[[Dict[str, float]], bool]]] = []
        
    def add_constraint(self, name: str, constraint: Callable[[Dict[str, float]], bool]):
        """Add a logical constraint that must be satisfied."""
        self.constraints.append((name, constraint))
    
    def check_consistency(self, credences: Dict[str, float], 
                         threshold: float = 0.7) -> List[str]:
        """Check if credences violate any logical constraints."""
        violations = []
        
        # Convert credences to boolean assignments (above threshold = True)
        assignments = {k: v > threshold for k, v in credences.items()}
        
        for name, constraint in self.constraints:
            try:
                if not constraint(assignments):
                    violations.append(name)
            except KeyError:
                # Missing variable in constraint - skip
                pass
        
        return violations


# ============================================================================
#  INTEGRATED WORLDVIEW ENGINE
# ============================================================================

class WorldviewEngine:
    """Main interface for building and analyzing worldviews."""
    
    def __init__(self):
        self.bayesian = BayesianLayer()
        self.argumentation = ArgumentationLayer()
        self.logical = LogicalLayer()
        self._beliefs_defined: Set[str] = set()
        
    # -------- Fluent API for Building Worldviews --------
    
    def belief(self, name: str, description: str = "", 
               credence: float = 0.5, observed: bool = False) -> 'WorldviewEngine':
        """Define a belief with initial credence."""
        if name in self._beliefs_defined:
            raise ValueError(f"Belief '{name}' already defined")
        
        belief = Belief(name, description, credence, is_observed=observed)
        self.bayesian.add_belief(belief)
        self._beliefs_defined.add(name)
        return self
    
    def depends_on(self, child: str, parent: str, strength: float = 0.7) -> 'WorldviewEngine':
        """Child belief depends on parent with given strength."""
        self.bayesian.add_dependency(child, parent, strength)
        return self
    
    def evidence_for(self, target: str, likelihood_ratio: float, 
                     description: str = "") -> 'WorldviewEngine':
        """Add evidence supporting/opposing a belief."""
        ev = Evidence(target, likelihood_ratio, description)
        self.bayesian.add_evidence(ev)
        return self
    
    def argument(self, name: str, premises: List[str], conclusion: str,
                strength: float = 0.8, description: str = "") -> 'WorldviewEngine':
        """Define an argument."""
        arg = Argument(name, premises, conclusion, strength, description)
        self.argumentation.add_argument(arg)
        return self
    
    def attack(self, attacker: str, target: str) -> 'WorldviewEngine':
        """Argument 'attacker' defeats argument 'target'."""
        self.argumentation.add_attack(attacker, target)
        return self
    
    def must_hold(self, name: str, 
                  constraint: Callable[[Dict[str, bool]], bool]) -> 'WorldviewEngine':
        """Add a logical constraint that must be satisfied."""
        self.logical.add_constraint(name, constraint)
        return self
    
    def necessary(self, belief_name: str) -> 'WorldviewEngine':
        """Mark a belief as logically necessary (credence = 1.0)."""
        if belief_name in self.bayesian.beliefs:
            self.bayesian.beliefs[belief_name].is_necessary = True
        return self
    
    # -------- Analysis and Output --------
    
    def analyze(self, verbose: bool = True) -> Dict:
        """Run full coherence analysis and return results."""
        
        # Step 1: Compute credences
        credences = self.bayesian.compute_credences()
        
        # Step 2: Check logical consistency
        violations = self.logical.check_consistency(credences)
        
        # Step 3: Compute argument strengths
        arg_strengths = self.argumentation.compute_argument_strength(credences)
        accepted_args = self.argumentation.get_accepted_arguments(arg_strengths)
        
        # Step 4: Compute coherence metrics
        coherence_score = self._compute_coherence(credences, violations)
        
        # Package results
        results = {
            'credences': credences,
            'violations': violations,
            'argument_strengths': arg_strengths,
            'accepted_arguments': accepted_args,
            'coherence_score': coherence_score,
            'is_consistent': len(violations) == 0
        }
        
        if verbose:
            self._print_analysis(results)
        
        return results
    
    def _compute_coherence(self, credences: Dict[str, float], 
                          violations: List[str]) -> float:
        """Compute overall coherence score [0, 1]."""
        if not credences:
            return 0.0
        
        # Penalty for logical violations
        violation_penalty = len(violations) * 0.2
        
        # Reward for decisive beliefs (close to 0 or 1)
        decisiveness = np.mean([min(c, 1-c) for c in credences.values()])
        decisiveness_score = 1 - 2 * decisiveness  # High when beliefs are extreme
        
        # Combine
        coherence = max(0, 1 - violation_penalty) * (0.5 + 0.5 * decisiveness_score)
        return coherence
    
    def _print_analysis(self, results: Dict):
        """Print formatted analysis results."""
        print("\n" + "="*70)
        print("           WORLDVIEW COHERENCE ANALYSIS")
        print("="*70)
        
        # Overall Status
        status = "✅ COHERENT" if results['is_consistent'] else "❌ INCOHERENT"
        print(f"\nStatus: {status}")
        print(f"Coherence Score: {results['coherence_score']:.2%}")
        
        # Logical Violations
        if results['violations']:
            print(f"\n⚠️  LOGICAL VIOLATIONS ({len(results['violations'])})")
            print("-" * 70)
            for v in results['violations']:
                print(f"  • {v}")
        
        # Credences
        print(f"\n📊 BELIEF CREDENCES")
        print("-" * 70)
        sorted_beliefs = sorted(results['credences'].items(), 
                               key=lambda x: abs(x[1] - 0.5), 
                               reverse=True)
        
        for name, credence in sorted_beliefs:
            bar = self._credence_bar(credence)
            certainty = "CERTAIN" if credence > 0.95 else \
                       "VERY LIKELY" if credence > 0.8 else \
                       "LIKELY" if credence > 0.6 else \
                       "UNCERTAIN" if credence > 0.4 else \
                       "UNLIKELY" if credence > 0.2 else \
                       "VERY UNLIKELY"
            print(f"  {name:.<40} {credence:>5.1%}  {bar}  [{certainty}]")
        
        # Arguments
        if results['argument_strengths']:
            print(f"\n⚔️  ARGUMENT EVALUATION")
            print("-" * 70)
            for name, strength in sorted(results['argument_strengths'].items(),
                                        key=lambda x: x[1], reverse=True):
                status = "✓ ACCEPTED" if name in results['accepted_arguments'] else "✗ REJECTED"
                bar = self._credence_bar(strength)
                print(f"  {name:.<35} {strength:>5.1%}  {bar}  {status}")
        
        # Recommendations
        print(f"\n💡 INSIGHTS")
        print("-" * 70)
        self._print_insights(results)
        
        print("\n" + "="*70 + "\n")
    
    def _credence_bar(self, value: float, width: int = 10) -> str:
        """Visual bar for credence value."""
        filled = int(value * width)
        return "█" * filled + "░" * (width - filled)
    
    def _print_insights(self, results: Dict):
        """Generate and print actionable insights."""
        credences = results['credences']
        
        # Find highly uncertain beliefs
        uncertain = [(k, v) for k, v in credences.items() 
                    if 0.4 < v < 0.6]
        if uncertain:
            print(f"  • {len(uncertain)} beliefs are highly uncertain (40-60%)")
            print(f"    Consider seeking more evidence for: {', '.join([k for k,v in uncertain[:3]])}")
        
        # Find weak arguments
        weak_args = [(k, v) for k, v in results['argument_strengths'].items()
                    if v < 0.5]
        if weak_args:
            print(f"  • {len(weak_args)} arguments are weak")
            print(f"    Review premises or consider counterarguments")
        
        # Find tension points
        if results['violations']:
            print(f"  • Your worldview contains logical tensions")
            print(f"    Consider revising beliefs involved in violations")
        
        # Find decisive beliefs
        decisive = [(k, v) for k, v in credences.items() 
                   if v > 0.9 or v < 0.1]
        if decisive:
            print(f"  • {len(decisive)} beliefs are highly decisive")
            print(f"    These form the stable core of your worldview")


# ============================================================================
#  EXAMPLE USAGE: CLASSICAL THEISM vs NATURALISM
# ============================================================================

def example_theism_naturalism():
    """Demonstrate the engine with a real philosophical debate."""
    
    engine = WorldviewEngine()
    
    # -------- Metaphysical Foundations --------
    
    engine.belief("God", "A necessary, personal, morally perfect being exists", 
                 credence=0.6)
    engine.belief("Naturalism", "Nature is all that exists (no supernatural)", 
                 credence=0.3)
    engine.belief("Materialism", "Only matter/energy exists", 
                 credence=0.25)
    
    # Naturalism entails no God
    engine.must_hold("Naturalism_excludes_God",
                    lambda b: not (b.get("Naturalism", False) and b.get("God", False)))
    
    # -------- Cosmological Evidence --------
    
    engine.belief("Universe_Began", "Universe has a finite past", 
                 credence=0.9, observed=True)
    engine.belief("Causation_Principle", "Everything that begins has a cause",
                 credence=0.85, observed=True)
    engine.belief("First_Cause", "There exists an uncaused first cause",
                 credence=0.5)
    
    # Kalam Argument
    engine.argument("Kalam", 
                   ["Universe_Began", "Causation_Principle"],
                   "First_Cause",
                   strength=0.85,
                   description="Classical cosmological argument")
    
    engine.depends_on("God", "First_Cause", strength=0.75)
    
    # -------- Teleological Evidence --------
    
    engine.belief("Fine_Tuning", "Cosmic constants are improbably life-permitting",
                 credence=0.9, observed=True)
    engine.belief("Design", "Universe shows evidence of intentional design",
                 credence=0.5)
    engine.belief("Multiverse", "Infinite universes exist",
                 credence=0.2)
    
    # Fine-tuning is strong evidence for design
    engine.evidence_for("Design", likelihood_ratio=100,
                       description="Fine-tuning strongly suggests design")
    
    # Design argument
    engine.argument("Teleological",
                   ["Fine_Tuning"],
                   "Design",
                   strength=0.8,
                   description="Argument from fine-tuning")
    
    engine.depends_on("God", "Design", strength=0.7)
    
    # Multiverse attack: alternative explanation for fine-tuning
    engine.argument("Multiverse_Explanation",
                   ["Multiverse"],
                   "Design",  # Actually argues AGAINST design
                   strength=-0.6,
                   description="Multiverse explains fine-tuning without design")
    engine.attack("Multiverse_Explanation", "Teleological")
    
    # -------- Moral Evidence --------
    
    engine.belief("Objective_Morality", "Objective moral facts exist",
                 credence=0.8, observed=True)
    engine.belief("Moral_Foundation", "Morality grounded in divine nature",
                 credence=0.5)
    
    engine.argument("Moral_Argument",
                   ["Objective_Morality"],
                   "Moral_Foundation",
                   strength=0.7,
                   description="Moral argument for God")
    
    engine.depends_on("God", "Moral_Foundation", strength=0.65)
    
    # -------- Problem of Evil --------
    
    engine.belief("Evil_Exists", "Suffering and evil are real",
                 credence=1.0, observed=True)
    engine.belief("Gratuitous_Evil", "Some evil serves no greater good",
                 credence=0.4)
    engine.belief("Free_Will_Defense", "Evil results from libertarian free will",
                 credence=0.7)
    
    # Problem of Evil argument
    engine.argument("Problem_of_Evil",
                   ["Evil_Exists", "Gratuitous_Evil"],
                   "God",  # Argues AGAINST God
                   strength=-0.75,
                   description="Logical problem of evil")
    
    # Free Will Defense attacks Problem of Evil
    engine.argument("FW_Theodicy",
                   ["Free_Will_Defense"],
                   "Gratuitous_Evil",  # Argues against gratuitous evil
                   strength=-0.7,
                   description="Free will theodicy")
    engine.attack("FW_Theodicy", "Problem_of_Evil")
    
    # -------- Run Analysis --------
    
    print("\n🔍 Analyzing Classical Theism vs Naturalism Worldview...")
    results = engine.analyze(verbose=True)
    
    return engine, results


# ============================================================================
#  MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║         Philosophical Worldview Coherence Engine - MVP           ║
    ║                                                                  ║
    ║  A hybrid reasoning system for analyzing belief coherence        ║
    ║  combining Bayesian inference, argumentation, and logic          ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    engine, results = example_theism_naturalism()
    
    # Additional custom analysis
    print("\n📈 CUSTOM ANALYSIS")
    print("="*70)
    print(f"Final credence in God: {results['credences']['God']:.1%}")
    print(f"Final credence in Naturalism: {results['credences']['Naturalism']:.1%}")
    print(f"\nThe worldview is {'coherent' if results['is_consistent'] else 'incoherent'}.")
    print(f"Overall coherence: {results['coherence_score']:.1%}")
    
    # Save results (optional)
    # import json
    # with open('worldview_analysis.json', 'w') as f:
    #     json.dump({k: str(v) for k, v in results.items()}, f, indent=2)