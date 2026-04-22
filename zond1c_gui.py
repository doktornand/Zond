#!/usr/bin/env python3
"""
Zond1c.py — Édition Autopoïétique avec interface graphique
Interface Tkinter complète pour la sonde à automate cellulaire.

Exécution : python zond1c_gui.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import datetime
import random
import numpy as np
from typing import Dict, List, Optional, Tuple

# Import des modules du projet
from conway_engine import ConwayEngine, ConwayConfig, CellState
from kolmogorov import KolmogorovEstimator
from rune_patterns import RunePatterns
from prompt_emergence import PromptEmergence
from transition import TransitionFunction


class Zond1cGUI:
    """Interface graphique pour Zond1c - Sonde Autopoïétique"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🔮 Zond1c — Sonde pour la Mousse Quantique")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0a0a1a")
        
        # Configuration par défaut
        self.grid_size = 24
        self.glitch_level = 2
        self.current_rune = "PERTHRO"
        self.current_node = "raz_blanchard"
        self.auto_evolve = False
        self.evolution_timer = None
        
        # Initialisation des composants
        self._init_components()
        
        # Construction de l'interface
        self._setup_styles()
        self._build_ui()
        
        # État courant
        self.current_grid = None
        self.current_attractor = None
        self.current_prompt = ""
        self.current_delta = 0.0
        self.session_history = []
        
        # Initialisation de la grille
        self._init_grid()
        
        # Mise à jour de l'affichage
        self._refresh_display()
    
    def _init_components(self):
        """Initialise les composants du système"""
        # Configuration de l'automate
        config = ConwayConfig(
            size=self.grid_size,
            memory_depth=3,
            glitch_probability=self.glitch_level / 10.0,
            use_runes=True
        )
        self.engine = ConwayEngine(config)
        
        # Autres composants
        self.kolmogorov = KolmogorovEstimator()
        self.rune_patterns = RunePatterns(self.grid_size)
        self.nodes_data = self._load_nodes()
        self.prompt_emergence = PromptEmergence(self.nodes_data)
        self.transition = TransitionFunction()
    
    def _load_nodes(self) -> Dict:
        """Charge les données géographiques"""
        return {
            "raz_blanchard": {
                "name": "Raz Blanchard",
                "coords": "49°44'N 1°55'O",
                "depth": 40,
                "current_max": 12,
                "anomalies": ["résonance rocheuse", "courants turbulents"]
            },
            "vauville": {
                "name": "Vauville",
                "coords": "49°32'N 1°44'O",
                "megalith": "Allée Couverte",
                "anomalies": ["alignement mégalithique"]
            },
            "jobourg": {
                "name": "Jobourg",
                "coords": "49°41'N 1°56'O",
                "megalith": "Menhir 8m",
                "anomalies": ["champ magnétique anormal"]
            },
            "cap_hague": {
                "name": "Cap de La Hague",
                "coords": "49°44'N 1°57'O",
                "feature": "falaises 120m",
                "anomalies": ["ELF non identifiées"]
            }
        }
    
    def _setup_styles(self):
        """Configure les styles ttk"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("TFrame", background="#0a0a1a")
        style.configure("TLabel", background="#0a0a1a", foreground="#c0c0e0", font=("Consolas", 10))
        style.configure("Title.TLabel", font=("Consolas", 14, "bold"), foreground="#00d4ff")
        style.configure("Subtitle.TLabel", font=("Consolas", 10), foreground="#8888aa")
        style.configure("Delta.TLabel", font=("Consolas", 18, "bold"))
        style.configure("TButton", font=("Consolas", 10), padding=4)
        style.configure("Generate.TButton", background="#00d4ff", foreground="#0a0a1a")
        style.configure("Evolve.TButton", background="#00ff88", foreground="#0a0a1a")
    
    def _build_ui(self):
        """Construit toute l'interface"""
        # === PANNEAU GAUCHE : Contrôles ===
        left_frame = ttk.Frame(self.root, padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Label(left_frame, text="🔮 ZOND1c", style="Title.TLabel").pack(pady=(0, 10))
        
        # Rune
        ttk.Label(left_frame, text="Rune active:").pack(anchor=tk.W)
        self.rune_var = tk.StringVar(value="PERTHRO")
        rune_combo = ttk.Combobox(left_frame, textvariable=self.rune_var,
                                  values=["ISA", "DAGAZ", "PERTHRO", "OTHALA", "ALGIZ", "TIWAZ"],
                                  state="readonly", width=15)
        rune_combo.pack(fill=tk.X, pady=5)
        rune_combo.bind("<<ComboboxSelected>>", lambda e: self._change_rune())
        
        # Nœud
        ttk.Label(left_frame, text="Nœud d'ancrage:").pack(anchor=tk.W, pady=(10, 0))
        self.node_var = tk.StringVar(value="raz_blanchard")
        node_combo = ttk.Combobox(left_frame, textvariable=self.node_var,
                                  values=list(self.nodes_data.keys()),
                                  state="readonly", width=15)
        node_combo.pack(fill=tk.X, pady=5)
        node_combo.bind("<<ComboboxSelected>>", lambda e: self._change_node())
        
        # Glitch
        ttk.Label(left_frame, text="Niveau de glitch:").pack(anchor=tk.W, pady=(10, 0))
        self.glitch_var = tk.IntVar(value=2)
        glitch_scale = ttk.Scale(left_frame, from_=0, to=3, variable=self.glitch_var,
                                 orient=tk.HORIZONTAL, command=lambda _: self._change_glitch())
        glitch_scale.pack(fill=tk.X)
        self.glitch_label = ttk.Label(left_frame, text="Intermédiaire (2)")
        self.glitch_label.pack()
        
        # Générations
        ttk.Label(left_frame, text="Générations max:").pack(anchor=tk.W, pady=(10, 0))
        self.gen_var = tk.IntVar(value=50)
        gen_scale = ttk.Scale(left_frame, from_=10, to=200, variable=self.gen_var,
                              orient=tk.HORIZONTAL)
        gen_scale.pack(fill=tk.X)
        
        # Boutons
        ttk.Button(left_frame, text="🎲 RÉINITIALISER", style="TButton",
                  command=self._init_grid).pack(fill=tk.X, pady=(20, 5))
        ttk.Button(left_frame, text="🔄 ÉVOLUER", style="Evolve.TButton",
                  command=self._evolve_grid).pack(fill=tk.X, pady=5)
        ttk.Button(left_frame, text="📝 GÉNÉRER PROMPT", style="Generate.TButton",
                  command=self._generate_prompt).pack(fill=tk.X, pady=5)
        ttk.Button(left_frame, text="💬 RÉPONSE LLM", style="TButton",
                  command=self._compute_response).pack(fill=tk.X, pady=5)
        ttk.Button(left_frame, text="💾 EXPORTER", style="TButton",
                  command=self._export_session).pack(fill=tk.X, pady=5)
        
        # Mode auto
        self.auto_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(left_frame, text="Mode automatique", variable=self.auto_var,
                       command=self._toggle_auto).pack(pady=(20, 0))
        
        # === PANNEAU CENTRAL : Visualisation ===
        center_frame = ttk.Frame(self.root, padding="10")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Label(center_frame, text="🌌 AUTOMATE CELLULAIRE", style="Title.TLabel").pack()
        
        # Canvas pour la grille
        self.canvas = tk.Canvas(center_frame, width=500, height=500, bg="#0a0a1a", highlightthickness=1, highlightbackground="#00d4ff")
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        
        # Statistiques
        stats_frame = ttk.Frame(center_frame)
        stats_frame.pack(fill=tk.X, pady=5)
        self.stats_label = ttk.Label(stats_frame, text="Génération: 0 | Vivantes: 0 | Runiques: 0")
        self.stats_label.pack()
        
        # === PANNEAU DROIT : Prompt et Analyse ===
        right_frame = ttk.Frame(self.root, padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Label(right_frame, text="📝 PROMPT ÉMERGENT", style="Title.TLabel").pack()
        self.prompt_text = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD,
                                                     font=("Consolas", 10),
                                                     bg="#111122", fg="#00d4ff",
                                                     height=12, width=45)
        self.prompt_text.pack(pady=5, fill=tk.BOTH, expand=True)
        
        ttk.Label(right_frame, text="📊 SCORE Δ", style="Title.TLabel").pack(pady=(10, 0))
        self.delta_label = ttk.Label(right_frame, text="0.000", style="Delta.TLabel", foreground="#ffaa00")
        self.delta_label.pack()
        
        ttk.Label(right_frame, text="🔍 RÉPONSE SIMULÉE", style="Title.TLabel").pack(pady=(10, 0))
        self.response_text = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD,
                                                       font=("Consolas", 9),
                                                       bg="#111122", fg="#88ff88",
                                                       height=10, width=45)
        self.response_text.pack(pady=5, fill=tk.BOTH, expand=True)
        
        # Barre de statut
        self.status_var = tk.StringVar(value="Prêt. Sélectionnez une rune et un nœud.")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _init_grid(self):
        """Initialise la grille avec le pattern de la rune"""
        pattern = self.rune_patterns.get_pattern(self.current_rune)
        self.engine.load_pattern(pattern)
        
        # Injection du nœud
        node = self.nodes_data.get(self.current_node, self.nodes_data["raz_blanchard"])
        self.engine.inject_node(node, intensity=self.glitch_level / 5.0)
        
        self.current_grid = self.engine.get_grid()
        self.current_attractor = None
        self._refresh_display()
        self.status_var.set(f"Grille initialisée avec rune {self.current_rune} à {node['name']}")
    
    def _change_rune(self):
        self.current_rune = self.rune_var.get()
        self._init_grid()
    
    def _change_node(self):
        self.current_node = self.node_var.get()
        self._init_grid()
    
    def _change_glitch(self):
        self.glitch_level = self.glitch_var.get()
        glitch_names = {0: "Basique (0)", 1: "Léger (1)", 2: "Intermédiaire (2)", 3: "Profond (3)"}
        self.glitch_label.config(text=glitch_names.get(self.glitch_level, "Intermédiaire (2)"))
        self.engine.config.glitch_probability = self.glitch_level / 10.0
        self.status_var.set(f"Glitch niveau {self.glitch_level}")
    
    def _evolve_grid(self):
        """Fait évoluer l'automate"""
        max_gen = self.gen_var.get()
        self.status_var.set(f"Évolution en cours... (max {max_gen} générations)")
        self.root.update()
        
        for gen in range(max_gen):
            self.engine.step()
            if gen % 10 == 0:
                self._refresh_display()
                self.root.update()
        
        self.current_grid = self.engine.get_grid()
        self.current_attractor = self.current_grid
        self._refresh_display()
        self.status_var.set(f"Évolution terminée après {max_gen} générations")
    
    def _generate_prompt(self):
        """Génère un prompt à partir de l'attracteur courant"""
        if self.current_grid is None:
            messagebox.showwarning("Erreur", "Veuillez d'abord initialiser ou faire évoluer la grille.")
            return
        
        self.current_prompt = self.prompt_emergence.attractor_to_prompt(
            self.current_grid,
            self.current_node,
            self.current_rune,
            self.glitch_level
        )
        
        self.prompt_text.delete(1.0, tk.END)
        self.prompt_text.insert(1.0, self.current_prompt)
        self.status_var.set("Prompt généré avec succès")
    
    def _compute_response(self):
        """Calcule la réponse simulée et le score Δ"""
        if self.current_prompt == "":
            messagebox.showwarning("Erreur", "Veuillez d'abord générer un prompt.")
            return
        
        if self.current_attractor is None:
            self.current_attractor = self.current_grid
        
        # Application de la transition
        new_grid = self.transition.apply(
            self.current_attractor,
            self.current_prompt,
            self.glitch_level
        )
        
        # Calcul du Δ
        self.current_delta = self.kolmogorov.distance(self.current_attractor, new_grid)
        
        # Mise à jour de l'affichage
        delta_color = "#ff4444" if self.current_delta < 0.3 else "#ffaa00" if self.current_delta < 0.7 else "#00ff88"
        self.delta_label.config(text=f"{self.current_delta:.4f}", foreground=delta_color)
        
        # Affichage de la réponse simulée
        explanation = self.transition.explain_transition(self.current_attractor, self.current_prompt, new_grid)
        response = self._format_response(explanation, new_grid)
        self.response_text.delete(1.0, tk.END)
        self.response_text.insert(1.0, response)
        
        # Mise à jour de la grille
        self.engine.load_grid(new_grid)
        self.current_grid = new_grid
        self.current_attractor = new_grid
        self._refresh_display()
        
        # Enregistrement dans l'historique
        self.session_history.append({
            "timestamp": datetime.datetime.now().isoformat(),
            "rune": self.current_rune,
            "node": self.current_node,
            "glitch": self.glitch_level,
            "prompt": self.current_prompt,
            "delta": self.current_delta,
            "response_preview": response[:200] + "..." if len(response) > 200 else response
        })
        
        self.status_var.set(f"Réponse calculée | Δ = {self.current_delta:.4f}")
        
        # Mode auto
        if self.auto_var.get():
            self.root.after(2000, self._auto_cycle)
    
    def _format_response(self, explanation: Dict, new_grid: np.ndarray) -> str:
        """Formate la réponse simulée pour l'affichage"""
        lines = []
        lines.append("═" * 40)
        lines.append("🌌 RÉPONSE DE LA SONDE")
        lines.append("═" * 40)
        lines.append("")
        lines.append(f"📊 Modifications : {explanation['changes']} cellules")
        lines.append(f"📈 Taux de changement : {explanation['change_rate']*100:.1f}%")
        lines.append("")
        
        if explanation['active_keywords']:
            lines.append("🔑 Mots-clés actifs :")
            for kw, val in explanation['active_keywords'].items():
                lines.append(f"   • {kw}: {val:.3f}")
        
        lines.append("")
        lines.append("🎲 Règles appliquées :")
        
        # Inférence des règles appliquées
        if explanation['change_rate'] > 0.3:
            lines.append("   • Transformation majeure")
        if explanation['memory_size'] > 0:
            lines.append(f"   • Mémoire : {explanation['memory_size']} états")
        
        lines.append("")
        lines.append("═" * 40)
        lines.append("[RÉPONSE SIMULÉE — FIN DE LA TRANSMISSION]")
        
        return "\n".join(lines)
    
    def _auto_cycle(self):
        """Cycle automatique : évolue → génère prompt → calcule réponse"""
        if not self.auto_var.get():
            return
        
        self._evolve_grid()
        self._generate_prompt()
        self._compute_response()
    
    def _toggle_auto(self):
        """Active/désactive le mode automatique"""
        if self.auto_var.get():
            self.status_var.set("Mode automatique activé")
            self._auto_cycle()
        else:
            self.status_var.set("Mode automatique désactivé")
    
    def _refresh_display(self):
        """Rafraîchit l'affichage du canvas et des statistiques"""
        if self.current_grid is None:
            return
        
        size = self.current_grid.shape[0]
        cell_size = 500 // size
        
        self.canvas.delete("all")
        
        for i in range(size):
            for j in range(size):
                x1 = j * cell_size
                y1 = i * cell_size
                x2 = x1 + cell_size - 1
                y2 = y1 + cell_size - 1
                
                val = self.current_grid[i, j]
                if val == CellState.DEAD:
                    color = "#0a0a1a"
                elif val == CellState.ALIVE:
                    color = "#00d4ff"
                elif val >= CellState.RUNIC_ISA:
                    # Runes : couleurs différentes
                    rune_colors = {2: "#ff6b35", 3: "#a78bfa", 4: "#ff3399", 5: "#ffaa00"}
                    color = rune_colors.get(val, "#00ff88")
                else:
                    color = "#333344"
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#1a1a3a")
        
        # Statistiques
        alive = np.sum(self.current_grid >= CellState.ALIVE)
        runic = np.sum(self.current_grid >= CellState.RUNIC_ISA)
        self.stats_label.config(text=f"Génération: {self.engine.generation} | Vivantes: {alive} | Runiques: {runic}")
    
    def _on_canvas_click(self, event):
        """Permet de modifier manuellement la grille"""
        size = self.current_grid.shape[0]
        cell_size = 500 // size
        i = event.y // cell_size
        j = event.x // cell_size
        
        if 0 <= i < size and 0 <= j < size:
            # Cycle : mort → vie → rune aléatoire → mort
            current = self.current_grid[i, j]
            if current == CellState.DEAD:
                self.current_grid[i, j] = CellState.ALIVE
            elif current == CellState.ALIVE:
                self.current_grid[i, j] = random.choice([CellState.RUNIC_ISA, CellState.RUNIC_DAGAZ, CellState.RUNIC_PERTHRO])
            else:
                self.current_grid[i, j] = CellState.DEAD
            
            self.engine.load_grid(self.current_grid)
            self._refresh_display()
            self.status_var.set(f"Cellule ({i},{j}) modifiée")
    
    def _export_session(self):
        """Exporte l'historique de la session"""
        if not self.session_history:
            messagebox.showwarning("Export", "Aucune session à exporter.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Markdown", "*.md")],
            initialfile=f"zond1c_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}"
        )
        
        if not filename:
            return
        
        if filename.endswith(".json"):
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.session_history, f, ensure_ascii=False, indent=2)
        else:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("# Journal Zond1c\n\n")
                for i, s in enumerate(self.session_history, 1):
                    f.write(f"## Session {i} — {s['timestamp']}\n")
                    f.write(f"- **Rune**: {s['rune']}\n")
                    f.write(f"- **Nœud**: {s['node']}\n")
                    f.write(f"- **Δ**: {s['delta']:.4f}\n")
                    f.write(f"- **Prompt**:\n```\n{s['prompt'][:300]}...\n```\n\n")
        
        self.status_var.set(f"Exporté vers {filename}")


def main():
    root = tk.Tk()
    app = Zond1cGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()