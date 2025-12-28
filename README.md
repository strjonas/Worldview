Here is a flexible, professional `README.md` that frames your project as a serious intersection of Computer Science and Analytic Philosophy. It sets the groundwork for both the CLI and a future GUI.

---

# Coherence: The Worldview Consistency Engine

> *"Logic is not a body of doctrine, but a mirror-image of the world."* — Ludwig Wittgenstein, *Tractatus Logico-Philosophicus*

## 1. Project Overview

**Coherence** is a computational philosophy tool designed to formalize, analyze, and debug personal worldviews.

In everyday discourse, human beliefs are often ambiguous, compartmentalized, and filled with hidden contradictions. This project attempts to solve that by treating metaphysical and ethical systems as **Constraint Satisfaction Problems (CSPs)**.

By mapping philosophical propositions to boolean logic and using an SMT (Satisfiability Modulo Theories) solver, this tool allows users to:

1. **Formalize** vague intuitions into rigorous premises.
2. **Verify** the logical consistency of a belief system.
3. **Discover** hidden entailments (what you are *forced* to accept based on your premises).

## 2. The Philosophy

This project adopts a **Coherentist** approach to truth (inspired by W.V.O. Quine’s *Web of Belief*).

Instead of searching for a single, unprovable "root" axiom, we model reality as a network of interconnected beliefs. A worldview is considered "valid" if the graph of beliefs is free of internal contradictions.

The goal is not necessarily to find "The Truth," but to achieve **Reflective Equilibrium**—a state where one's specific principles (e.g., "Lying is wrong") and general theoretical constructions (e.g., "Utilitarianism") are perfectly aligned.

## 3. Core Mechanics

The system distinguishes between three types of logical inputs:

### A. The Ontology (Variables)

The atomic primitives of the system.

* *Examples:* `God_Exists`, `Free_Will`, `Objective_Morality`, `Consciousness_Is_Physical`.

### B. The Structural Axioms (Constraints)

The logical relationships that the user believes exist between concepts. These define the "physics" of the philosophical model.

* *Example:* `Implies(Materialism, Not(Afterlife))`
* *(Translation: If Materialism is true, an Afterlife is logically impossible.)*



### C. The Personal Premises (Assertions)

The specific values the user *wants* or *hopes* to hold true, even if they are unproven.

* *Example:* `Assert(Human_Life_Has_Worth == True)`

## 4. Technical Stack

* **Language:** Python 3.x
* **Engine:** [Z3 Theorem Prover](https://github.com/Z3Prover/z3) (Microsoft Research)
* Z3 is used to check satisfiability (`SAT`/`UNSAT`) and to generate valid models of reality based on the input constraints.



## 5. Usage Example

```python
from z3 import *

# 1. Define the Ontology
FreeWill = Bool('Free_Will')
Determinism = Bool('Determinism')
MoralResponsibility = Bool('Moral_Responsibility')

s = Solver()

# 2. Define Structural Axioms (The Logic)
# "Determinism means outcomes are fixed by prior causes, negating libertarian free will."
s.add(Implies(Determinism, Not(FreeWill)))

# "One cannot be morally responsible if one could not have acted otherwise."
s.add(Implies(Not(FreeWill), Not(MoralResponsibility)))

# 3. Define Personal Premises (The Beliefs)
# "I feel strongly that people are responsible for their actions."
s.add(MoralResponsibility == True)

# 4. Compute Consistency
if s.check() == sat:
    print("System Consistent. Resulting Worldview:")
    print(s.model())
else:
    print("Conflict Detected: You cannot hold these beliefs simultaneously.")

```

## 6. Roadmap

### Phase 1: The Logic Kernel (Current)

* Implementation of the Z3 solver wrapper.
* Library of common philosophical axioms (e.g., The Problem of Evil, The Cogito, Determinism).
* CLI for defining and testing constraint sets.

### Phase 2: The Socratic Mode

* An interactive CLI that questions the user.
* *System:* "You asserted X. However, this contradicts your earlier assertion of Y. Which one do you want to drop?"

### Phase 3: GUI & Visualization

* A visual interface (desktop) to toggle beliefs on/off via switches.
* Real-time feedback: Turning "God" off might automatically grey out "Objective Meaning" if the underlying logic links them.
* Visual graph of how premises rely on one another.

## 8. GUI Usage

- **Run:**

```bash
uv run ./gui.py
```

- **Controls:**
    - Variables: choose `Undecided`, `True`, or `False` for each belief.
    - Structural Axioms: toggle implications like `God → Afterlife`, `Materialism → ¬God`, etc.
    - Result: shows `CONSISTENT` with one possible model, or `INCOHERENT` with tracked constraints contributing to the contradiction (unsat core).

- **Example:**
    - Set `God exists = False`, `Materialism = True`, `Objective morality = True` and enable `Materialism → ¬Objective`.
    - The system should report `INCOHERENT` and list the conflicting assertions/axioms.

## 7. License

[MIT / Open Source]

---

*This tool is a mechanism for clarity, not dogma. It does not tell you what to believe; it tells you if your beliefs make sense together.*