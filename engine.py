# engine.py
from z3 import Solver, Bool, sat, unsat, Implies, And, Not, Or
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import philosophy

@dataclass
class AnalysisResult:
    """
    Data Transfer Object containing the result of a coherence check.
    """
    is_consistent: bool
    # If Consistent:
    entailments: Dict[str, bool] = field(default_factory=dict)         # e.g. {"God_Exists": False}
    entailment_reasons: Dict[str, List[str]] = field(default_factory=dict) # e.g. {"God_Exists": ["Materialism", "ax_naturalism"]}
    # If Inconsistent:
    conflict_core: List[str] = field(default_factory=list)             # e.g. ["assert_God_True", "assert_Mat_True", "ax_naturalism"]

class WorldviewEngine:
    def __init__(self):
        # 1. Initialize Z3 variables for every definition in philosophy.py
        self.z3_vars = {v.id: Bool(v.id) for v in philosophy.VARIABLES}
        
        # 2. Map rules for easy lookup by ID
        all_rules = philosophy.AXIOMS + philosophy.ARGUMENTS
        self.rules_map = {r.id: r for r in all_rules}

    def analyze(self, user_beliefs: Dict[str, str], active_rule_ids: List[str]) -> AnalysisResult:
        """
        Main logic function.
        user_beliefs: Dict mapping Variable ID -> "True", "False", or "Undecided"
        active_rule_ids: List of Rule IDs that are currently enabled
        """
        s = Solver()

        # 1. Assert User Assertions (Tracked)
        # We track them so Z3 can tell us WHICH belief caused a crash (unsat core)
        for var_id, state in user_beliefs.items():
            if state == "True":
                s.assert_and_track(self.z3_vars[var_id] == True, f"assert_{var_id}_True")
            elif state == "False":
                s.assert_and_track(self.z3_vars[var_id] == False, f"assert_{var_id}_False")

        # 2. Assert Enabled Rules (Tracked)
        for rule_id in active_rule_ids:
            if rule_id in self.rules_map:
                rule = self.rules_map[rule_id]
                try:
                    # Execute the lambda logic defined in philosophy.py
                    logic_expr = rule.logic(self.z3_vars)
                    s.assert_and_track(logic_expr, rule.id)
                except Exception as e:
                    print(f"Warning: Rule {rule_id} failed to build: {e}")

        # 3. Check Consistency
        check_result = s.check()

        if check_result == unsat:
            # --- INCONSISTENT ---
            core = [str(c) for c in s.unsat_core()]
            return AnalysisResult(is_consistent=False, conflict_core=core)
        
        else:
            # --- CONSISTENT (Check Entailments) ---
            entailments = {}
            reasons = {}

            # We only need to check variables that the user hasn't already decided
            undecided_vars = [vid for vid, state in user_beliefs.items() if state == "Undecided"]

            for var_id in undecided_vars:
                z3_var = self.z3_vars[var_id]

                # TEST 1: Must it be TRUE? 
                # (We assume it's False; if that breaks the model, it MUST be True)
                if s.check(z3_var == False) == unsat:
                    entailments[var_id] = True
                    reasons[var_id] = [str(c) for c in s.unsat_core()]
                
                # TEST 2: Must it be FALSE?
                # (We assume it's True; if that breaks the model, it MUST be False)
                elif s.check(z3_var == True) == unsat:
                    entailments[var_id] = False
                    reasons[var_id] = [str(c) for c in s.unsat_core()]

            return AnalysisResult(
                is_consistent=True, 
                entailments=entailments, 
                entailment_reasons=reasons
            )