# gui.py
import customtkinter as ctk
from tkinter import messagebox
import webbrowser
import philosophy
from engine import WorldviewEngine

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class CoherenceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Coherence — Worldview Consistency Engine")
        self.root.geometry("1600x950")
        
        # --- MODEL CONNECTION ---
        self.engine = WorldviewEngine()
        
        # --- UI STATE STORAGE ---
        self.var_widgets = {}     # Map[var_id] -> CTkSegmentedButton
        self.var_states = {}      # Map[var_id] -> StringVar
        self.rule_vars = {}       # Map[rule_id] -> BooleanVar
        
        self._build_layout()
        self._initialize_defaults()
        self._run_analysis()      # Initial calculation

    def _initialize_defaults(self):
        # Enable all Standard Axioms by default
        for axiom in philosophy.AXIOMS:
            if axiom.id in self.rule_vars:
                self.rule_vars[axiom.id].set(True)

    def _build_layout(self):
        # Main container
        main = ctk.CTkFrame(self.root, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self._build_header(main)
        
        # Content Grid (3 Columns)
        content = ctk.CTkFrame(main, fg_color="transparent")
        content.pack(fill="both", expand=True)
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=2) # Ontology
        content.columnconfigure(1, weight=2) # Rules
        content.columnconfigure(2, weight=3) # Analysis

        self._build_ontology_column(content, 0)
        self._build_rules_column(content, 1)
        self._build_analysis_column(content, 2)

    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(frame, text="⚡ COHERENCE", font=ctk.CTkFont(size=32, weight="bold"), text_color=("#2563eb", "#60a5fa")).pack(side="left")
        ctk.CTkLabel(frame, text="   MVC Architecture Refactor", font=ctk.CTkFont(size=14), text_color="gray").pack(side="left", pady=(10,0))

    # ---------------------------------------------------------
    # COLUMN 1: ONTOLOGY (Variables)
    # ---------------------------------------------------------
    def _build_ontology_column(self, parent, col_idx):
        frame = ctk.CTkFrame(parent, corner_radius=15)
        frame.grid(row=0, column=col_idx, sticky="nsew", padx=(0, 10))
        
        # Header
        self._create_section_header(frame, "🎯 Your Ontology", "#1e3a8a")
        
        # Scroll Area
        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Group variables by Category (defined in philosophy.py)
        categories = ["Metaphysics", "Mind", "Religion", "Ethics"]
        vars_by_cat = {cat: [] for cat in categories}
        for v in philosophy.VARIABLES:
            if v.category in vars_by_cat:
                vars_by_cat[v.category].append(v)
            else:
                # Fallback for unknown categories
                if "Other" not in vars_by_cat: vars_by_cat["Other"] = []
                vars_by_cat["Other"].append(v)

        for cat in categories:
            if not vars_by_cat[cat]: continue
            
            # Category Label
            ctk.CTkLabel(scroll, text=cat, font=ctk.CTkFont(size=13, weight="bold"), 
                         text_color="gray", anchor="w").pack(fill="x", pady=(15, 5), padx=5)
            
            # Variables
            for var_data in vars_by_cat[cat]:
                self._create_variable_row(scroll, var_data)

    def _create_variable_row(self, parent, var_data):
        row = ctk.CTkFrame(parent, fg_color=("#f1f5f9", "#1e293b"))
        row.pack(fill="x", pady=2, padx=2)
        
        # Info & Label
        left = ctk.CTkFrame(row, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=5)
        
        ctk.CTkButton(left, text="ℹ️", width=20, fg_color="transparent", text_color="gray",
                      command=lambda: self._show_info(var_data.label, var_data.description, var_data.url)
                      ).pack(side="left")
        
        ctk.CTkLabel(left, text=f"{var_data.emoji} {var_data.label}", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        
        # Segmented Button (True/Undecided/False)
        state_var = ctk.StringVar(value="Undecided")
        self.var_states[var_data.id] = state_var
        
        seg = ctk.CTkSegmentedButton(
            row, values=["True", "?", "False"], variable=state_var, width=100,
            command=lambda _: self._run_analysis() # Trigger engine on change
        )
        seg.pack(side="right", padx=5, pady=5)
        self.var_widgets[var_data.id] = seg

    # ---------------------------------------------------------
    # COLUMN 2: RULES (Axioms & Arguments)
    # ---------------------------------------------------------
    def _build_rules_column(self, parent, col_idx):
        frame = ctk.CTkFrame(parent, corner_radius=15)
        frame.grid(row=0, column=col_idx, sticky="nsew", padx=10)
        
        self._create_section_header(frame, "📚 Logical Rules", "#7c3aed")
        
        tabs = ctk.CTkTabview(frame)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        t_args = tabs.add("Arguments")
        t_defs = tabs.add("Definitions")
        
        # Populate Tabs using philosophy.py lists
        self._populate_rule_list(t_defs, philosophy.AXIOMS)
        self._populate_rule_list(t_args, philosophy.ARGUMENTS)

    def _populate_rule_list(self, parent, rules_list):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        for rule in rules_list:
            row = ctk.CTkFrame(scroll, fg_color=("#f1f5f9", "#1e293b"))
            row.pack(fill="x", pady=2)
            
            bv = ctk.BooleanVar(value=False)
            self.rule_vars[rule.id] = bv
            
            cb = ctk.CTkCheckBox(row, text=rule.label, variable=bv, 
                                 command=lambda: self._run_analysis(),
                                 font=ctk.CTkFont(size=12))
            cb.pack(side="left", padx=10, pady=8)
            
            ctk.CTkButton(row, text="ℹ️", width=20, fg_color="transparent", text_color="gray",
                          command=lambda r=rule: self._show_info(r.label, r.description, r.url)
                          ).pack(side="right", padx=5)

    # ---------------------------------------------------------
    # COLUMN 3: ANALYSIS RESULTS
    # ---------------------------------------------------------
    def _build_analysis_column(self, parent, col_idx):
        frame = ctk.CTkFrame(parent, corner_radius=15)
        frame.grid(row=0, column=col_idx, sticky="nsew", padx=(10, 0))
        
        # Status Box
        self.status_frame = ctk.CTkFrame(frame, corner_radius=10, height=80)
        self.status_frame.pack(fill="x", padx=10, pady=10)
        self.status_frame.pack_propagate(False)
        
        self.status_icon = ctk.CTkLabel(self.status_frame, text="⏳", font=ctk.CTkFont(size=36))
        self.status_icon.pack(side="left", padx=20)
        
        self.status_lbl = ctk.CTkLabel(self.status_frame, text="READY", font=ctk.CTkFont(size=24, weight="bold"))
        self.status_lbl.pack(side="left", padx=5)
        
        # Text Output
        self.txt_out = ctk.CTkTextbox(frame, font=ctk.CTkFont(family="Consolas", size=12))
        self.txt_out.pack(fill="both", expand=True, padx=10, pady=10)

    # ---------------------------------------------------------
    # LOGIC: THE BRIDGE TO THE ENGINE
    # ---------------------------------------------------------
    def _run_analysis(self):
        # 1. Gather User State
        user_beliefs = {vid: var.get().replace("?", "Undecided") for vid, var in self.var_states.items()}
        active_rules = [rid for rid, var in self.rule_vars.items() if var.get()]
        
        # 2. Reset UI (Unlock everything first)
        for w in self.var_widgets.values():
            w.configure(state="normal")
            
        # 3. Call Engine
        result = self.engine.analyze(user_beliefs, active_rules)
        
        # 4. Update UI based on Result
        self.txt_out.delete("1.0", "end")
        
        if result.is_consistent:
            self._handle_consistent(result)
        else:
            self._handle_conflict(result)

    def _handle_consistent(self, result):
        self.status_frame.configure(fg_color=("#10b981", "#059669"))
        self.status_icon.configure(text="✓")
        self.status_lbl.configure(text="CONSISTENT")
        self.txt_out.insert("1.0", "✓ System is logically coherent.\n\n")
        
        # LOCK ENTAILED VARIABLES
        if result.entailments:
            self.txt_out.insert("end", "🔒 LOGICAL ENTAILMENTS (Forced Beliefs):\n" + "═"*40 + "\n")
            
            for var_id, val in result.entailments.items():
                # A. Visually Lock Widget
                widget = self.var_widgets[var_id]
                var_state = self.var_states[var_id]
                
                forced_str = "True" if val else "False"
                var_state.set(forced_str)
                widget.configure(state="disabled") # The "Locking" Effect
                
                # B. Explain in Text Box
                reasons = result.entailment_reasons.get(var_id, [])
                self.txt_out.insert("end", f"• {var_id} MUST be {forced_str}\n")
                for r in reasons:
                    clean_r = self._format_reason(r)
                    self.txt_out.insert("end", f"   Due to: {clean_r}\n")
                self.txt_out.insert("end", "\n")
        else:
            self.txt_out.insert("end", "No variables are currently forced by your logic.\n")

    def _handle_conflict(self, result):
        self.status_frame.configure(fg_color=("#ef4444", "#dc2626"))
        self.status_icon.configure(text="✗")
        self.status_lbl.configure(text="INCOHERENT")
        self.txt_out.insert("1.0", "✗ CONTRADICTION DETECTED\n" + "═"*40 + "\n\n")
        
        self.txt_out.insert("end", "The following assertions conflict:\n")
        for core_item in result.conflict_core:
            self.txt_out.insert("end", f"  ❌ {self._format_reason(core_item)}\n")

    # ---------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------
    def _create_section_header(self, parent, text, color):
        f = ctk.CTkFrame(parent, fg_color=color, corner_radius=10)
        f.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(f, text=text, font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack(padx=10, pady=8, anchor="w")

    def _show_info(self, title, desc, url):
        top = ctk.CTkToplevel(self.root)
        top.geometry("400x300")
        top.title("Definition")
        top.attributes("-topmost", True)
        
        ctk.CTkLabel(top, text=title, font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)
        box = ctk.CTkTextbox(top, wrap="word", height=150)
        box.insert("1.0", desc)
        box.configure(state="disabled")
        box.pack(fill="x", padx=20)
        
        ctk.CTkButton(top, text="Open Source (Browser)", command=lambda: webbrowser.open(url)).pack(pady=10)

    def _format_reason(self, reason_str):
        # Beautify Z3 core strings for display
        if reason_str.startswith("assert_"):
            parts = reason_str.split("_")
            # format: assert_God_Exists_True
            var_name = "_".join(parts[1:-1])
            val = parts[-1]
            return f"Your belief: {var_name} = {val}"
        
        # Try to find rule name
        for r in philosophy.AXIOMS + philosophy.ARGUMENTS:
            if r.id == reason_str:
                type_lbl = "[AXIOM]" if r.is_axiom else "[ARGUMENT]"
                return f"{type_lbl} {r.label}"
                
        return reason_str

if __name__ == "__main__":
    root = ctk.CTk()
    app = CoherenceApp(root)
    root.mainloop()