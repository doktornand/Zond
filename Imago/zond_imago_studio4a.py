#!/usr/bin/env python3
"""
Zond-Imago Studio — Générateur de prompts image paramétrable
Basé sur automate cellulaire, runes, glitch visuel et couches temporelles.

Version : 1.0.1 (Corrigée)
Exécution : python zond_imago_studio.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog, colorchooser
import json
import datetime
import random
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import numpy as np

# ============================================================
# DONNÉES DE BASE
# ============================================================

NODES_GEO = {
    "raz_blanchard": {
        "name": "Raz Blanchard",
        "coords": "49°44'N 1°55'O",
        "depth": 40,
        "current_max": 12,
        "anomalies": ["résonance rocheuse", "courants turbulents"],
        "description": "Détroit puissant, courants violents"
    },
    "vauville": {
        "name": "Vauville",
        "coords": "49°32'N 1°44'O",
        "megalith": "Allée Couverte",
        "anomalies": ["alignement mégalithique"],
        "description": "Plage de sable fin, mégalithes"
    },
    "jobourg": {
        "name": "Jobourg",
        "coords": "49°41'N 1°56'O",
        "megalith": "Menhir 8m",
        "anomalies": ["champ magnétique anormal"],
        "description": "Falaise, menhir imposant"
    },
    "cap_hague": {
        "name": "Cap de La Hague",
        "coords": "49°44'N 1°57'O",
        "feature": "falaises 120m",
        "anomalies": ["ELF non identifiées"],
        "description": "Plus hautes falaises de Normandie"
    },
    "triangle": {
        "name": "Triangle Mégalithique",
        "coords": "49°38'N 1°52'O (centroïde)",
        "points": ["Vauville", "Jobourg", "Cap Hague"],
        "anomalies": ["convergence tellurique", "fréquence Schumann 7.83Hz"],
        "description": "Zone de convergence énergétique"
    }
}

RUNES = {
    "ISA": {"symbol": "ᛁᛊᚨ", "meaning": "Glace, gel, arrêt", "element": "Glace", "color": "#00b4d8", "energy": 0.8},
    "DAGAZ": {"symbol": "ᛞᚨᚷ", "meaning": "Aube, transition, révélation", "element": "Temps", "color": "#ff9e00", "energy": 0.9},
    "PERTHRO": {"symbol": "ᛈᛖᚱ", "meaning": "Sort, hasard, mystère", "element": "Hasard", "color": "#ff3399", "energy": 1.0},
    "OTHALA": {"symbol": "ᛟᚦᚨ", "meaning": "Héritage, mémoire", "element": "Terre", "color": "#6b4e3a", "energy": 0.7},
    "ALGIZ": {"symbol": "ᚨᛚᚷ", "meaning": "Protection, connexion", "element": "Air", "color": "#7bc47f", "energy": 0.85},
    "TIWAZ": {"symbol": "ᛏᛁᚹ", "meaning": "Justice, ordre", "element": "Feu", "color": "#e63946", "energy": 0.75},
    "NAUTHIZ": {"symbol": "ᚾᚨᚢ", "meaning": "Besoin, contrainte", "element": "Eau", "color": "#457b9d", "energy": 0.6},
    "EHWAZ": {"symbol": "ᛖᚺᚹ", "meaning": "Mouvement, voyage", "element": "Air", "color": "#a8dadc", "energy": 0.65},
    "LAGUZ": {"symbol": "ᛚᚨᚷ", "meaning": "Eau, flux, intuition", "element": "Eau", "color": "#1d3557", "energy": 0.7},
    "SOWILO": {"symbol": "ᛊᛟᚹ", "meaning": "Soleil, victoire", "element": "Feu", "color": "#f4a261", "energy": 0.95}
}

TEMPORAL_LAYERS = {
    "ww2_1944": {"date": "1944-07", "desc": "sous les bombes", "style": "noir et blanc granuleux, vintage war photo", "opacity": 0.3},
    "present_2025": {"date": "2025-06-21", "desc": "solstice d'été", "style": "lumière dorée, photo réaliste", "opacity": 0.5},
    "future_2075": {"date": "2075-??", "desc": "après l'accident ontique", "style": "néons cyan/magenta, ruines futuristes", "opacity": 0.2},
    "past_alt_1895": {"date": "1895-03", "desc": "tempête historique", "style": "sépia, tirage albuminé", "opacity": 0.15},
    "deep_pre": {"date": "c.3000BCE", "desc": "mémoire mégalithique", "style": "gravure rupestre, pigments naturels", "opacity": 0.1}
}

GLITCH_LEVELS = {
    0: "Aucun — Prompt standard",
    1: "Léger — caractères altérés",
    2: "Intermédiaire — balises temporelles",
    3: "Profond — syntaxe corrompue"
}

STYLE_PHOTOS = [
    "photographie documentaire", "peinture à l'huile", "gravure", "infographie 3D",
    "cinéma scope", "instantané Polaroïd", "scan thermique", "imagerie satellite",
    "croquis au fusain", "aquarelle", "pixel art", "estampe japonaise"
]

ARTISTS = [
    "Andreas Gursky", "Syd Mead", "Hiroshi Sugimoto", "Edward Hopper",
    "Caspar David Friedrich", "Moebius", "Rut Blees Luxemburg", "Gregory Crewdson",
    "Zdzisław Beksiński", "Ryoji Ikeda", "Piet Mondrian", "Hokusai"
]

IMAGE_FORMATS = ["paysage (16:9)", "portrait (9:16)", "carré (1:1)", "cinémascope (2.39:1)", "ultra-wide (21:9)"]

# ============================================================
# AUTOMATE CELLULAIRE SIMPLIFIÉ (sans dépendance externe)
# ============================================================

class SimpleConwayEngine:
    """Version simplifiée de l'automate pour Zond-Imago"""

    def __init__(self, size: int = 16, glitch_prob: float = 0.05):
        self.size = size
        self.glitch_prob = glitch_prob
        self.grid = np.random.choice([0, 1], size=(size, size), p=[0.9, 0.1])
        self.generation = 0
        self.memory = []

    def step(self, steps: int = 1):
        for _ in range(steps):
            new_grid = np.zeros((self.size, self.size), dtype=np.int8)
            for i in range(self.size):
                for j in range(self.size):
                    neighbors = self._count_neighbors(i, j)
                    if self.grid[i, j] == 1:
                        new_grid[i, j] = 1 if neighbors in (2, 3) else 0
                    else:
                        new_grid[i, j] = 1 if neighbors == 3 else 0

                    # Glitch
                    if random.random() < self.glitch_prob:
                        new_grid[i, j] = 1 - new_grid[i, j]

            self.memory.append(self.grid.copy())
            if len(self.memory) > 10:
                self.memory.pop(0)
            self.grid = new_grid
            self.generation += 1

    def _count_neighbors(self, i: int, j: int) -> int:
        count = 0
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if 0 <= ni < self.size and 0 <= nj < self.size:
                    count += self.grid[ni, nj]
        return count

    def get_grid(self) -> np.ndarray:
        return self.grid.copy()

    def set_grid(self, grid: np.ndarray):
        self.grid = grid.copy()

    def get_statistics(self) -> Dict:
        alive = np.sum(self.grid)
        return {
            "generation": self.generation,
            "alive_cells": int(alive),
            "density": float(alive) / (self.size * self.size)
        }

    def load_pattern(self, pattern: List[Tuple[int, int]]):
        """Charge un motif (centré)"""
        center = self.size // 2
        self.grid.fill(0)
        for dx, dy in pattern:
            x, y = center + dx, center + dy
            if 0 <= x < self.size and 0 <= y < self.size:
                self.grid[x, y] = 1


# ============================================================
# GÉNÉRATEUR DE PROMPT IMAGE
# ============================================================

class ImagePromptGenerator:
    """Génère des prompts pour IA image à partir de l'état de l'automate"""

    def __init__(self):
        self.template = self._default_template()

    def _default_template(self) -> str:
        return """[{style}] Style: {style_photo}, inspiré de {artists}
Format: {image_format}

[SCÈNE] {node_name}, Normandie. {node_desc}

[TEMPS] Couches temporelles superposées:
{temporal_layers}

[RUNE ACTIVE] {rune_name} ({rune_symbol}) — {rune_meaning}
Couleur: {rune_color}, Énergie: {rune_energy}
Motif runique: {rune_pattern_desc}

[GLITCH VISUEL]
- Bruit JPEG: {jpeg_noise}%
- Pixelisation: bloc {pixel_size}px
- Ghosting: {ghosting}%
- Channel shift (RGB): {channel_shift}%
- Bandes couleur: {color_bands}
- Glitch textuel: "{text_glitch}"

[COMPOSITION] {composition_desc}

[ANOMALIE REQUISE] {anomaly_desc}

[NEGATIVE PROMPT] flou excessif, visages humains détaillés, texte lisible (sauf glitch volontaire), doigts déformés"""

    def generate(self, state: Dict) -> str:
        """Génère un prompt à partir de l'état de l'automate"""

        # Statistiques de la grille pour influencer le prompt
        density = state.get("density", 0.3)
        alive = state.get("alive_cells", 50)

        # Détermination du type de composition selon la densité
        if density < 0.2:
            composition = "Composition épurée, vide négatif dominant, sujet isolé au centre"
        elif density > 0.6:
            composition = "Composition dense, saturation informationnelle, fractal apparent"
        else:
            composition = "Composition équilibrée, motif répété, oscillation entre ordre et chaos"

        # Anomalie selon l'état
        if alive % 2 == 0:
            anomaly = "Un objet qui n'appartient à aucune époque représentée. Laisse l'IA déterminer quoi. Il doit être discret mais détectable."
        else:
            anomaly = "Une silhouette indistincte à l'arrière-plan. Sa présence n'est pas expliquée par le contexte."

        # Description du motif runique
        rune_pattern_desc = f"Motif runique {state.get('rune_name', 'PERTHRO')} répété, une occurrence altérée au centre"

        # Construction des couches temporelles
        temporal_layers_list = []
        for layer in state.get("active_layers", []):
            temporal_layers_list.append(f"- {layer['date']} : {layer['desc']} ({layer['style']}, opacité {int(layer['opacity']*100)}%)")
        temporal_layers_str = "\n".join(temporal_layers_list) if temporal_layers_list else "- Aucune couche active"

        # Remplissage du template
        prompt = self.template.format(
            style=state.get("style_photo", "photographie documentaire").upper(),
            style_photo=state.get("style_photo", "photographie documentaire"),
            artists=state.get("artists", "Andreas Gursky, Syd Mead"),
            image_format=state.get("image_format", "paysage (16:9)"),
            node_name=state.get("node_name", "Raz Blanchard"),
            node_desc=state.get("node_desc", "Détroit puissant, courants violents"),
            temporal_layers=temporal_layers_str,
            rune_name=state.get("rune_name", "PERTHRO"),
            rune_symbol=RUNES.get(state.get("rune_name", "PERTHRO"), {}).get("symbol", "ᛈᛖᚱ"),
            rune_meaning=RUNES.get(state.get("rune_name", "PERTHRO"), {}).get("meaning", "Sort, hasard"),
            rune_color=state.get("rune_color", "#ff3399"),
            rune_energy=state.get("rune_energy", 1.0),
            rune_pattern_desc=rune_pattern_desc,
            jpeg_noise=state.get("jpeg_noise", 15),
            pixel_size=state.get("pixel_size", 4),
            ghosting=state.get("ghosting", 25),
            channel_shift=state.get("channel_shift", 8),
            color_bands=state.get("color_bands", "cyan et magenta, horizontales"),
            text_glitch=state.get("text_glitch", "[NULL]"),
            composition_desc=composition,
            anomaly_desc=anomaly
        )

        # Application du glitch textuel si demandé
        if state.get("text_glitch_level", 0) >= 2:
            prompt = self._apply_text_glitch(prompt, state.get("text_glitch_level", 2))

        return prompt

    def _apply_text_glitch(self, text: str, level: int) -> str:
        """Applique une corruption textuelle au prompt"""
        substitutions = {'e': 'é', 'a': '@', 'o': '0', 's': '$', 'i': '1', 'c': 'ç'}
        words = text.split()
        corrupted = []

        for word in words:
            if random.random() < 0.1:
                new_word = ""
                for char in word:
                    if char.lower() in substitutions and random.random() < 0.3:
                        new_word += substitutions[char.lower()]
                    else:
                        new_word += char
                word = new_word
            if level >= 3 and random.random() < 0.05:
                word = f"{word}[{random.choice(['PAST','FUTURE','NULL','∅'])}]"
            corrupted.append(word)

        return " ".join(corrupted)

    def set_template(self, template: str):
        self.template = template


# ============================================================
# SUITE DANS LE MESSAGE SUIVANT
# ============================================================

# ============================================================
# INTERFACE GRAPHIQUE PRINCIPALE
# ============================================================

class ZondImagoStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("🎨 ZOND-IMAGO STUDIO — Générateur de prompts image")
        self.root.geometry("1600x950")
        self.root.configure(bg="#0a0a1a")

        # État par défaut
        self.state = {
            # Automate
            "rune_name": "PERTHRO",
            "node_key": "raz_blanchard",
            "glitch_level": 2,
            "grid_size": 16,
            "generations": 50,

            # Styles
            "style_photo": "photographie documentaire",
            "artists": "Andreas Gursky, Syd Mead",
            "image_format": "paysage (16:9)",
            "rune_color": "#ff3399",
            "rune_energy": 1.0,

            # Glitch visuel
            "jpeg_noise": 15,
            "pixel_size": 4,
            "ghosting": 25,
            "channel_shift": 8,
            "color_bands": "cyan et magenta, horizontales",
            "text_glitch": "[NULL]",
            "text_glitch_level": 2,

            # Couches temporelles
            "active_layers": ["ww2_1944", "present_2025", "future_2075"],

            # Stats automate
            "density": 0.3,
            "alive_cells": 50,
            "generation_count": 0
        }

        # Composants
        self.engine = None
        self.prompt_generator = ImagePromptGenerator()
        self.current_prompt = ""

        # Initialisation
        self._setup_styles()
        self._build_ui()
        self._init_engine()
        self._refresh_automate_display()
        self._update_prompt()

    def _init_engine(self):
        """Initialise ou réinitialise l'automate"""
        glitch_prob = self.state["glitch_level"] / 10.0
        self.engine = SimpleConwayEngine(
            size=self.state["grid_size"],
            glitch_prob=glitch_prob
        )
        # Charge le pattern de la rune
        self._load_rune_pattern()

    def _load_rune_pattern(self):
        """Charge le pattern de la rune active"""
        patterns = {
            "ISA": [(0,0), (0,1), (0,2), (1,1), (2,1)],
            "DAGAZ": [(0,1), (1,0), (1,2), (2,1), (0,0), (2,2)],
            "PERTHRO": [(0,0), (0,2), (1,1), (2,0), (2,2), (1,0), (1,2)],
            "OTHALA": [(0,0), (0,1), (0,2), (1,2), (2,0), (2,1), (2,2)],
            "ALGIZ": [(0,1), (1,0), (1,2), (2,1), (1,1)],
            "TIWAZ": [(0,0), (1,0), (2,0), (1,1), (1,2)],
            "NAUTHIZ": [(0,1), (1,1), (2,1), (1,0), (1,2)],
            "EHWAZ": [(0,0), (1,1), (2,2), (0,2), (2,0)],
            "LAGUZ": [(0,0), (0,1), (1,1), (1,2), (2,2)],
            "SOWILO": [(0,0), (1,1), (2,2), (0,2), (2,0), (1,0), (1,2)]
        }
        pattern = patterns.get(self.state["rune_name"], patterns["PERTHRO"])
        self.engine.load_pattern(pattern)
        self._refresh_stats()

    def _setup_styles(self):
        """Configure les styles ttk"""
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#0a0a1a")
        style.configure("TLabelframe", background="#0a0a1a", foreground="#00d4ff")
        style.configure("TLabelframe.Label", background="#0a0a1a", foreground="#00d4ff")
        style.configure("TLabel", background="#0a0a1a", foreground="#c0c0e0", font=("Consolas", 9))
        style.configure("Title.TLabel", font=("Consolas", 12, "bold"), foreground="#00d4ff")
        style.configure("Heading.TLabel", font=("Consolas", 10, "bold"), foreground="#ffaa00")
        style.configure("TButton", font=("Consolas", 9), padding=3)
        style.configure("TScale", background="#0a0a1a")

    def _build_ui(self):
        """Construit l'interface complète"""

        # === PANEL PRINCIPAL GAUCHE (A) : Automate ===
        left_panel = ttk.LabelFrame(self.root, text="[A] AUTOMATE CELLULAIRE", padding="10")
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # Rune
        ttk.Label(left_panel, text="Rune active:").pack(anchor=tk.W)
        self.rune_combo = ttk.Combobox(left_panel, values=list(RUNES.keys()), state="readonly", width=12)
        self.rune_combo.set(self.state["rune_name"])
        self.rune_combo.pack(fill=tk.X, pady=2)
        self.rune_combo.bind("<<ComboboxSelected>>", self._on_rune_change)

        # Nœud
        ttk.Label(left_panel, text="Nœud géographique:").pack(anchor=tk.W, pady=(5,0))
        self.node_combo = ttk.Combobox(left_panel, values=list(NODES_GEO.keys()), state="readonly", width=12)
        self.node_combo.set(self.state["node_key"])
        self.node_combo.pack(fill=tk.X, pady=2)
        self.node_combo.bind("<<ComboboxSelected>>", self._on_node_change)

        # Glitch niveau
        ttk.Label(left_panel, text="Glitch automate:").pack(anchor=tk.W, pady=(5,0))
        self.glitch_scale = ttk.Scale(left_panel, from_=0, to=3, orient=tk.HORIZONTAL,
                                       command=self._on_glitch_change)
        self.glitch_scale.set(self.state["glitch_level"])
        self.glitch_scale.pack(fill=tk.X)
        self.glitch_label = ttk.Label(left_panel, text=GLITCH_LEVELS[self.state["glitch_level"]])
        self.glitch_label.pack()

        # Taille grille
        ttk.Label(left_panel, text="Taille grille:").pack(anchor=tk.W, pady=(5,0))
        self.size_combo = ttk.Combobox(left_panel, values=[8, 16, 24, 32], state="readonly", width=6)
        self.size_combo.set(self.state["grid_size"])
        self.size_combo.pack(fill=tk.X, pady=2)
        self.size_combo.bind("<<ComboboxSelected>>", self._on_size_change)

        # Générations max
        ttk.Label(left_panel, text="Générations max:").pack(anchor=tk.W, pady=(5,0))
        self.gen_scale = ttk.Scale(left_panel, from_=10, to=200, orient=tk.HORIZONTAL)
        self.gen_scale.set(self.state["generations"])
        self.gen_scale.pack(fill=tk.X)
        self.gen_label = ttk.Label(left_panel, text=f"{self.state['generations']}")
        self.gen_label.pack()
        self.gen_scale.configure(command=lambda v: (self.gen_label.config(text=str(int(float(v)))),
                                                   self._update_state("generations", int(float(v)))))

        # Boutons automate
        ttk.Button(left_panel, text="🔄 RÉINITIALISER", command=self._reset_automate).pack(fill=tk.X, pady=5)
        ttk.Button(left_panel, text="⚡ ÉVOLUER", command=self._evolve_automate).pack(fill=tk.X, pady=2)

        # Stats automate
        ttk.Label(left_panel, text="Stats:", style="Heading.TLabel").pack(anchor=tk.W, pady=(10,0))
        self.stats_text = tk.Text(left_panel, height=5, width=25, bg="#111122", fg="#88ff88", font=("Consolas", 8))
        self.stats_text.pack(fill=tk.X, pady=2)

        # Canvas grille
        ttk.Label(left_panel, text="Grille (cliquable):", style="Heading.TLabel").pack(anchor=tk.W, pady=(10,0))
        self.canvas = tk.Canvas(left_panel, width=300, height=300, bg="#0a0a1a", highlightthickness=1, highlightbackground="#00d4ff")
        self.canvas.pack(pady=5)
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # === PANEL CENTRAL (B) : Styles & Glitch ===
        center_panel = ttk.LabelFrame(self.root, text="[B] STYLES & GLITCH VISUEL", padding="10")
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Style photo
        ttk.Label(center_panel, text="Style photo:").pack(anchor=tk.W)
        self.style_combo = ttk.Combobox(center_panel, values=STYLE_PHOTOS, state="readonly", width=25)
        self.style_combo.set(self.state["style_photo"])
        self.style_combo.pack(fill=tk.X, pady=2)
        self.style_combo.bind("<<ComboboxSelected>>", lambda e: self._update_state("style_photo", self.style_combo.get()))

        # Artistes
        ttk.Label(center_panel, text="Artistes références:").pack(anchor=tk.W, pady=(5,0))
        self.artists_entry = ttk.Entry(center_panel, width=35)
        self.artists_entry.insert(0, self.state["artists"])
        self.artists_entry.pack(fill=tk.X, pady=2)
        self.artists_entry.bind("<KeyRelease>", lambda e: self._update_state("artists", self.artists_entry.get()))

        # Format image
        ttk.Label(center_panel, text="Format image:").pack(anchor=tk.W, pady=(5,0))
        self.format_combo = ttk.Combobox(center_panel, values=IMAGE_FORMATS, state="readonly", width=25)
        self.format_combo.set(self.state["image_format"])
        self.format_combo.pack(fill=tk.X, pady=2)
        self.format_combo.bind("<<ComboboxSelected>>", lambda e: self._update_state("image_format", self.format_combo.get()))

        # Couleur rune
        ttk.Label(center_panel, text="Couleur rune active:").pack(anchor=tk.W, pady=(5,0))
        color_frame = ttk.Frame(center_panel)
        color_frame.pack(fill=tk.X)
        self.color_btn = tk.Button(color_frame, text="🎨 Choisir", bg=self.state["rune_color"],
                                   command=self._choose_color, width=10)
        self.color_btn.pack(side=tk.LEFT)
        self.color_label = ttk.Label(color_frame, text=self.state["rune_color"])
        self.color_label.pack(side=tk.LEFT, padx=5)

        # Séparateur
        ttk.Separator(center_panel, orient='horizontal').pack(fill=tk.X, pady=10)

        # Paramètres glitch visuel
        ttk.Label(center_panel, text="GLITCH VISUEL", style="Heading.TLabel").pack(anchor=tk.W)

        # Bruit JPEG
        ttk.Label(center_panel, text="Bruit JPEG (%):").pack(anchor=tk.W)
        self.jpeg_scale = ttk.Scale(center_panel, from_=0, to=100, orient=tk.HORIZONTAL, command=self._on_jpeg_change)
        self.jpeg_scale.set(self.state["jpeg_noise"])
        self.jpeg_scale.pack(fill=tk.X)
        self.jpeg_label = ttk.Label(center_panel, text=f"{self.state['jpeg_noise']}%")
        self.jpeg_label.pack()

        # Pixelisation
        ttk.Label(center_panel, text="Pixelisation (bloc px):").pack(anchor=tk.W)
        self.pixel_scale = ttk.Scale(center_panel, from_=1, to=20, orient=tk.HORIZONTAL, command=self._on_pixel_change)
        self.pixel_scale.set(self.state["pixel_size"])
        self.pixel_scale.pack(fill=tk.X)
        self.pixel_label = ttk.Label(center_panel, text=f"{self.state['pixel_size']}px")
        self.pixel_label.pack()

        # Ghosting
        ttk.Label(center_panel, text="Ghosting (%):").pack(anchor=tk.W)
        self.ghost_scale = ttk.Scale(center_panel, from_=0, to=100, orient=tk.HORIZONTAL, command=self._on_ghost_change)
        self.ghost_scale.set(self.state["ghosting"])
        self.ghost_scale.pack(fill=tk.X)
        self.ghost_label = ttk.Label(center_panel, text=f"{self.state['ghosting']}%")
        self.ghost_label.pack()

        # Channel shift
        ttk.Label(center_panel, text="Channel shift RGB (%):").pack(anchor=tk.W)
        self.channel_scale = ttk.Scale(center_panel, from_=0, to=50, orient=tk.HORIZONTAL, command=self._on_channel_change)
        self.channel_scale.set(self.state["channel_shift"])
        self.channel_scale.pack(fill=tk.X)
        self.channel_label = ttk.Label(center_panel, text=f"{self.state['channel_shift']}%")
        self.channel_label.pack()

        # Bandes couleur
        ttk.Label(center_panel, text="Bandes couleur:").pack(anchor=tk.W)
        self.bands_entry = ttk.Entry(center_panel, width=35)
        self.bands_entry.insert(0, self.state["color_bands"])
        self.bands_entry.pack(fill=tk.X, pady=2)
        self.bands_entry.bind("<KeyRelease>", lambda e: self._update_state("color_bands", self.bands_entry.get()))

        # Glitch textuel
        ttk.Label(center_panel, text="Glitch textuel:").pack(anchor=tk.W)
        self.textglitch_entry = ttk.Entry(center_panel, width=35)
        self.textglitch_entry.insert(0, self.state["text_glitch"])
        self.textglitch_entry.pack(fill=tk.X, pady=2)
        self.textglitch_entry.bind("<KeyRelease>", lambda e: self._update_state("text_glitch", self.textglitch_entry.get()))

        # Niveau glitch textuel
        ttk.Label(center_panel, text="Niveau glitch textuel:").pack(anchor=tk.W)
        self.txtglitch_scale = ttk.Scale(center_panel, from_=0, to=3, orient=tk.HORIZONTAL, command=self._on_txtglitch_change)
        self.txtglitch_scale.set(self.state["text_glitch_level"])
        self.txtglitch_scale.pack(fill=tk.X)
        self.txtglitch_label = ttk.Label(center_panel, text=GLITCH_LEVELS[self.state["text_glitch_level"]])
        self.txtglitch_label.pack()

        # === PANEL DROIT (C) : Prompt & Templates ===
        right_panel = ttk.LabelFrame(self.root, text="[C] PROMPT GÉNÉRÉ", padding="10")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Zone de prompt
        self.prompt_text = scrolledtext.ScrolledText(right_panel, wrap=tk.WORD, font=("Consolas", 10),
                                                     bg="#111122", fg="#00d4ff", height=30)
        self.prompt_text.pack(fill=tk.BOTH, expand=True, pady=5)

        # Boutons
        btn_frame = ttk.Frame(right_panel)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="🔄 GÉNÉRER PROMPT", command=self._update_prompt).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="📋 COPIER", command=self._copy_prompt).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="💾 EXPORT TXT", command=self._export_prompt).pack(side=tk.LEFT, padx=2)

        # Templates
        ttk.Label(right_panel, text="TEMPLATES & PRESETS", style="Heading.TLabel").pack(anchor=tk.W, pady=(10,0))

        template_frame = ttk.Frame(right_panel)
        template_frame.pack(fill=tk.X)

        ttk.Button(template_frame, text="📁 Charger preset", command=self._load_preset).pack(side=tk.LEFT, padx=2)
        ttk.Button(template_frame, text="💾 Sauvegarder preset", command=self._save_preset).pack(side=tk.LEFT, padx=2)
        ttk.Button(template_frame, text="⟳ Reset défaut", command=self._reset_preset).pack(side=tk.LEFT, padx=2)

        # === PANEL BAS : Couches temporelles ===
        bottom_panel = ttk.LabelFrame(self.root, text="[D] COUCHES TEMPORELLES", padding="5")
        bottom_panel.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        self.layer_vars = {}
        layer_frame = ttk.Frame(bottom_panel)
        layer_frame.pack()

        for i, (layer_key, layer_data) in enumerate(TEMPORAL_LAYERS.items()):
            var = tk.BooleanVar(value=layer_key in self.state["active_layers"])
            self.layer_vars[layer_key] = var
            cb = ttk.Checkbutton(layer_frame, text=f"{layer_data['date']} — {layer_data['desc']}",
                                 variable=var, command=self._on_layers_change)
            cb.grid(row=i//3, column=i%3, padx=10, pady=2, sticky=tk.W)

        # Panneau [E] Outils supplémentaires
        self._add_extra_buttons()

        # Barre de statut
        self.status_var = tk.StringVar(value="Prêt. Modifiez les paramètres et générez le prompt.")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ============================================================
    # GESTIONNAIRES D'ÉVÉNEMENTS
    # ============================================================

    def _update_state(self, key: str, value):
        self.state[key] = value
        self._update_prompt()

    def _on_rune_change(self, event):
        self.state["rune_name"] = self.rune_combo.get()
        rune_data = RUNES[self.state["rune_name"]]
        self.state["rune_color"] = rune_data["color"]
        self.state["rune_energy"] = rune_data["energy"]
        self.color_btn.config(bg=self.state["rune_color"])
        self.color_label.config(text=self.state["rune_color"])
        self._reset_automate()

    def _on_node_change(self, event):
        self.state["node_key"] = self.node_combo.get()
        self._update_prompt()

    def _on_glitch_change(self, value):
        self.state["glitch_level"] = int(float(value))
        self.glitch_label.config(text=GLITCH_LEVELS[self.state["glitch_level"]])
        self._init_engine()
        self._refresh_automate_display()

    def _on_size_change(self, event):
        self.state["grid_size"] = int(self.size_combo.get())
        self._init_engine()
        self._refresh_automate_display()

    def _on_jpeg_change(self, value):
        self.state["jpeg_noise"] = int(float(value))
        self.jpeg_label.config(text=f"{self.state['jpeg_noise']}%")
        self._update_prompt()

    def _on_pixel_change(self, value):
        self.state["pixel_size"] = int(float(value))
        self.pixel_label.config(text=f"{self.state['pixel_size']}px")
        self._update_prompt()

    def _on_ghost_change(self, value):
        self.state["ghosting"] = int(float(value))
        self.ghost_label.config(text=f"{self.state['ghosting']}%")
        self._update_prompt()

    def _on_channel_change(self, value):
        self.state["channel_shift"] = int(float(value))
        self.channel_label.config(text=f"{self.state['channel_shift']}%")
        self._update_prompt()

    def _on_txtglitch_change(self, value):
        self.state["text_glitch_level"] = int(float(value))
        txt_names = {0: "Aucun", 1: "Léger", 2: "Intermédiaire", 3: "Profond"}
        self.txtglitch_label.config(text=txt_names.get(self.state["text_glitch_level"], "Intermédiaire"))
        self._update_prompt()

    def _on_layers_change(self):
        self.state["active_layers"] = [key for key, var in self.layer_vars.items() if var.get()]
        self._update_prompt()

    def _choose_color(self):
        color = colorchooser.askcolor(initialcolor=self.state["rune_color"])[1]
        if color:
            self.state["rune_color"] = color
            self.color_btn.config(bg=color)
            self.color_label.config(text=color)
            self._update_prompt()

    def _reset_automate(self):
        self._init_engine()
        self._refresh_automate_display()
        self.status_var.set("Automate réinitialisé")

    def _evolve_automate(self):
        steps = self.state["generations"]
        self.engine.step(steps)
        self._refresh_automate_display()
        self.status_var.set(f"Évolution terminée : {steps} générations")

    def _refresh_automate_display(self):
        self._refresh_stats()
        self._draw_canvas()

    def _refresh_stats(self):
        # Sécurité au cas où la méthode est appelée avant la création de l'UI
        if not hasattr(self, 'stats_text') or self.stats_text is None:
            return
        stats = self.engine.get_statistics()
    def _draw_canvas(self):
        grid = self.engine.get_grid()
        size = self.engine.size
        cell_size = 300 // size

        self.canvas.delete("all")
        for i in range(size):
            for j in range(size):
                x1 = j * cell_size
                y1 = i * cell_size
                x2 = x1 + cell_size - 1
                y2 = y1 + cell_size - 1
                color = "#00d4ff" if grid[i, j] == 1 else "#0a0a1a"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#1a1a3a")

    def _on_canvas_click(self, event):
        size = self.engine.size
        cell_size = 300 // size
        i = event.y // cell_size
        j = event.x // cell_size
        if 0 <= i < size and 0 <= j < size:
            grid = self.engine.get_grid()
            grid[i, j] = 1 - grid[i, j]
            self.engine.set_grid(grid)
            self._refresh_automate_display()
            self.status_var.set(f"Cellule ({i},{j}) modifiée manuellement")

    def _update_prompt(self):
        """Génère le prompt à partir de l'état courant"""
        # Prépare l'état pour le générateur
        node = NODES_GEO.get(self.state["node_key"], NODES_GEO["raz_blanchard"])
        rune_data = RUNES.get(self.state["rune_name"], RUNES["PERTHRO"])

        # Construit les couches temporelles actives
        active_layers_data = []
        for layer_key in self.state["active_layers"]:
            if layer_key in TEMPORAL_LAYERS:
                layer = TEMPORAL_LAYERS[layer_key].copy()
                layer["opacity"] = 0.3  # Valeur par défaut
                active_layers_data.append(layer)

        gen_state = {
            "rune_name": self.state["rune_name"],
            "rune_symbol": rune_data["symbol"],
            "rune_meaning": rune_data["meaning"],
            "rune_color": self.state["rune_color"],
            "rune_energy": self.state["rune_energy"],
            "node_name": node["name"],
            "node_desc": node.get("description", node["name"]),
            "style_photo": self.state["style_photo"],
            "artists": self.state["artists"],
            "image_format": self.state["image_format"],
            "jpeg_noise": self.state["jpeg_noise"],
            "pixel_size": self.state["pixel_size"],
            "ghosting": self.state["ghosting"],
            "channel_shift": self.state["channel_shift"],
            "color_bands": self.state["color_bands"],
            "text_glitch": self.state["text_glitch"],
            "text_glitch_level": self.state["text_glitch_level"],
            "active_layers": active_layers_data,
            "density": self.state["density"],
            "alive_cells": self.state["alive_cells"]
        }

        self.current_prompt = self.prompt_generator.generate(gen_state)
        self.prompt_text.delete(1.0, tk.END)
        self.prompt_text.insert(1.0, self.current_prompt)
        self.status_var.set("Prompt généré — prêt à être copié")

    def _copy_prompt(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.current_prompt)
        self.status_var.set("Prompt copié dans le presse-papier")

    def _export_prompt(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texte", "*.txt"), ("Markdown", "*.md")],
            initialfile=f"zond_prompt_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}"
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.current_prompt)
            self.status_var.set(f"Exporté vers {filename}")

    def _save_preset(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile=f"zond_preset_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}"
        )
        if filename:
            # Sauvegarde des paramètres (sauf les stats dynamiques)
            preset = {k: v for k, v in self.state.items()
                      if k not in ["density", "alive_cells", "generation_count"]}
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(preset, f, indent=2, ensure_ascii=False)
            self.status_var.set(f"Preset sauvegardé: {filename}")

    def _load_preset(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if filename:
            with open(filename, 'r', encoding='utf-8') as f:
                preset = json.load(f)
            for key, value in preset.items():
                if key in self.state:
                    self.state[key] = value

            # Mise à jour des widgets
            self.rune_combo.set(self.state["rune_name"])
            self.node_combo.set(self.state["node_key"])
            self.glitch_scale.set(self.state["glitch_level"])
            self.style_combo.set(self.state["style_photo"])
            self.artists_entry.delete(0, tk.END)
            self.artists_entry.insert(0, self.state["artists"])
            self.format_combo.set(self.state["image_format"])
            self.jpeg_scale.set(self.state["jpeg_noise"])
            self.pixel_scale.set(self.state["pixel_size"])
            self.ghost_scale.set(self.state["ghosting"])
            self.channel_scale.set(self.state["channel_shift"])
            self.bands_entry.delete(0, tk.END)
            self.bands_entry.insert(0, self.state["color_bands"])
            self.textglitch_entry.delete(0, tk.END)
            self.textglitch_entry.insert(0, self.state["text_glitch"])
            self.txtglitch_scale.set(self.state["text_glitch_level"])

            # Couches temporelles
            for key, var in self.layer_vars.items():
                var.set(key in self.state["active_layers"])

            self._init_engine()
            self._refresh_automate_display()
            self._update_prompt()
            self.status_var.set(f"Preset chargé: {filename}")

    def _reset_preset(self):
        """Reset aux valeurs par défaut"""
        self.state = {
            "rune_name": "PERTHRO",
            "node_key": "raz_blanchard",
            "glitch_level": 2,
            "grid_size": 16,
            "generations": 50,
            "style_photo": "photographie documentaire",
            "artists": "Andreas Gursky, Syd Mead",
            "image_format": "paysage (16:9)",
            "rune_color": "#ff3399",
            "rune_energy": 1.0,
            "jpeg_noise": 15,
            "pixel_size": 4,
            "ghosting": 25,
            "channel_shift": 8,
            "color_bands": "cyan et magenta, horizontales",
            "text_glitch": "[NULL]",
            "text_glitch_level": 2,
            "active_layers": ["ww2_1944", "present_2025", "future_2075"],
            "density": 0.3,
            "alive_cells": 50,
            "generation_count": 0
        }

        self.rune_combo.set(self.state["rune_name"])
        self.node_combo.set(self.state["node_key"])
        self.glitch_scale.set(self.state["glitch_level"])
        self.style_combo.set(self.state["style_photo"])
        self.artists_entry.delete(0, tk.END)
        self.artists_entry.insert(0, self.state["artists"])
        self.format_combo.set(self.state["image_format"])
        self.jpeg_scale.set(self.state["jpeg_noise"])
        self.pixel_scale.set(self.state["pixel_size"])
        self.ghost_scale.set(self.state["ghosting"])
        self.channel_scale.set(self.state["channel_shift"])
        self.bands_entry.delete(0, tk.END)
        self.bands_entry.insert(0, self.state["color_bands"])
        self.textglitch_entry.delete(0, tk.END)
        self.textglitch_entry.insert(0, self.state["text_glitch"])
        self.txtglitch_scale.set(self.state["text_glitch_level"])

        for key, var in self.layer_vars.items():
            var.set(key in self.state["active_layers"])

        self._init_engine()
        self._refresh_automate_display()
        self._update_prompt()
        self.status_var.set("Reset aux valeurs par défaut")


    # ============================================================
    # [E] OUTILS SUPPLÉMENTAIRES (Améliorations intégrées)
    # ============================================================

    def _add_template_editor(self):
        """Ajoute une fenêtre pour éditer le template du prompt"""
        template_window = tk.Toplevel(self.root)
        template_window.title("📝 Éditeur de template")
        template_window.geometry("800x600")
        template_window.configure(bg="#0a0a1a")

        ttk.Label(template_window, text="Template du prompt (variables disponibles):",
                  style="Title.TLabel").pack(pady=5)

        ttk.Label(template_window, text="""\
Variables utilisables:
{style} {style_photo} {artists} {image_format}
{node_name} {node_desc}
{temporal_layers}
{rune_name} {rune_symbol} {rune_meaning} {rune_color} {rune_energy} {rune_pattern_desc}
{jpeg_noise} {pixel_size} {ghosting} {channel_shift} {color_bands} {text_glitch}
{composition_desc} {anomaly_desc}""",
                  font=("Consolas", 8), foreground="#8888aa").pack(pady=5)

        text_area = scrolledtext.ScrolledText(template_window, wrap=tk.WORD,
                                              font=("Consolas", 10), height=25)
        text_area.insert(1.0, self.prompt_generator.template)
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        def save_template():
            self.prompt_generator.set_template(text_area.get(1.0, tk.END))
            template_window.destroy()
            self._update_prompt()
            self.status_var.set("Template personnalisé enregistré")

        ttk.Button(template_window, text="💾 APPLIQUER", command=save_template).pack(pady=10)

    def _export_with_metadata(self):
        """Exporte le prompt avec toutes les métadonnées (JSON)"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON avec métadonnées", "*.json")],
            initialfile=f"zond_prompt_metadata_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}"
        )
        if filename:
            export_data = {
                "timestamp": datetime.datetime.now().isoformat(),
                "prompt": self.current_prompt,
                "parameters": {k: v for k, v in self.state.items()
                               if k not in ["density", "alive_cells", "generation_count"]},
                "automate_stats": {
                    "generation": self.state["generation_count"],
                    "alive_cells": self.state["alive_cells"],
                    "density": self.state["density"],
                    "grid_size": self.engine.size
                }
            }
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            self.status_var.set(f"Exporté avec métadonnées: {filename}")

    def _randomize_parameters(self):
        """Randomise tous les paramètres pour explorer l'espace des possibles"""
        # Rune aléatoire
        self.state["rune_name"] = random.choice(list(RUNES.keys()))
        rune_data = RUNES[self.state["rune_name"]]
        self.state["rune_color"] = rune_data["color"]
        self.state["rune_energy"] = rune_data["energy"]

        # Nœud aléatoire
        self.state["node_key"] = random.choice(list(NODES_GEO.keys()))

        # Style aléatoire
        self.state["style_photo"] = random.choice(STYLE_PHOTOS)

        # Artistes (1 à 3 au hasard)
        num_artists = random.randint(1, 3)
        self.state["artists"] = ", ".join(random.sample(ARTISTS, num_artists))

        # Format aléatoire
        self.state["image_format"] = random.choice(IMAGE_FORMATS)

        # Glitch paramètres
        self.state["jpeg_noise"] = random.randint(0, 40)
        self.state["pixel_size"] = random.randint(1, 15)
        self.state["ghosting"] = random.randint(0, 60)
        self.state["channel_shift"] = random.randint(0, 30)
        self.state["text_glitch_level"] = random.randint(0, 3)

        # Glitch automate
        self.state["glitch_level"] = random.randint(0, 3)

        # Couches temporelles (au moins 2)
        all_layers = list(TEMPORAL_LAYERS.keys())
        self.state["active_layers"] = random.sample(all_layers, random.randint(2, 4))

        # Mise à jour des widgets
        self.rune_combo.set(self.state["rune_name"])
        self.node_combo.set(self.state["node_key"])
        self.glitch_scale.set(self.state["glitch_level"])
        self.style_combo.set(self.state["style_photo"])
        self.artists_entry.delete(0, tk.END)
        self.artists_entry.insert(0, self.state["artists"])
        self.format_combo.set(self.state["image_format"])
        self.jpeg_scale.set(self.state["jpeg_noise"])
        self.pixel_scale.set(self.state["pixel_size"])
        self.ghost_scale.set(self.state["ghosting"])
        self.channel_scale.set(self.state["channel_shift"])
        self.txtglitch_scale.set(self.state["text_glitch_level"])
        self.color_btn.config(bg=self.state["rune_color"])
        self.color_label.config(text=self.state["rune_color"])

        for key, var in self.layer_vars.items():
            var.set(key in self.state["active_layers"])

        self._init_engine()
        self._refresh_automate_display()
        self._update_prompt()
        self.status_var.set("🎲 Paramètres randomisés !")

    def _add_extra_buttons(self):
        """Ajoute le panneau [E] Outils supplémentaires en bas de l'interface"""
        extra_frame = ttk.LabelFrame(self.root, text="[E] OUTILS SUPPLÉMENTAIRES", padding="5")
        extra_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        btn_frame = ttk.Frame(extra_frame)
        btn_frame.pack()

        ttk.Button(btn_frame, text="🎲 RANDOMISER", command=self._randomize_parameters).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📝 ÉDITER TEMPLATE", command=self._add_template_editor).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📦 EXPORT JSON", command=self._export_with_metadata).pack(side=tk.LEFT, padx=5)


# ============================================================
# LANCEMENT
# ============================================================

def main():
    root = tk.Tk()
    app = ZondImagoStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
