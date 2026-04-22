#!/usr/bin/env python3
"""
Zond1c.py — Édition Autopoïétique
Automate cellulaire + complexité de Kolmogorov + prompts émergents
Dédié à Hofstadter, Stewart et Conway.
"""

import sys
import json
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import random
import time

# Modules internes
from conway_engine import ConwayEngine, ConwayConfig
from kolmogorov import KolmogorovEstimator
from rune_patterns import RunePatterns
from prompt_emergence import PromptEmergence
from transition import TransitionFunction


@dataclass
class ZondConfig:
    """Configuration principale de la sonde"""
    rune: str = "PERTHRO"
    node_key: str = "raz_blanchard"
    glitch_level: int = 2
    grid_size: int = 16
    generations_before_prompt: int = 100
    memory_depth: int = 2  # Couches temporelles de mémoire
    auto_mode: bool = False  # Mode automatique (boucle continue)


class Zond1c:
    """Sonde pour la Mousse Quantique - Version autopoïétique"""
    
    def __init__(self, config: Optional[ZondConfig] = None):
        self.config = config or ZondConfig()
        
        # Chargement des données géographiques
        self.nodes = self._load_nodes()
        
        # Initialisation des composants
        self.rune_patterns = RunePatterns(self.config.grid_size)
        self.prompt_emergence = PromptEmergence(self.nodes)
        self.transition = TransitionFunction()
        self.kolmogorov = KolmogorovEstimator()
        
        # État courant
        self.current_grid = None
        self.current_attractor = None
        self.current_prompt = ""
        self.history = []  # Historique des (grid, attractor, prompt, delta)
        
        # Initialisation de l'automate
        self._init_automaton()
    
    def _load_nodes(self) -> Dict:
        """Charge les données géographiques"""
        # Intégrées directement pour éviter fichier externe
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
                "geology": ["sable fin", "granitique"]
            },
            "jobourg": {
                "name": "Jobourg",
                "coords": "49°41'N 1°56'O",
                "megalith": "Menhir",
                "height": 8
            },
            "cap_hague": {
                "name": "Cap de La Hague",
                "coords": "49°44'N 1°57'O",
                "feature": "falaises",
                "height": 120
            }
        }
    
    def _init_automaton(self):
        """Initialise l'automate cellulaire avec rune + nœud"""
        # Pattern de base de la rune
        base_pattern = self.rune_patterns.get_pattern(self.config.rune)
        
        # Configuration de l'automate
        conway_config = ConwayConfig(
            size=self.config.grid_size,
            memory_depth=self.config.memory_depth,
            glitch_probability=self.config.glitch_level / 10.0,  # 0.0 à 0.3
            use_runes=True
        )
        
        self.engine = ConwayEngine(conway_config)
        
        # Injection du pattern runique
        self.engine.load_pattern(base_pattern)
        
        # Injection du nœud (modifie certaines cellules)
        node = self.nodes.get(self.config.node_key, self.nodes["raz_blanchard"])
        self.engine.inject_node(node, intensity=self.config.glitch_level / 5.0)
        
        self.current_grid = self.engine.get_grid()
    
    def evolve_to_attractor(self) -> Tuple[int, List]:
        """
        Fait évoluer l'automate jusqu'à atteindre un attracteur
        Retourne (nombre de générations, historique des états)
        """
        history = []
        generation = 0
        
        print(f"🧬 Évolution de l'automate (max {self.config.generations_before_prompt} générations)...")
        
        for gen in range(self.config.generations_before_prompt):
            self.engine.step()
            grid_state = self.engine.get_state_signature()
            history.append(grid_state)
            
            # Détection d'attracteur (cycle court)
            if gen > 10 and self._is_attractor(history):
                print(f"✨ Attracteur détecté à la génération {gen}")
                break
            
            generation = gen
        
        self.current_attractor = self.engine.get_grid()
        self.current_grid = self.current_attractor
        
        print(f"🏁 État final : génération {generation}")
        return generation, history
    
    def _is_attractor(self, history: List) -> bool:
        """Détecte si on est dans un cycle (attracteur)"""
        if len(history) < 10:
            return False
        # Vérifie si les 5 derniers états se répètent
        last_five = history[-5:]
        # Compte les occurrences dans l'historique récent
        count = 0
        for i in range(len(history) - 10, len(history) - 5):
            if history[i:i+5] == last_five:
                count += 1
        return count >= 2
    
    def generate_prompt(self) -> str:
        """Génère un prompt à partir de l'attracteur courant"""
        if self.current_attractor is None:
            raise ValueError("Aucun attracteur. Appelez evolve_to_attractor() d'abord.")
        
        self.current_prompt = self.prompt_emergence.attractor_to_prompt(
            self.current_attractor,
            self.config.node_key,
            self.config.rune,
            self.config.glitch_level
        )
        return self.current_prompt
    
    def compute_response(self, prompt: Optional[str] = None) -> Tuple[List, float]:
        """
        Calcule la "réponse" du LLM interne (transition de l'automate)
        Retourne (nouvelle_grille, delta)
        """
        if prompt is None:
            prompt = self.current_prompt
        
        # Applique la fonction de transition
        new_grid = self.transition.apply(
            self.current_attractor,
            prompt,
            self.config.glitch_level
        )
        
        # Calcule Δ = complexité de Kolmogorov de la différence
        delta = self.kolmogorov.distance(self.current_attractor, new_grid)
        
        return new_grid, delta
    
    def loop(self):
        """Boucle principale interactive"""
        print("\n" + "="*60)
        print("🔮 Zond1c — Sonde Autopoïétique")
        print("="*60)
        print(f"Rune : {self.config.rune}")
        print(f"Nœud : {self.nodes[self.config.node_key]['name']}")
        print(f"Glitch : {self.config.glitch_level}")
        print(f"Taille grille : {self.config.grid_size}×{self.config.grid_size}")
        print("="*60 + "\n")
        
        iteration = 0
        
        while True:
            print(f"\n--- Itération {iteration + 1} ---\n")
            
            # Étape 1 : Évolution vers attracteur
            gen_count, history = self.evolve_to_attractor()
            
            # Étape 2 : Génération du prompt
            prompt = self.generate_prompt()
            print("\n📝 PROMPT ÉMERGENT :")
            print("-" * 40)
            print(prompt)
            print("-" * 40)
            
            # Étape 3 : Calcul de la réponse et Δ
            new_grid, delta = self.compute_response()
            print(f"\n📊 Δ (complexité) = {delta:.4f}")
            
            # Étape 4 : Interprétation
            interpretation = self._interpret_delta(delta)
            print(f"💡 {interpretation}")
            
            # Étape 5 : Mise à jour de l'état
            self.engine.load_grid(new_grid)
            self.current_attractor = new_grid
            self.current_grid = new_grid
            
            # Historique
            self.history.append({
                "iteration": iteration,
                "generations": gen_count,
                "delta": delta,
                "prompt": prompt[:200] + "..." if len(prompt) > 200 else prompt,
                "interpretation": interpretation
            })
            
            # Étape 6 : Choix utilisateur
            if not self.config.auto_mode:
                choice = input("\n[q]uitter | [c]ontinuer | [s]auvegarder : ").strip().lower()
                if choice == 'q':
                    break
                elif choice == 's':
                    self.save_session()
            else:
                print("\n⏳ Mode auto : pause 2 secondes...")
                time.sleep(2)
            
            iteration += 1
    
    def _interpret_delta(self, delta: float) -> str:
        """Interprète le score Δ"""
        if delta < 0.2:
            return "Δ faible → réponse hautement prévisible (attracteur fort)"
        elif delta < 0.5:
            return "Δ modéré → réponse informée mais contrainte"
        elif delta < 0.8:
            return "Δ élevé → réponse créative, information nouvelle"
        else:
            return "Δ très élevé → rupture épistémique, quasi-incompressible"
    
    def save_session(self, filename: Optional[str] = None):
        """Sauvegarde la session"""
        if filename is None:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"zond1c_session_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                "config": {
                    "rune": self.config.rune,
                    "node": self.config.node_key,
                    "glitch": self.config.glitch_level,
                    "grid_size": self.config.grid_size
                },
                "history": self.history
            }, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Session sauvegardée dans {filename}")


def main():
    """Point d'entrée principal"""
    print("🔮 Zond1c — Sonde pour la Mousse Quantique")
    print("Version autopoïétique (Conway + Kolmogorov + Hofstadter)\n")
    
    # Configuration interactive
    try:
        rune = input(f"Rune [PERTHRO] : ").strip().upper()
        if not rune:
            rune = "PERTHRO"
        
        node = input(f"Nœud [raz_blanchard] : ").strip().lower()
        if not node:
            node = "raz_blanchard"
        
        glitch = input(f"Glitch (0-3) [2] : ").strip()
        glitch = int(glitch) if glitch else 2
        
        auto = input(f"Mode automatique ? (o/n) [n] : ").strip().lower()
        auto_mode = auto == 'o'
        
        config = ZondConfig(
            rune=rune,
            node_key=node,
            glitch_level=glitch,
            auto_mode=auto_mode
        )
        
        zond = Zond1c(config)
        zond.loop()
        
    except KeyboardInterrupt:
        print("\n\n👋 Interruption. À bientôt dans la mousse quantique.")
    except Exception as e:
        print(f"\n❌ Erreur : {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()