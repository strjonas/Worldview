"""
Worldview Coherence Engine

Architecture: Fluent Builder Pattern

Purpose: To build a fully coherent, non-contradictory map of reality.

Features:
  1. Define beliefs and their logical implications in one place (Colocation).
  2. Check for logical consistency using Z3 SMT Solver.
  3. Discover hidden entailments (what you MUST believe based on your inputs).

Usage:
  - Define a belief: engine.belief("Name", "Description", val=True/False/None)
  - Add logic:       .implies(lambda v: ... Z3 logic using v.Name ...)
"""

from z3 import Solver, Bool, sat, unsat, Implies, And, Not, Or
from typing import Optional, Callable, List, Tuple

# ==========================================
#  CORE ARCHITECTURE 
# ==========================================

class Concept:
    def __init__(self, name: str, desc: str, val: Optional[bool] = None):
        self.name = name
        self.desc = desc
        self.val = val
        self.rules: List[Callable] = []

    def implies(self, logic_lambda: Callable):
        self.rules.append(logic_lambda)
        return self 
class Worldview:
    def __init__(self):
        self.concepts = {}
        self.global_rules: List[Tuple[str, Callable]] = []

    def belief(self, name: str, desc: str, val: Optional[bool] = None) -> Concept:
        if name in self.concepts:
            raise ValueError(f"Concept '{name}' already defined.")
        c = Concept(name, desc, val)
        self.concepts[name] = c
        return c

    def rule(self, name: str, logic_lambda: Callable):
        self.global_rules.append((name, logic_lambda))

    def analyze(self):
        s = Solver()
        class V: pass
        z3_vars = V()
        tracker_map = {} 

        # 1. Initialize Variables
        for name in self.concepts:
            setattr(z3_vars, name, Bool(name))

        # 2. Add User Values (Beliefs)
        for name, c in self.concepts.items():
            if c.val is not None:
                track_name = f"BELIEF_{name}"
                track_var = Bool(track_name)
                tracker_map[track_name] = f"Your belief that [{name}] is {c.val}"
                s.add(Implies(track_var, getattr(z3_vars, name) == c.val))

        # 3. Add Concept Rules
        for name, c in self.concepts.items():
            for i, logic in enumerate(c.rules):
                track_name = f"RULE_{name}_{i}"
                track_var = Bool(track_name)
                tracker_map[track_name] = f"Logic inside concept [{name}]"
                s.add(Implies(track_var, logic(z3_vars)))

        # 4. Add Global Rules
        for name, logic in self.global_rules:
            track_name = f"RULE_{name}"
            track_var = Bool(track_name)
            tracker_map[track_name] = f"Global Rule: {name}"
            s.add(Implies(track_var, logic(z3_vars)))

        # 5. Check Consistency
        assumptions = [Bool(k) for k in tracker_map.keys()]
        check = s.check(*assumptions)

        print("\n" + "="*40)
        print("      WORLDVIEW ANALYSIS REPORT      ")
        print("="*40)

        if check == unsat:
            print("\n❌ INCONSISTENT WORLDVIEW DETECTED")
            core = s.unsat_core()
            print("The conflict arises from this combination:")
            for c in core:
                name = str(c)
                print(f"  • {tracker_map.get(name, name)}")
            return None 
        else:
            print("\n✅ COHERENT WORLDVIEW")
            # Run the deeper checks
            self._discover_entailments(s, z3_vars, assumptions)
            self._find_weak_links(s, z3_vars, assumptions)

    def _explain_entailment(self, target_name, forced_val, assumptions):
        """
        Runs a mini-analysis to find the specific beliefs causing a force.
        """
        s = Solver()
        # Re-add all logic
        class V: pass
        z3_vars = V()
        tracker_map = {}
        
        # Setup vars
        for name in self.concepts:
            setattr(z3_vars, name, Bool(name))

        # Re-apply rules with tracking
        # (We duplicate some setup code here for isolation, or you could refactor)
        for name, c in self.concepts.items():
            if c.val is not None:
                t_name = f"BELIEF_{name}"
                tracker_map[t_name] = name
                s.add(Implies(Bool(t_name), getattr(z3_vars, name) == c.val))
            
            for i, logic in enumerate(c.rules):
                t_name = f"RULE_{name}_{i}"
                tracker_map[t_name] = f"Logic in {name}"
                s.add(Implies(Bool(t_name), logic(z3_vars)))
                
        for name, logic in self.global_rules:
            t_name = f"RULE_{name}"
            tracker_map[t_name] = f"Global: {name}"
            s.add(Implies(Bool(t_name), logic(z3_vars)))

        # Force the contradiction
        target_var = getattr(z3_vars, target_name)
        # If we want to know why X is TRUE, we assume X is FALSE and see what breaks
        test_val = not forced_val
        
        # Enable tracking variables
        active_assumptions = [Bool(k) for k in tracker_map.keys()]
        
        check = s.check(*(active_assumptions + [target_var == test_val]))
        
        if check == unsat:
            core = s.unsat_core()
            print(f"      ↳ Because of: ", end="")
            causes = []
            for c in core:
                c_str = str(c)
                if c_str in tracker_map:
                    # formatting cleaning
                    friendly = tracker_map[c_str]
                    if "BELIEF_" in c_str:
                        # Show the value that caused it
                        nm = friendly
                        val = self.concepts[nm].val
                        causes.append(f"{nm}={val}")
            print(", ".join(causes))

    def _discover_entailments(self, s, z3_vars, assumptions):
        print("\n🔍 DISCOVERED IMPLICATIONS (Hidden Entailments)")
        print("---------------------------------------------")
        
        undecided = [c for c in self.concepts.values() if c.val is None]
        found_any = False

        for c in undecided:
            z3_var = getattr(z3_vars, c.name)
            
            # Test if it MUST be True
            # We assume it is False, and see if that crashes the logic.
            if s.check(*(assumptions + [z3_var == False])) == unsat:
                print(f"👉 [{c.name}] is FORCED TRUE")
                self._explain_entailment(c.name, True, assumptions) # <--- CALL HERE
                found_any = True
            
            elif s.check(*(assumptions + [z3_var == True])) == unsat:
                print(f"👉 [{c.name}] is FORCED FALSE")
                self._explain_entailment(c.name, False, assumptions) # <--- CALL HERE
                found_any = True

        if not found_any:
            print("(No hidden implications found. Your worldview is open-ended.)")

    def _find_weak_links(self, s, z3_vars, assumptions):
        """
        Identify 'Load-Bearing' beliefs. 
        """
        print("\n🏗️  STRUCTURAL INTEGRITY CHECK")
        print("--------------------------------")
        
        user_beliefs = [c for c in self.concepts.values() if c.val is not None]
        load_bearing = []
        independent = []
        
        for c in user_beliefs:
            # Filter out THIS belief from assumptions
            belief_tracker_name = f"BELIEF_{c.name}"
            other_assumptions = [a for a in assumptions if str(a) != belief_tracker_name]
            
            # Assume the OPPOSITE
            opposite_val = not c.val
            opposite_assumption = getattr(z3_vars, c.name) == opposite_val
            
            # If (Rest of Rules) + (Opposite) is IMPOSSIBLE, the belief is structural.
            if s.check(*(other_assumptions + [opposite_assumption])) == unsat:
                 load_bearing.append(c)
            else:
                 independent.append(c)

        if load_bearing:
            print("\n🔒 LOAD-BEARING BELIEFS (The Pillars)")
            print("   (These are logically required by your other views)")
            for c in load_bearing:
                val_str = "TRUE" if c.val else "FALSE"
                print(f"   - {c.name: <20} [{val_str}]")
        
        if independent:
            print("\n⚪ INDEPENDENT BELIEFS (The Decoration)")
            print("   (You could change these without contradiction)")
            for c in independent:
                val_str = "TRUE" if c.val else "FALSE"
                print(f"   - {c.name: <20} [{val_str}]")

# ==========================================
#  DOMAIN MODULES
# ==========================================

def setup_standard_definitions(e: Worldview):
    """
    Common philosophical definitions. 
    Prevents 'accidental' contradictions by enforcing standard meanings.
    """
    # Materialism denies God and Souls
    e.belief("Materialism", "Reality is only matter/energy", val=False) \
        .implies(lambda v: Implies(v.Materialism, And(Not(v.God), Not(v.Soul))))

    # Naturalism denies Supernatural entities
    e.belief("Naturalism", "Nature is all there is", val=False) \
        .implies(lambda v: Implies(v.Naturalism, Not(v.God)))
    
    # Determinism vs Free Will definitions
    e.rule("Def_Libertarian", 
        lambda v: Implies(v.Libertarian_FW, And(v.Free_Will, Not(v.Determinism))))
    
    e.rule("Def_Compatibilist", 
        lambda v: Implies(v.Compatibilist_FW, And(v.Free_Will, v.Determinism)))


def setup_metaphysics_god(e: Worldview):
    """
    The Classical Theistic Model (Divine Simplicity).
    God is not composed of parts. His attributes are identical to His essence.
    """
    # 1. The Attributes (our human conceptual windows into the Divine)
    e.belief("Necessary_Being", "Uncaused cause (Kalam conclusion)", val=None)
    e.belief("Personal_Agent", "Intelligent Volition (Teleology conclusion)", val=None)
    e.belief("Moral_Absolute", "Locus of Goodness (Axiology conclusion)", val=None)

    # 2. The Primary Definition (God entails these traits)
    e.belief("God", "The Simple, Necessary, Personal, Good Reality", val=True) \
        .implies(lambda v: Implies(v.God, And(v.Necessary_Being, v.Personal_Agent, v.Moral_Absolute)))

    # 3. The 'Unity of Attributes' (Divine Simplicity Fix)
    # In a simple being, the attributes entail each other. 
    # If you have an eternal, uncaused Personal Agent, Classical Theism argues 
    # that agent must also be the Moral Absolute.
    e.rule("Divine_Simplicity", 
           lambda v: Implies(v.God, And(
               v.Necessary_Being == v.Personal_Agent,
               v.Personal_Agent == v.Moral_Absolute
           )))

    # 4. Natural Theology Bridges (Arguments leading to attributes)
    
    # Cosmological: Universe -> Necessary Being
    e.belief("Univ_Begins", "The universe has a finite past", val=True)
    e.belief("Univ_Caused", "The universe has an external cause", val=True)
    e.rule("Arg_Kalam", lambda v: Implies(And(v.Univ_Begins, v.Univ_Caused), v.Necessary_Being))

    # Teleological: Fine Tuning -> Agent
    e.belief("Fine_Tuning", "Cosmic constants are improbable", val=True)
    e.belief("Multiverse", "Infinite universes exist", val=False)
    e.rule("Arg_Teleological", 
           lambda v: Implies(v.Fine_Tuning, Or(v.Personal_Agent, v.Multiverse)))

    # Axiological: Morality -> Moral Absolute
    e.belief("Obj_Moral", "Objective moral facts exist", val=True)
    e.belief("Moral_Platonism", "Abstract moral objects exist w/o God", val=False)
    e.rule("Arg_Moral", 
           lambda v: Implies(v.Obj_Moral, Or(v.Moral_Absolute, v.Moral_Platonism)))


def setup_mind_agency(e: Worldview):
    e.belief("Soul", "Mind is distinct from body (Dualism)", val=True)
    e.belief("Free_Will", "Control required for moral responsibility", val=True) 
    e.belief("Determinism", "Events are necessitated", val=None) # Left open to see what logic forces

    # The user must choose a 'Camp' or let the logic decide
    e.belief("Compatibilism", "FW fits with Determinism", val=False)
    e.belief("Libertarian_FW", "FW requires indeterminism", val=None)
    e.belief("Compatibilist_FW", "FW compatible with Determinism", val=None)

    # Logical constraints
    e.rule("FW_Exclusion", lambda v: Not(And(v.Libertarian_FW, v.Compatibilist_FW)))
    
    # If not Compatibilism, then Determinism kills Free Will
    e.rule("Incompatibilism", 
           lambda v: Implies(Not(v.Compatibilism), Implies(v.Determinism, Not(v.Free_Will))))
    
    # If we have Free Will and reject Compatibilism, we MUST be Libertarian
    e.rule("Force_Libertarian", 
           lambda v: Implies(And(v.Free_Will, Not(v.Compatibilism)), v.Libertarian_FW))


def setup_origins(e: Worldview):
    e.belief("Evolution", "Common descent of life", val=True)
    e.belief("Nat_Evo", "Unguided naturalistic evolution", val=False)
    e.belief("Theo_Evo", "God-guided evolution", val=True)

    # Definitions
    e.rule("Def_Nat_Evo", lambda v: Implies(v.Nat_Evo, v.Evolution))
    e.rule("Def_Theo_Evo", lambda v: Implies(v.Theo_Evo, And(v.Evolution, v.God)))
    e.rule("Evo_Exclusion", lambda v: Not(And(v.Nat_Evo, v.Theo_Evo)))
    # naturalism / materialism deny God, so they deny Theo_Evo
    e.rule("Nat_Mat_Deny_TheoEvo", 
           lambda v: Implies(Or(v.Naturalism, v.Materialism), Not(v.Theo_Evo)))
    # naturalism favors Nat_Evo
    e.rule("Nat_Favors_NatEvo", 
           lambda v: Implies(v.Naturalism, v.Nat_Evo)) 

    # Add this to setup_origins
    e.belief("Special_Creation", "God created life directly", val=None) # probably not true, but could be, I don't deny it completely
    e.rule("Origin_Exclusion", lambda v: Not(And(v.Evolution, v.Special_Creation)))
    


def setup_poe(e: Worldview):
    """
    The Logical Problem of Evil (LPOE) and Defenses.
    """
    e.belief("Evil_Exists", "Suffering is real", val=True)
    
    # This is the "God Killer" concept. If this is True, God is False.
    e.belief("Gratuitous_Evil", "Evil that serves no greater good", val=None)

    # The Core Logic: A Perfect Being would prevent pointless evil.
    e.rule("LPOE_Core", lambda v: Implies(v.God, Not(v.Gratuitous_Evil)))

    # --- Defenses (Theodicies) ---
    # A defense attempts to show that Evil_Exists does NOT imply Gratuitous_Evil.
    
    e.belief("Theodicy_FreeWill", "Evil is a byproduct of significant freedom", val=True)
    e.belief("Theodicy_SoulBuild", "Evil is necessary for character growth", val=True)
    e.belief("Theodicy_Skeptical", "We lack the cognitive scope to judge gratuitousness", val=False)

    # Defense Logic: 
    # 1. Free Will Defense requires Libertarian Freedom
    e.rule("Req_Libertarian", lambda v: Implies(v.Theodicy_FreeWill, v.Libertarian_FW))

    # 2. If a Theodicy holds, then the evil we see is NOT gratuitous.
    # Note: This logic prevents the 'Gratuitous_Evil' variable from being True 
    # if any valid reason exists.
    e.rule("Defense_Mechanism", 
           lambda v: Implies(Or(v.Theodicy_FreeWill, v.Theodicy_SoulBuild, v.Theodicy_Skeptical), 
                             Not(v.Gratuitous_Evil)))

    # 3. Connection to Reality
    # If Evil exists, but it's NOT gratuitous (due to a theodicy), 
    # then the contradiction with God is avoided.
    # But if Evil Exists AND no Theodicy works, is it Gratuitous? 
    # That's the danger zone.
    e.rule("Evil_Nature", 
           lambda v: Implies(And(v.Evil_Exists, 
                                 Not(v.Theodicy_FreeWill), 
                                 Not(v.Theodicy_SoulBuild), 
                                 Not(v.Theodicy_Skeptical)), 
                             v.Gratuitous_Evil))


# ==========================================
#  MAIN EXECUTION
# ==========================================

if __name__ == "__main__":
    engine = Worldview()

    # Load Modules
    setup_standard_definitions(engine)
    setup_metaphysics_god(engine)
    setup_mind_agency(engine)
    setup_origins(engine)
    setup_poe(engine)

    # Run Analysis
    # engine.analyze() just checks coherency
    # engine.find_weak_links() checks coherency AND structural dependencies
    engine.analyze()