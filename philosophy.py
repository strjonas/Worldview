# philosophy.py
from dataclasses import dataclass
from typing import Callable, Any, List,    Optional
from z3 import Implies, And, Not, Or, Xor

@dataclass
class Variable:
    id: str
    label: str
    category: str
    emoji: str
    description: str
    url: str
    group: Optional[str] = None  # For grouping related variables

@dataclass
class Rule:
    id: str
    label: str
    logic: Callable[[Any], Any]
    description: str
    url: str
    is_axiom: bool  # True = Definition/Structural, False = Debatable Argument

# ==========================================
# 1. ONTOLOGY (The Variables)
# ==========================================
VARIABLES: List[Variable] = [
    # --- METAPHYSICS ---
    Variable("Materialism", "Materialism (Naturalism)", "Metaphysics", "⚛️", 
             "Reality consists solely of physical matter and energy; implies no supernatural realm.", 
             "https://plato.stanford.edu/entries/physicalism/"),
    Variable("Determinism", "Causal Determinism", "Metaphysics", "⚙️", 
             "Every event is necessitated by antecedent events and laws of nature.", 
             "https://plato.stanford.edu/entries/determinism-causal/"),
    Variable("Universe_Had_Beginning", "Temporal Finitude", "Metaphysics", "⏳", 
             "The universe has a finite past; it did not exist eternally.", 
             "https://plato.stanford.edu/entries/cosmology-theology/"),
    Variable("Universe_Has_Cause", "Principle of Causality", "Metaphysics", "💥", 
             "The universe was caused to exist by something external to itself.", 
             "https://plato.stanford.edu/entries/cosmological-argument/"),
    
    # --- PHILOSOPHY OF MIND ---
    Variable("Soul_Exists", "Substance Dualism", "Mind", "👻", 
             "The mind is a non-physical substance distinct from the body.", 
             "https://plato.stanford.edu/entries/dualism/"),
    Variable("Consciousness_Is_Primary", "Idealism", "Mind", "🧠", 
             "Reality is fundamentally mental/conscious, not material.", 
             "https://plato.stanford.edu/entries/idealism/"),

    Variable("Compatibilism", "Compatibilism", "Mind", "🔗", 
             "Free will is logically consistent with Causal Determinism.", 
             "https://plato.stanford.edu/entries/compatibilism/"),

    # --- PHILOSOPHY OF RELIGION ---
    Variable("God_Exists", "Classical Theism", "Religion", "👑", 
             "There exists a Creator who is Omnipotent, Omniscient, and Omnibenevolent.", 
             "https://plato.stanford.edu/entries/god-ultimates/"),
    Variable("God_Revealed", "Divine Revelation", "Religion", "📜", 
             "God has communicated directly with humanity (scripture, miracles, experience).", 
             "https://plato.stanford.edu/entries/divine-hiddenness/"),
    Variable("Evil_Exists", "Reality of Evil", "Religion", "💔", 
             "Gratuitous suffering or genuine moral evil exists in the world.", 
             "https://plato.stanford.edu/entries/evil/"),
    Variable("Universe_Permits_Life", "Fine-Tuning", "Religion", "🔭", 
             "Fundamental physical constants fall within the narrow range necessary for life.", 
             "https://plato.stanford.edu/entries/fine-tuning/"),

    # --- ETHICS ---
    Variable("Objective_Morality", "Moral Realism", "Ethics", "⚖️", 
             "Moral facts (good/evil) exist independently of human opinion or culture.", 
             "https://plato.stanford.edu/entries/moral-realism/"),
    Variable("Moral_Naturalism", "Moral Naturalism", "Ethics", "🌿", 
             "Moral facts exist, but they are reducible to natural facts (e.g., well-being).", 
             "https://plato.stanford.edu/entries/naturalism-moral/"),
    Variable("Human_Life_Has_Worth", "Intrinsic Human Worth", "Ethics", "💎", 
             "Human beings possess inherent value, regardless of utility.", 
             "https://iep.utm.edu/nihilism/"),


    Variable("Evolution", "General Evolution", "Metaphysics", "🧬", 
             "Life evolved from common ancestors (common descent).", 
             "https://plato.stanford.edu/entries/evolution/",
             group="Origins"), # <--- Grouped

    Variable("Free_Will", "General Free Will", "Mind", "✋", 
             "The ability to exercise control necessary for moral responsibility.", 
             "https://plato.stanford.edu/entries/freewill/", group="Free Will Types"), # <--- Grouped

    Variable("Naturalistic_Evolution", "Naturalistic Evolution", "Metaphysics", "🦖", 
             "Evolution driven by unguided natural processes.", "",
             group="Origins"), # <--- Grouped with Evolution

    Variable("Theistic_Evolution", "Theistic Evolution", "Metaphysics", "🧠", 
             "Evolution guided or ordained by God.", "",
             group="Origins"), # <--- Grouped with Evolution
    
    Variable("Libertarian_FW", "Libertarian Free Will", "Mind", "🕊️", 
             "Free will requiring indeterminism (Agent Causation).", "",
             group="Free Will Types"),

    Variable("Compatibilist_FW", "Compatibilist Free Will", "Mind", "🤝", 
             "Free will compatible with Determinism.", "",
             group="Free Will Types"),

]

# ==========================================
# 2. LOGIC: STANDARD AXIOMS (Definitions)
# ==========================================
# These are "If P then Q" relationships that define the terms.
# You generally cannot disable these without redefining the words.

AXIOMS: List[Rule] = [
    Rule("ax_naturalism", "Logic of Materialism", 
         lambda V: Implies(V["Materialism"], And(Not(V["God_Exists"]), Not(V["Soul_Exists"]))),
         "Materialism excludes non-physical entities like God or Souls.", "", True),
    
    Rule("ax_idealism", "Logic of Idealism", 
         lambda V: Implies(V["Consciousness_Is_Primary"], Not(V["Materialism"])),
         "Idealism and Materialism are mutually exclusive ontologies.", "", True),

    Rule("ax_revelation", "Logic of Revelation",
         lambda V: Implies(V["God_Revealed"], V["God_Exists"]),
         "You cannot have a revelation from a God that does not exist.", "", True),

    Rule("ax_compatibilism_def", "Definition of Incompatibilism", 
         lambda V: Implies(And(V["Determinism"], Not(V["Compatibilism"])), Not(V["Free_Will"])),
         "If Determinism is true and they are incompatible, Free Will cannot exist.", "", True),

    Rule("ax_moral_realism_def", "Logic of Moral Realism",
         # If you are a Materialist AND a Moral Realist, you MUST be a Moral Naturalist
         lambda V: Implies(And(V["Materialism"], V["Objective_Morality"]), V["Moral_Naturalism"]),
         "Materialists must ground objective morality in natural facts (Moral Naturalism).", "", True),

         # 1. EVOLUTION LOGIC
    # If you choose Naturalistic Evolution, you are essentially affirming Materialism in biology
    # and denying that God guided it.
    Rule("ax_nat_evo", "Naturalistic Evo Logic",
         lambda V: Implies(V["Naturalistic_Evolution"], And(V["Evolution"], Not(V["Theistic_Evolution"]))), # simplistic representation
         "Naturalistic evolution excludes divine guidance.", "", True),
    Rule("ax_theo_evo", "Theistic Evo Logic",
         lambda V: Implies(V["Theistic_Evolution"], And(V["Evolution"], V["God_Exists"])), # simplistic representation
         "Theistic evolution implies God's existence.", "", True),
    # theistic evolution and naturalistic evolution are mutually exclusive
    Rule("ax_evo_conflict", "Evolution Definition Conflict",
         lambda V: Not(And(V["Naturalistic_Evolution"], V["Theistic_Evolution"])),
         "You cannot hold both Naturalistic and Theistic Evolution simultaneously.", "", True),

    # if you choose either type of evolution, you must accept evolution
    Rule("ax_evo_inference", "Evolution Inference",
         lambda V: Implies(And(V["Evolution"], Not(V["Theistic_Evolution"])), V["Naturalistic_Evolution"]),
         "If you accept a type of evolution, you accept evolution in general.", "", True),
    Rule ("ax_evo_inference2", "Evolution Inference 2",
         lambda V: Implies(And(V["Evolution"], Not(V["Naturalistic_Evolution"])), V["Theistic_Evolution"]),
         "If you accept a type of evolution, you accept evolution in general.", "", True),

    # if you choose any type of ree will, you must accept free will
    Rule("ax_fw_type_inference", "Free Will Type Inference",
            lambda V: Implies(And(V["Free_Will"], Not(V["Compatibilist_FW"])), V["Libertarian_FW"]),
            "If you have Free Will, you must define it as either Libertarian or Compatibilist.", "", True),
    Rule("ax_fw_type_inference2", "Free Will Type Inference 2",
            lambda V: Implies(And(V["Free_Will"], Not(V["Libertarian_FW"])), V["Compatibilist_FW"]),
            "If you have Free Will, you must define it as either Libertarian or Compatibilist.", "", True),


    # 2. DEFINITION PROTECTION (Mutual Exclusivity)
    # You cannot hold both Libertarian and Compatibilist views simultaneously (usually)
    Rule("ax_fw_conflict", "Free Will Definition Conflict",
         lambda V: Not(And(V["Libertarian_FW"], V["Compatibilist_FW"])),
         "You must define Free Will as either Libertarian or Compatibilist (conceptually distinct).", "", True),

    # 3. THE UMBRELLA TERMS (Automatic Inference)
    # If the user picks either specific type, the general "Free Will" variable becomes True.
    Rule("ax_fw_inference", "Free Will Inference",
         lambda V: Implies(Or(V["Libertarian_FW"], V["Compatibilist_FW"]), V["Free_Will"]),
         "If you have a specific type of freedom, you have Free Will.", "", True),

]

# ==========================================
# 3. LOGIC: DEBATABLE ARGUMENTS (The Playground)
# ==========================================
# These represent philosophical arguments. Toggling them ON means you accept
# the *validity* of the argument, not necessarily the premise.

ARGUMENTS: List[Rule] = [
    # --- COSMOLOGY ---
    Rule("arg_kalam", "Kalam Cosmological Argument", 
         lambda V: Implies(And(V["Universe_Had_Beginning"], V["Universe_Has_Cause"]), V["God_Exists"]),
         "If the universe began and has a cause, that cause is God.", 
         "https://plato.stanford.edu/entries/cosmological-argument/", False),

    Rule("arg_fine_tuning", "Teleological Argument (Fine-Tuning)", 
         lambda V: Implies(V["Universe_Permits_Life"], V["God_Exists"]),
         "The improbability of life-permitting constants implies a Designer.", 
         "https://plato.stanford.edu/entries/fine-tuning/", False),

    # --- PROBLEM OF EVIL ---
    Rule("arg_prob_evil", "Logical Problem of Evil", 
         # If God Exists (Omni-max) AND Evil Exists -> Contradiction (False)
         # In Z3, we model this as: Implies(God, Not(Evil))
         lambda V: Implies(V["God_Exists"], Not(V["Evil_Exists"])),
         "An all-powerful, all-good God would prevent all gratuitous evil.", 
         "https://plato.stanford.edu/entries/evil/", False),

    # --- MIND & FREE WILL ---
    Rule("arg_causal_closure", "Argument from Causal Closure", 
         lambda V: Implies(V["Materialism"], V["Determinism"]),
         "If only matter exists, physics is closed and deterministic (denies agent causation).", 
         "https://plato.stanford.edu/entries/physicalism/", False),

    Rule("arg_consequence", "Consequence Argument",
         lambda V: Not(V["Compatibilism"]),
         "Standard argument that Determinism and Free Will are logically incompatible.", 
         "https://plato.stanford.edu/entries/incompatibilism-arguments/", False),
         # Note: If you enable this, you are asserting Incompatibilism is true.

    # --- ETHICS & MEANING ---
    Rule("arg_moral", "Moral Argument", 
         lambda V: Implies(V["Objective_Morality"], V["God_Exists"]),
         "Objective moral laws require a moral lawgiver (God).", 
         "https://plato.stanford.edu/entries/moral-arguments-god/", False),

    Rule("arg_nihilism", "Argument from Nihilism", 
         lambda V: Implies(V["Materialism"], Not(V["Human_Life_Has_Worth"])),
         "A purely physical universe cannot support intrinsic worth.", 
         "https://iep.utm.edu/nihilism/", False),

    Rule("arg_eaan", "Evolutionary Argument Against Naturalism", 
         lambda V: Implies(And(V["Materialism"], V["Evolution"]), Not(V["Materialism"])),
         "Evolution selects for survival, not truth. If Materialism is true, we cannot trust our belief in Materialism.", 
         "https://en.wikipedia.org/wiki/Evolutionary_argument_against_naturalism", False)
]