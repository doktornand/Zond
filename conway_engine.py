"""
conway_engine.py
Automate cellulaire étendu (Game of Life + mémoire + runes + glitch)
Inspiré par Conway, Wolfram et la mémoire temporelle de Hofstadter.
"""

import numpy as np
import random
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
from enum import IntEnum


class CellState(IntEnum):
    """États possibles d'une cellule"""
    DEAD = 0
    ALIVE = 1
    RUNIC_ISA = 2      # État runique spécial (glace, gel)
    RUNIC_DAGAZ = 3    # Aube, transition
    RUNIC_PERTHRO = 4  # Sort, hasard
    RUNIC_OTHALA = 5   # Héritage, mémoire


@dataclass
class ConwayConfig:
    """Configuration de l'automate cellulaire"""
    size: int = 16
    memory_depth: int = 2      # Nombre de générations conservées en mémoire
    glitch_probability: float = 0.05  # Probabilité d'erreur aléatoire
    use_runes: bool = True     # Active les états runiques
    rule_birth: Tuple[int, ...] = (3,)           # Naissance avec exactement 3 voisins
    rule_survival: Tuple[int, ...] = (2, 3)      # Survie avec 2 ou 3 voisins
    rule_runic_trigger: int = 4                  # 4 voisins → transformation runique
    memory_influence: float = 0.3                # Poids de la mémoire sur la transition


class ConwayEngine:
    """
    Moteur d'automate cellulaire avec :
    - Règles de Conway standard étendues aux états runiques
    - Mémoire des générations précédentes (influence les transitions)
    - Glitch contrôlé (bruit algorithmique)
    - Injection de motifs runiques et géographiques
    """
    
    def __init__(self, config: ConwayConfig):
        self.config = config
        self.size = config.size
        self.memory_depth = config.memory_depth
        
        # Grille courante (matrice d'entiers)
        self.grid = np.zeros((self.size, self.size), dtype=np.int8)
        
        # Mémoire des générations récentes (pour influence temporelle)
        self.memory = []  # Liste de grilles des générations précédentes
        
        # Historique des signatures (pour détection attracteurs)
        self.signature_history = []
        
        # Compteur de générations
        self.generation = 0
        
        # Initialisation aléatoire légère (10% de cellules vivantes)
        self._random_seed(0.1)
    
    def _random_seed(self, density: float = 0.1):
        """Initialisation aléatoire avec une densité donnée"""
        for i in range(self.size):
            for j in range(self.size):
                if random.random() < density:
                    self.grid[i, j] = CellState.ALIVE
                else:
                    self.grid[i, j] = CellState.DEAD
    
    def load_pattern(self, pattern: List[Tuple[int, int]]):
        """
        Charge un motif dans la grille (coordonnées relatives)
        Le motif est centré sur la grille
        """
        center = self.size // 2
        for dx, dy in pattern:
            x = center + dx
            y = center + dy
            if 0 <= x < self.size and 0 <= y < self.size:
                self.grid[x, y] = CellState.ALIVE
    
    def inject_node(self, node_data: Dict, intensity: float = 0.5):
        """
        Injecte les caractéristiques d'un nœud géographique dans la grille
        Modifie la configuration locale autour des coordonnées du nœud
        """
        # Utilisation des coordonnées approximatives pour positionner l'injection
        # On convertit les coordonnées en indices de grille (hash simplifié)
        coords_str = node_data.get("coords", "49°44'N 1°55'O")
        
        # Hash simple pour déterminer une zone
        seed = sum(ord(c) for c in coords_str) % (self.size * self.size)
        center_x = (seed // self.size) % self.size
        center_y = seed % self.size
        
        # Rayon d'influence proportionnel à l'intensité
        radius = max(1, int(intensity * 5))
        
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                x = center_x + dx
                y = center_y + dy
                if 0 <= x < self.size and 0 <= y < self.size:
                    if random.random() < intensity:
                        # Activation ou transformation runique
                        if random.random() < 0.3 and self.config.use_runes:
                            rune_state = random.choice([
                                CellState.RUNIC_ISA,
                                CellState.RUNIC_DAGAZ,
                                CellState.RUNIC_PERTHRO
                            ])
                            self.grid[x, y] = rune_state
                        else:
                            self.grid[x, y] = CellState.ALIVE
    
    def get_grid(self) -> np.ndarray:
        """Retourne une copie de la grille courante"""
        return self.grid.copy()
    
    def load_grid(self, grid: np.ndarray):
        """Charge une grille externe"""
        self.grid = grid.copy()
    
    def get_state_signature(self) -> str:
        """
        Retourne une signature de l'état courant (pour détection attracteurs)
        Hash MD5 simplifié
        """
        import hashlib
        flat = self.grid.flatten().tobytes()
        return hashlib.md5(flat).hexdigest()
    
    def _count_neighbors(self, x: int, y: int, include_runic: bool = True) -> int:
        """
        Compte les voisins vivants (et optionnellement runiques)
        Règles étendues : les états runiques comptent comme vivants
        """
        count = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.size and 0 <= ny < self.size:
                    cell = self.grid[nx, ny]
                    if cell == CellState.ALIVE:
                        count += 1
                    elif include_runic and cell >= CellState.RUNIC_ISA:
                        count += 1
        return count
    
    def _get_memory_influence(self, x: int, y: int) -> float:
        """
        Calcule l'influence de la mémoire (générations précédentes)
        Retourne une valeur entre -1 et 1
        """
        if len(self.memory) < 2:
            return 0.0
        
        influence = 0.0
        weight = 1.0
        
        for past_grid in self.memory[-self.config.memory_depth:]:
            if past_grid[x, y] != CellState.DEAD:
                influence += weight
            weight *= 0.5  # Décroissance exponentielle
        
        # Normalisation
        if self.config.memory_depth > 0:
            influence = influence / (2.0 * (1 - 0.5**self.config.memory_depth))
        
        return influence * self.config.memory_influence
    
    def _apply_glitch(self, x: int, y: int) -> CellState:
        """
        Applique un glitch aléatoire (bruit algorithmique)
        Peut retourner un état différent de celui attendu
        """
        if random.random() > self.config.glitch_probability:
            return None  # Pas de glitch
        
        # Types de glitch
        glitch_type = random.choice([
            "flip",      # Inversion mort/vie
            "runic",     # Transformation runique
            "neighbor",  # Copie d'un voisin
            "random"     # État aléatoire
        ])
        
        if glitch_type == "flip":
            current = self.grid[x, y]
            if current == CellState.DEAD:
                return CellState.ALIVE
            elif current == CellState.ALIVE:
                return CellState.DEAD
            else:
                return current
        
        elif glitch_type == "runic":
            if self.config.use_runes:
                return random.choice([
                    CellState.RUNIC_ISA,
                    CellState.RUNIC_DAGAZ,
                    CellState.RUNIC_PERTHRO,
                    CellState.RUNIC_OTHALA
                ])
            return CellState.ALIVE
        
        elif glitch_type == "neighbor":
            # Cherche un voisin aléatoire
            for _ in range(10):
                dx, dy = random.choice([(-1,0),(1,0),(0,-1),(0,1)])
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.size and 0 <= ny < self.size:
                    return self.grid[nx, ny]
            return CellState.ALIVE
        
        else:  # random
            return random.choice([CellState.DEAD, CellState.ALIVE])
    
    def step(self) -> np.ndarray:
        """
        Exécute une génération de l'automate
        Retourne la nouvelle grille
        """
        # Sauvegarde de l'état courant dans la mémoire
        self.memory.append(self.grid.copy())
        if len(self.memory) > self.config.memory_depth:
            self.memory.pop(0)
        
        # Nouvelle grille
        new_grid = np.zeros((self.size, self.size), dtype=np.int8)
        
        for i in range(self.size):
            for j in range(self.size):
                neighbors = self._count_neighbors(i, j)
                current_state = self.grid[i, j]
                
                # Règle standard de Conway (étendue aux runiques)
                if current_state != CellState.DEAD:
                    # Survie
                    if neighbors in self.config.rule_survival:
                        new_state = current_state
                    else:
                        new_state = CellState.DEAD
                else:
                    # Naissance
                    if neighbors in self.config.rule_birth:
                        new_state = CellState.ALIVE
                    else:
                        new_state = CellState.DEAD
                
                # Règle runique spéciale : transformation si exactement N voisins
                if self.config.use_runes and neighbors == self.config.rule_runic_trigger:
                    if current_state == CellState.ALIVE and random.random() < 0.3:
                        new_state = random.choice([
                            CellState.RUNIC_ISA,
                            CellState.RUNIC_DAGAZ,
                            CellState.RUNIC_PERTHRO
                        ])
                
                # Influence de la mémoire
                memory_influence = self._get_memory_influence(i, j)
                if abs(memory_influence) > 0.5:
                    if memory_influence > 0 and new_state == CellState.DEAD:
                        new_state = CellState.ALIVE
                    elif memory_influence < 0 and new_state != CellState.DEAD:
                        new_state = CellState.DEAD
                
                # Application du glitch
                glitched = self._apply_glitch(i, j)
                if glitched is not None:
                    new_state = glitched
                
                new_grid[i, j] = new_state
        
        self.grid = new_grid
        self.generation += 1
        
        # Mise à jour de l'historique des signatures
        self.signature_history.append(self.get_state_signature())
        if len(self.signature_history) > 100:
            self.signature_history.pop(0)
        
        return self.grid.copy()
    
    def get_statistics(self) -> Dict:
        """Retourne des statistiques sur l'état courant"""
        alive = np.sum(self.grid >= CellState.ALIVE)
        runic = np.sum(self.grid >= CellState.RUNIC_ISA)
        
        return {
            "generation": self.generation,
            "alive_cells": int(alive),
            "runic_cells": int(runic),
            "density": float(alive) / (self.size * self.size),
            "memory_depth": len(self.memory)
        }
    
    def render_text(self) -> str:
        """Rendu textuel simple de la grille"""
        chars = {
            CellState.DEAD: "·",
            CellState.ALIVE: "█",
            CellState.RUNIC_ISA: "ᛁ",
            CellState.RUNIC_DAGAZ: "ᛞ",
            CellState.RUNIC_PERTHRO: "ᛈ",
            CellState.RUNIC_OTHALA: "ᛟ"
        }
        
        lines = []
        for i in range(self.size):
            line = "".join(chars.get(self.grid[i, j], "?") for j in range(self.size))
            lines.append(line)
        
        return "\n".join(lines)
    
    def reset(self):
        """Réinitialise l'automate"""
        self.grid.fill(CellState.DEAD)
        self.memory.clear()
        self.signature_history.clear()
        self.generation = 0
        self._random_seed(0.1)


# Test rapide (si exécuté directement)
if __name__ == "__main__":
    config = ConwayConfig(size=16, glitch_probability=0.05)
    engine = ConwayEngine(config)
    
    print("État initial:")
    print(engine.render_text())
    print(f"Statistiques: {engine.get_statistics()}")
    
    for _ in range(10):
        engine.step()
    
    print("\nAprès 10 générations:")
    print(engine.render_text())
    print(f"Statistiques: {engine.get_statistics()}")