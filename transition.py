"""
transition.py
Fonction de transition "LLM interne" — simule la réponse d'un LLM
comme une transformation de l'automate cellulaire.
Inspiré par :
- La théorie de l'information de Landauer (principe de Landauer)
- Les réseaux de neurones symboliques de Smolensky
- Les systèmes dynamiques de réécriture de Wolfram
- La notion de "poids" de Hofstadter dans les systèmes autoréférentiels
"""

import numpy as np
import random
import hashlib
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import re


@dataclass
class TransitionRule:
    """Une règle de transition symbolique"""
    name: str
    pattern: np.ndarray  # Motif à reconnaître
    replacement: np.ndarray  # Motif de remplacement
    weight: float  # Poids de la règle (probabilité d'application)
    condition: Optional[str] = None  # Condition textuelle


class TransitionFunction:
    """
    Simule la "réponse" d'un LLM comme une transformation de l'automate.
    
    Principe :
    - L'attracteur (grille stable) est interprété comme un "état de conscience"
    - Le prompt est un "signal" qui perturbe cet état
    - La réponse est la nouvelle grille après application de règles symboliques
    - Δ mesure la distance entre les deux états (complexité de Kolmogorov)
    
    Contrairement à un vrai LLM, cette fonction est :
    - Déterministe (à un bruit près)
    - Symbolique (règles explicites)
    - Interprétable (on peut comprendre pourquoi elle répond comme elle le fait)
    """
    
    def __init__(self):
        self.rules = self._init_rules()
        self.noise_level = 0.05  # Bruit de fond (glitch)
        self.memory = []  # Mémoire des dernières transitions
    
    def _init_rules(self) -> List[TransitionRule]:
        """Initialise les règles de transition symboliques"""
        rules = []
        
        # Règle 1 : Densité → relaxation (tendance vers équilibre)
        rules.append(TransitionRule(
            name="relaxation",
            pattern=np.array([[1, 1], [1, 1]]),  # Bloc 2x2 plein
            replacement=np.array([[1, 0], [0, 1]]),  # Motif en damier
            weight=0.8,
            condition="high_density"
        ))
        
        # Règle 2 : Oscillation → stabilisation
        rules.append(TransitionRule(
            name="stabilisation",
            pattern=np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]]),  # Glider
            replacement=np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]]),  # Point fixe
            weight=0.6,
            condition="oscillating"
        ))
        
        # Règle 3 : Propagation runique (ISA gèle, DAGAZ réveille)
        rules.append(TransitionRule(
            name="runic_propagation",
            pattern=np.array([[2]]),  # Rune ISA (valeur 2)
            replacement=np.array([[0]]),  # Gèle → mort
            weight=0.7,
            condition="runic_isa"
        ))
        
        rules.append(TransitionRule(
            name="runic_awakening",
            pattern=np.array([[3]]),  # Rune DAGAZ (valeur 3)
            replacement=np.array([[1]]),  # Réveille → vie
            weight=0.7,
            condition="runic_dagaz"
        ))
        
        # Règle 4 : Création de motifs fractaux (auto-similarité)
        rules.append(TransitionRule(
            name="fractal_expansion",
            pattern=np.array([[1, 0], [0, 1]]),  # Damier
            replacement=np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1]]),  # Sierpinski-like
            weight=0.5,
            condition="fractal_like"
        ))
        
        # Règle 5 : Annihilation par paires (conway classique)
        rules.append(TransitionRule(
            name="annihilation",
            pattern=np.array([[1, 1]]),  # Deux voisins
            replacement=np.array([[0, 0]]),  # Meurent
            weight=0.9,
            condition="high_density"
        ))
        
        # Règle 6 : Émergence de mémoire (répétition de motifs)
        rules.append(TransitionRule(
            name="memory_echo",
            pattern=None,  # Pattern dynamique basé sur la mémoire
            replacement=None,
            weight=0.4,
            condition="memory_effect"
        ))
        
        return rules
    
    def _hash_prompt(self, prompt: str) -> int:
        """Convertit un prompt en seed pour la transformation"""
        return int(hashlib.md5(prompt.encode()).hexdigest()[:8], 16)
    
    def _extract_keywords(self, prompt: str) -> Dict[str, float]:
        """
        Extrait des mots-clés du prompt avec leurs poids.
        Ces mots-clés influencent la transformation.
        """
        keywords = {
            "gel": 0.0, "glace": 0.0, "arrêt": 0.0,  # ISA
            "aube": 0.0, "transition": 0.0, "révélation": 0.0,  # DAGAZ
            "hasard": 0.0, "sort": 0.0, "mystère": 0.0,  # PERTHRO
            "mémoire": 0.0, "héritage": 0.0, "ancrage": 0.0,  # OTHALA
            "protection": 0.0, "défense": 0.0,  # ALGIZ
            "superposition": 0.0, "couche": 0.0, "temporelle": 0.0,
            "fractal": 0.0, "holographique": 0.0, "computationnel": 0.0,
            "anomalie": 0.0, "inexpliqué": 0.0
        }
        
        prompt_lower = prompt.lower()
        for kw in keywords:
            if kw in prompt_lower:
                # Poids proportionnel à la fréquence
                keywords[kw] = prompt_lower.count(kw) / max(1, len(prompt_lower.split()))
        
        return keywords
    
    def _apply_rule(self, grid: np.ndarray, rule: TransitionRule, 
                    position: Tuple[int, int]) -> Optional[np.ndarray]:
        """
        Applique une règle à une position donnée.
        Retourne la nouvelle grille modifiée, ou None si la règle ne s'applique pas.
        """
        size = grid.shape[0]
        i, j = position
        pattern_h, pattern_w = rule.pattern.shape if rule.pattern is not None else (0, 0)
        
        if pattern_h == 0 or pattern_w == 0:
            return None
        
        # Vérifie si le pattern correspond
        if i + pattern_h > size or j + pattern_w > size:
            return None
        
        subgrid = grid[i:i+pattern_h, j:j+pattern_w]
        if not np.array_equal(subgrid, rule.pattern):
            return None
        
        # Applique le remplacement
        new_grid = grid.copy()
        repl_h, repl_w = rule.replacement.shape
        new_grid[i:i+repl_h, j:j+repl_w] = rule.replacement
        
        return new_grid
    
    def _prompt_influence(self, grid: np.ndarray, keywords: Dict[str, float]) -> np.ndarray:
        """
        Modifie la grille en fonction des mots-clés du prompt.
        Chaque mot-clé active une transformation spécifique.
        """
        new_grid = grid.copy()
        size = grid.shape[0]
        
        # Influence du mot "gel" (ISA) → réduit l'activité
        if keywords.get("gel", 0) + keywords.get("glace", 0) > 0.01:
            freeze_intensity = min(0.5, keywords["gel"] + keywords["glace"])
            mask = np.random.random((size, size)) < freeze_intensity
            new_grid[mask] = 0  # Gèle les cellules
        
        # Influence du mot "transition" (DAGAZ) → augmente l'activité
        if keywords.get("transition", 0) + keywords.get("révélation", 0) > 0.01:
            awaken_intensity = min(0.5, keywords["transition"] + keywords["révélation"])
            mask = np.random.random((size, size)) < awaken_intensity
            new_grid[mask] = 1  # Réveille les cellules
        
        # Influence du mot "hasard" (PERTHRO) → randomisation locale
        if keywords.get("hasard", 0) + keywords.get("sort", 0) > 0.02:
            chaos_intensity = min(0.3, keywords["hasard"] + keywords["sort"])
            for _ in range(int(chaos_intensity * 50)):
                i, j = np.random.randint(0, size, 2)
                new_grid[i, j] = np.random.randint(0, 2)
        
        # Influence du mot "fractal" → création d'auto-similarité
        if keywords.get("fractal", 0) > 0.01:
            fractal_intensity = keywords["fractal"]
            # Duplique un quadrant sur les autres
            quarter = size // 2
            pattern = new_grid[:quarter, :quarter]
            for i in range(0, size, quarter):
                for j in range(0, size, quarter):
                    if i < size and j < size:
                        h = min(quarter, size - i)
                        w = min(quarter, size - j)
                        new_grid[i:i+h, j:j+w] = pattern[:h, :w]
        
        # Influence du mot "superposition" → mélange des états
        if keywords.get("superposition", 0) + keywords.get("couche", 0) > 0.02:
            # Crée un état de superposition (moyenne pondérée)
            superposition = np.random.random((size, size)) < 0.5
            new_grid = np.where(superposition, new_grid, 1 - new_grid)
        
        return new_grid
    
    def _apply_noise(self, grid: np.ndarray, level: int) -> np.ndarray:
        """Applique du bruit (glitch) à la grille"""
        if level <= 0:
            return grid
        
        noise_prob = 0.02 * level
        new_grid = grid.copy()
        size = grid.shape[0]
        
        mask = np.random.random((size, size)) < noise_prob
        new_grid[mask] = np.random.randint(0, 2, size=np.sum(mask))
        
        return new_grid
    
    def _apply_memory_effect(self, grid: np.ndarray) -> np.ndarray:
        """
        Applique un effet de mémoire : les motifs apparus récemment
        ont plus de chance de réapparaître.
        """
        if len(self.memory) < 3:
            return grid
        
        # Récupère les motifs fréquents de la mémoire
        recent = self.memory[-5:]
        
        # Comptage des motifs 2x2 fréquents
        pattern_counts = {}
        size = grid.shape[0]
        
        for mem_grid in recent:
            for i in range(size - 1):
                for j in range(size - 1):
                    pattern = tuple(mem_grid[i:i+2, j:j+2].flatten())
                    pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
        
        # Applique les motifs fréquents
        new_grid = grid.copy()
        for pattern, count in pattern_counts.items():
            if count >= 3:  # Motif très fréquent
                # Cherche un endroit où l'injecter
                for _ in range(3):
                    i = np.random.randint(0, size - 1)
                    j = np.random.randint(0, size - 1)
                    new_grid[i:i+2, j:j+2] = np.array(pattern).reshape(2, 2)
        
        return new_grid
    
    def apply(self, attractor: np.ndarray, prompt: str, glitch_level: int = 2) -> np.ndarray:
        """
        Applique la fonction de transition.
        
        Arguments:
            attractor: Grille d'entrée (état avant réponse)
            prompt: Prompt textuel (influence la transformation)
            glitch_level: Niveau de bruit (0-3)
        
        Retourne:
            Nouvelle grille (état après réponse)
        """
        # Copie de travail
        new_grid = attractor.copy()
        size = attractor.shape[0]
        
        # Extraction des mots-clés du prompt
        keywords = self._extract_keywords(prompt)
        prompt_hash = self._hash_prompt(prompt)
        random.seed(prompt_hash)
        np.random.seed(prompt_hash)
        
        # Application des règles symboliques
        for rule in self.rules:
            if random.random() > rule.weight:
                continue
            
            # Vérification de la condition
            if rule.condition:
                # Vérification simplifiée de la condition
                condition_met = False
                if rule.condition == "high_density" and np.mean(attractor) > 0.5:
                    condition_met = True
                elif rule.condition == "oscillating":
                    # Détection simplifiée d'oscillation
                    condition_met = (np.sum(attractor) % 2 == 0)
                elif rule.condition == "runic_isa" and np.any(attractor == 2):
                    condition_met = True
                elif rule.condition == "runic_dagaz" and np.any(attractor == 3):
                    condition_met = True
                elif rule.condition == "fractal_like":
                    # Auto-corrélation approximative
                    autocorr = np.corrcoef(attractor.flatten()[:-1], attractor.flatten()[1:])[0, 1]
                    condition_met = not np.isnan(autocorr) and autocorr > 0.5
                elif rule.condition == "memory_effect" and len(self.memory) > 2:
                    condition_met = True
                else:
                    condition_met = True  # Condition par défaut
                
                if not condition_met:
                    continue
            
            # Application de la règle à des positions aléatoires
            if rule.pattern is not None:
                attempts = min(10, size)
                for _ in range(attempts):
                    i = np.random.randint(0, size - rule.pattern.shape[0] + 1)
                    j = np.random.randint(0, size - rule.pattern.shape[1] + 1)
                    result = self._apply_rule(new_grid, rule, (i, j))
                    if result is not None:
                        new_grid = result
        
        # Influence du prompt (mots-clés)
        new_grid = self._prompt_influence(new_grid, keywords)
        
        # Effet de mémoire
        new_grid = self._apply_memory_effect(new_grid)
        
        # Application du bruit (glitch)
        new_grid = self._apply_noise(new_grid, glitch_level)
        
        # Mise à jour de la mémoire
        self.memory.append(new_grid.copy())
        if len(self.memory) > 10:
            self.memory.pop(0)
        
        # Réinitialisation du seed
        random.seed()
        np.random.seed()
        
        return new_grid
    
    def explain_transition(self, attractor: np.ndarray, prompt: str, 
                           new_grid: np.ndarray) -> Dict:
        """
        Explique quelles règles ont été appliquées.
        Utile pour l'interprétabilité.
        """
        changes = np.sum(attractor != new_grid)
        change_rate = changes / (attractor.shape[0] * attractor.shape[1])
        
        keywords = self._extract_keywords(prompt)
        
        return {
            "changes": int(changes),
            "change_rate": float(change_rate),
            "active_keywords": {k: v for k, v in keywords.items() if v > 0},
            "memory_size": len(self.memory),
            "prompt_hash": self._hash_prompt(prompt)
        }


# Test rapide
if __name__ == "__main__":
    # Création d'un attracteur test
    attractor = np.zeros((16, 16), dtype=np.int8)
    # Ajout d'un motif dense
    attractor[4:12, 4:12] = 1
    # Ajout d'une rune ISA
    attractor[2, 2] = 2
    
    transition = TransitionFunction()
    
    print("=== Test de la fonction de transition ===\n")
    print(f"Attracteur initial: {np.sum(attractor)} cellules vivantes")
    
    prompt = "Le gel et la transition fractale. Superposition des couches temporelles."
    
    new_grid = transition.apply(attractor, prompt, glitch_level=2)
    
    print(f"Grille après réponse: {np.sum(new_grid)} cellules vivantes")
    print(f"Changements: {np.sum(attractor != new_grid)} cellules modifiées")
    
    explanation = transition.explain_transition(attractor, prompt, new_grid)
    print(f"\nExplication:")
    for key, value in explanation.items():
        print(f"  {key}: {value}")