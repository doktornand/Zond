"""
rune_patterns.py
Encodage des runes en motifs de grille pour l'automate cellulaire.
Inspiré par les runes nordiques, les signes paléolithiques de von Petzinger,
et la sémiotique algorithmique.
"""

from typing import List, Tuple, Dict, Optional
import numpy as np
from dataclasses import dataclass


@dataclass
class RuneInfo:
    """Information sur une rune"""
    name: str
    symbol: str
    meaning: str
    pattern: List[Tuple[int, int]]  # Coordonnées relatives du motif
    energy: float  # 0-1, intensité de la rune
    element: str  # Terre, Eau, Feu, Air, Glace, Temps


class RunePatterns:
    """
    Gère l'encodage et le décodage des runes en motifs pour l'automate.
    Chaque rune correspond à un motif de cellules vivantes (pattern).
    """
    
    def __init__(self, grid_size: int = 16):
        self.grid_size = grid_size
        self.runes = self._init_runes()
        self.rune_to_pattern = self._build_pattern_map()
    
    def _init_runes(self) -> Dict[str, RuneInfo]:
        """Initialise la bibliothèque de runes"""
        return {
            "ISA": RuneInfo(
                name="ISA",
                symbol="ᛁᛊᚨ",
                meaning="Glace, gel, arrêt, potentiel figé",
                pattern=[(0,0), (0,1), (0,2), (1,1), (2,1)],
                energy=0.8,
                element="Glace"
            ),
            "DAGAZ": RuneInfo(
                name="DAGAZ",
                symbol="ᛞᚨᚷᚨᛉ",
                meaning="Aube, transition, révélation, percée",
                pattern=[(0,1), (1,0), (1,2), (2,1), (0,0), (2,2)],
                energy=0.9,
                element="Temps"
            ),
            "PERTHRO": RuneInfo(
                name="PERTHRO",
                symbol="ᛈᛖᚱᚦᚱᛟ",
                meaning="Sort, hasard, mystère, initiation",
                pattern=[(0,0), (0,2), (1,1), (2,0), (2,2), (1,0), (1,2)],
                energy=1.0,
                element="Hasard"
            ),
            "OTHALA": RuneInfo(
                name="OTHALA",
                symbol="ᛟᚦᚨᛚᚨ",
                meaning="Héritage, mémoire, ancrage, transmission",
                pattern=[(0,0), (0,1), (0,2), (1,2), (2,0), (2,1), (2,2)],
                energy=0.7,
                element="Terre"
            ),
            "ALGIZ": RuneInfo(
                name="ALGIZ",
                symbol="ᚨᛚᚷᛁᛉ",
                meaning="Protection, connexion avec le divin, défense",
                pattern=[(0,1), (1,0), (1,2), (2,1), (1,1)],
                energy=0.85,
                element="Air"
            ),
            "TIWAZ": RuneInfo(
                name="TIWAZ",
                symbol="ᛏᛁᚹᚨᛉ",
                meaning="Justice, sacrifice, ordre, structure",
                pattern=[(0,0), (1,0), (2,0), (1,1), (1,2)],
                energy=0.75,
                element="Feu"
            ),
            "NAUTHIZ": RuneInfo(
                name="NAUTHIZ",
                symbol="ᚾᚨᚢᚦᛁᛉ",
                meaning="Besoin, contrainte, nécessité, transformation par l'épreuve",
                pattern=[(0,1), (1,1), (2,1), (1,0), (1,2)],
                energy=0.6,
                element="Eau"
            ),
            "EHWAZ": RuneInfo(
                name="EHWAZ",
                symbol="ᛖᚺᚹᚨᛉ",
                meaning="Cheval, mouvement, confiance, voyage",
                pattern=[(0,0), (1,1), (2,2), (0,2), (2,0)],
                energy=0.65,
                element="Air"
            ),
            "LAGUZ": RuneInfo(
                name="LAGUZ",
                symbol="ᛚᚨᚷᚢᛉ",
                meaning="Eau, flux, intuition, rêve",
                pattern=[(0,0), (0,1), (1,1), (1,2), (2,2)],
                energy=0.7,
                element="Eau"
            ),
            "SOWILO": RuneInfo(
                name="SOWILO",
                symbol="ᛊᛟᚹᛁᛚᛟ",
                meaning="Soleil, victoire, guidance, énergie vitale",
                pattern=[(0,0), (1,1), (2,2), (0,2), (2,0), (1,0), (1,2)],
                energy=0.95,
                element="Feu"
            )
        }
    
    def _build_pattern_map(self) -> Dict[str, List[Tuple[int, int]]]:
        """Construit la correspondance rune → pattern"""
        return {name: info.pattern for name, info in self.runes.items()}
    
    def get_pattern(self, rune_name: str) -> List[Tuple[int, int]]:
        """Retourne le pattern d'une rune"""
        if rune_name not in self.rune_to_pattern:
            # Pattern par défaut (PERTHRO)
            return self.rune_to_pattern.get("PERTHRO", [(0,0), (1,1), (2,2)])
        return self.rune_to_pattern[rune_name]
    
    def get_rune_info(self, rune_name: str) -> Optional[RuneInfo]:
        """Retourne les informations complètes sur une rune"""
        return self.runes.get(rune_name)
    
    def pattern_to_grid(self, rune_name: str, grid_size: Optional[int] = None) -> np.ndarray:
        """
        Convertit le pattern d'une rune en une grille binaire.
        Le pattern est centré dans la grille.
        """
        size = grid_size or self.grid_size
        grid = np.zeros((size, size), dtype=np.int8)
        
        pattern = self.get_pattern(rune_name)
        center = size // 2
        
        # Offset pour centrer le pattern
        pattern_array = np.array(pattern)
        min_x, min_y = pattern_array.min(axis=0)
        max_x, max_y = pattern_array.max(axis=0)
        pattern_width = max_x - min_x + 1
        pattern_height = max_y - min_y + 1
        
        offset_x = center - pattern_width // 2 - min_x
        offset_y = center - pattern_height // 2 - min_y
        
        for dx, dy in pattern:
            x = dx + offset_x
            y = dy + offset_y
            if 0 <= x < size and 0 <= y < size:
                grid[x, y] = 1
        
        return grid
    
    def grid_to_rune(self, grid: np.ndarray, threshold: float = 0.6) -> Optional[str]:
        """
        Tente de reconnaître une rune dans une grille donnée.
        Compare le pattern de la grille avec chaque rune.
        Retourne le nom de la rune la plus proche, ou None.
        """
        best_match = None
        best_score = 0.0
        
        for rune_name, rune_info in self.runes.items():
            expected_pattern = self.get_pattern(rune_name)
            score = self._match_pattern(grid, expected_pattern)
            
            if score > best_score:
                best_score = score
                best_match = rune_name
        
        if best_score >= threshold:
            return best_match
        return None
    
    def _match_pattern(self, grid: np.ndarray, pattern: List[Tuple[int, int]]) -> float:
        """
        Calcule le score de correspondance entre une grille et un motif.
        Score = (nombre de cellules correspondantes) / (taille du motif)
        """
        size = grid.shape[0]
        center = size // 2
        
        # Recherche de la meilleure position du pattern
        best_score = 0.0
        
        # On explore un petit voisinage de positions
        for offset_x in range(-2, 3):
            for offset_y in range(-2, 3):
                matches = 0
                total = 0
                
                for dx, dy in pattern:
                    x = dx + center + offset_x
                    y = dy + center + offset_y
                    if 0 <= x < size and 0 <= y < size:
                        total += 1
                        if grid[x, y] != 0:  # Cellule vivante
                            matches += 1
                
                if total > 0:
                    score = matches / total
                    best_score = max(best_score, score)
        
        return best_score
    
    def combine_runes(self, runes: List[str], weights: Optional[List[float]] = None) -> np.ndarray:
        """
        Combine plusieurs runes dans une seule grille.
        Les poids déterminent l'influence relative de chaque rune.
        """
        size = self.grid_size
        combined = np.zeros((size, size), dtype=np.float32)
        
        if weights is None:
            weights = [1.0 / len(runes)] * len(runes)
        
        for rune_name, weight in zip(runes, weights):
            rune_grid = self.pattern_to_grid(rune_name, size)
            combined += rune_grid * weight
        
        # Normalisation et seuillage
        combined = combined / combined.max() if combined.max() > 0 else combined
        threshold = 0.3  # Seuil pour binariser
        
        return (combined >= threshold).astype(np.int8)
    
    def get_rune_sequence(self, grid_sequence: List[np.ndarray]) -> List[str]:
        """
        Analyse une séquence de grilles et tente d'extraire une séquence de runes.
        Utile pour détecter des "messages" runiques dans l'évolution.
        """
        sequence = []
        
        for grid in grid_sequence:
            rune = self.grid_to_rune(grid)
            if rune:
                sequence.append(rune)
        
        return sequence
    
    def get_rune_energy(self, rune_name: str) -> float:
        """Retourne l'énergie d'une rune"""
        info = self.runes.get(rune_name)
        return info.energy if info else 0.5
    
    def display_rune(self, rune_name: str) -> str:
        """
        Affiche une rune en ASCII art (pour debug/console)
        """
        grid = self.pattern_to_grid(rune_name, 7)
        chars = {0: '·', 1: '█'}
        
        lines = []
        for i in range(7):
            line = ''.join(chars[grid[i, j]] for j in range(7))
            lines.append(line)
        
        info = self.get_rune_info(rune_name)
        header = f"{rune_name} {info.symbol if info else ''} — {info.meaning if info else ''}"
        
        return header + "\n" + "\n".join(lines)


# Test rapide
if __name__ == "__main__":
    patterns = RunePatterns(16)
    
    print("=== Bibliothèque de runes ===\n")
    
    for rune_name in ["ISA", "PERTHRO", "DAGAZ", "OTHALA"]:
        info = patterns.get_rune_info(rune_name)
        print(f"{rune_name} {info.symbol} — {info.meaning}")
        print(f"  Énergie: {info.energy}, Élément: {info.element}")
        print(f"  Pattern: {info.pattern}")
        print()
    
    print("=== Affichage ASCII de PERTHRO ===\n")
    print(patterns.display_rune("PERTHRO"))
    print()
    
    # Test de combinaison
    print("=== Combinaison de runes ===\n")
    combined = patterns.combine_runes(["ISA", "DAGAZ"], weights=[0.7, 0.3])
    detected = patterns.grid_to_rune(combined)
    print(f"Combinaison ISA (70%) + DAGAZ (30%) → Rune détectée: {detected}")
    
    # Test de séquence
    sequence_grids = [patterns.pattern_to_grid("ISA"), patterns.pattern_to_grid("DAGAZ")]
    sequence = patterns.get_rune_sequence(sequence_grids)
    print(f"Séquence détectée: {sequence}")