"""
kolmogorov.py
Estimateur de complexité de Kolmogorov et distance entre états d'automate.
Inspiré par la théorie de l'information, la compression LZ et les travaux de
Chaitin, Solomonoff et Kolmogorov lui-même.
"""

import numpy as np
import zlib
import hashlib
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import math


@dataclass
class ComplexityMetrics:
    """Métriques de complexité pour un état"""
    raw_size: int
    compressed_size: int
    compression_ratio: float
    shannon_entropy: float
    lz_complexity: float  # Complexité de Lempel-Ziv normalisée
    estimated_kolmogorov: float  # Estimation basse


class KolmogorovEstimator:
    """
    Estimateur de complexité de Kolmogorov via :
    - Compression zlib (approximation pratique)
    - Entropie de Shannon
    - Complexité de Lempel-Ziv
    - Détection de patterns redondants
    
    La complexité de Kolmogorov K(x) est théoriquement non calculable,
    mais on peut en obtenir des bornes inférieures via la compression.
    """
    
    def __init__(self, use_zlib: bool = True, use_lz: bool = True):
        self.use_zlib = use_zlib
        self.use_lz = use_lz
        
        # Cache pour éviter de recalculer la complexité d'états identiques
        self.cache = {}
    
    def _grid_to_bytes(self, grid: np.ndarray) -> bytes:
        """Convertit une grille en bytes pour la compression"""
        # Conversion en bytes (chaque cellule est un int8)
        return grid.astype(np.int8).tobytes()
    
    def _compressed_size(self, data: bytes) -> int:
        """Taille après compression zlib (niveau 6 par défaut)"""
        if not self.use_zlib:
            return len(data)
        compressed = zlib.compress(data, level=6)
        return len(compressed)
    
    def _shannon_entropy(self, grid: np.ndarray) -> float:
        """
        Calcule l'entropie de Shannon de la grille.
        H = -Σ p(x) log2(p(x))
        """
        # Comptage des fréquences
        unique, counts = np.unique(grid, return_counts=True)
        probabilities = counts / counts.sum()
        
        entropy = -np.sum(probabilities * np.log2(probabilities))
        return entropy
    
    def _lempel_ziv_complexity(self, grid: np.ndarray) -> float:
        """
        Calcule la complexité de Lempel-Ziv (LZ76) normalisée.
        Mesure le nombre de motifs distincts dans la séquence.
        """
        if not self.use_lz:
            return 0.0
        
        # Linéarisation de la grille
        seq = grid.flatten().tolist()
        n = len(seq)
        
        # Algorithme LZ76 simplifié
        substrings = set()
        i = 0
        while i < n:
            j = i
            while j < n and tuple(seq[i:j+1]) not in substrings:
                j += 1
            if j > i:
                substrings.add(tuple(seq[i:j]))
                i = j
            else:
                substrings.add(tuple(seq[i:i+1]))
                i += 1
        
        lz_complexity = len(substrings)
        
        # Normalisation par la taille (entre 0 et 1)
        max_complexity = n / math.log2(n) if n > 1 else 1
        normalized = lz_complexity / max_complexity
        
        return min(1.0, normalized)
    
    def _detect_autocorrelation(self, grid: np.ndarray) -> float:
        """
        Détecte les patterns répétitifs (auto-corrélation spatiale)
        Retourne un score entre 0 (aléatoire) et 1 (parfaitement périodique)
        """
        flat = grid.flatten()
        n = len(flat)
        
        if n < 2:
            return 0.0
        
        # Auto-corrélation simple pour différents décalages
        correlations = []
        for shift in range(1, min(50, n // 4)):
            corr = np.corrcoef(flat[:-shift], flat[shift:])[0, 1]
            if not np.isnan(corr):
                correlations.append(abs(corr))
        
        if not correlations:
            return 0.0
        
        # Score = max corrélation (plus c'est élevé, plus c'est périodique)
        return float(max(correlations))
    
    def estimate_kolmogorov(self, grid: np.ndarray) -> ComplexityMetrics:
        """
        Estime la complexité de Kolmogorov d'une grille.
        Retourne plusieurs métriques.
        """
        # Vérification du cache
        grid_hash = hashlib.md5(self._grid_to_bytes(grid)).hexdigest()
        if grid_hash in self.cache:
            return self.cache[grid_hash]
        
        data = self._grid_to_bytes(grid)
        raw_size = len(data)
        compressed_size = self._compressed_size(data)
        compression_ratio = compressed_size / raw_size if raw_size > 0 else 1.0
        
        entropy = self._shannon_entropy(grid)
        lz_complexity = self._lempel_ziv_complexity(grid)
        autocorrelation = self._detect_autocorrelation(grid)
        
        # Estimation basse de K(x) : au moins la taille compressée
        estimated_kolmogorov = compressed_size
        
        # Ajustement par entropie (plus d'entropie → plus complexe)
        entropy_factor = entropy / 8.0  # Normalisation (max 8 bits par symbole)
        estimated_kolmogorov = estimated_kolmogorov * (0.5 + entropy_factor)
        
        # Ajustement par complexité LZ
        if lz_complexity > 0.7:
            estimated_kolmogorov *= (1.0 + lz_complexity)
        
        # Pénalité pour les patterns répétitifs (moins complexes)
        if autocorrelation > 0.8:
            estimated_kolmogorov *= (1.0 - autocorrelation * 0.3)
        
        metrics = ComplexityMetrics(
            raw_size=raw_size,
            compressed_size=compressed_size,
            compression_ratio=compression_ratio,
            shannon_entropy=entropy,
            lz_complexity=lz_complexity,
            estimated_kolmogorov=estimated_kolmogorov
        )
        
        self.cache[grid_hash] = metrics
        return metrics
    
    def distance(self, grid1: np.ndarray, grid2: np.ndarray) -> float:
        """
        Calcule une distance entre deux états basée sur :
        - La complexité de Kolmogorov conditionnelle approximée
        - La différence de compression entre (grid1, grid2) et grid1 seule
        
        Δ ≈ (K(grid1 ⊕ grid2) - K(grid1)) / K(grid1)
        
        Retourne un score entre 0 et 2 (0 = identiques, >1 = très différents)
        """
        # Vérification rapide : identiques ?
        if np.array_equal(grid1, grid2):
            return 0.0
        
        # Calcul de la différence (XOR binaire simplifié)
        diff = (grid1 != grid2).astype(np.int8)
        
        # Complexité de la différence
        diff_metrics = self.estimate_kolmogorov(diff)
        
        # Complexité de grid1
        grid1_metrics = self.estimate_kolmogorov(grid1)
        
        # Éviter division par zéro
        if grid1_metrics.estimated_kolmogorov < 1:
            return 1.0
        
        # Distance normalisée
        delta = diff_metrics.estimated_kolmogorov / grid1_metrics.estimated_kolmogorov
        
        # Ajustement par entropie
        entropy_ratio = diff_metrics.shannon_entropy / (grid1_metrics.shannon_entropy + 0.01)
        delta = delta * (0.5 + 0.5 * entropy_ratio)
        
        # Ajustement par LZ
        if diff_metrics.lz_complexity > 0.5:
            delta *= (1.0 + diff_metrics.lz_complexity * 0.5)
        
        # Bornage entre 0 et 2
        return min(2.0, max(0.0, delta))
    
    def information_gain(self, grid_before: np.ndarray, grid_after: np.ndarray) -> float:
        """
        Calcule le gain d'information entre deux états.
        Plus le gain est élevé, plus la transformation a ajouté d'information.
        """
        before_metrics = self.estimate_kolmogorov(grid_before)
        after_metrics = self.estimate_kolmogorov(grid_after)
        
        if before_metrics.estimated_kolmogorov < 1:
            return after_metrics.estimated_kolmogorov
        
        gain = after_metrics.estimated_kolmogorov - before_metrics.estimated_kolmogorov
        gain_ratio = gain / before_metrics.estimated_kolmogorov
        
        return max(-1.0, min(2.0, gain_ratio))
    
    def complexity_landscape(self, grid: np.ndarray, radius: int = 3) -> Dict:
        """
        Analyse la complexité locale autour de chaque cellule.
        Retourne une carte de complexité.
        """
        size = grid.shape[0]
        landscape = np.zeros((size, size))
        
        for i in range(size):
            for j in range(size):
                # Extraction d'une sous-grille centrée sur (i,j)
                i_min = max(0, i - radius)
                i_max = min(size, i + radius + 1)
                j_min = max(0, j - radius)
                j_max = min(size, j + radius + 1)
                
                subgrid = grid[i_min:i_max, j_min:j_max]
                
                if subgrid.size > 0:
                    metrics = self.estimate_kolmogorov(subgrid)
                    landscape[i, j] = metrics.estimated_kolmogorov / (subgrid.size + 1)
        
        return {
            "landscape": landscape,
            "mean_complexity": float(np.mean(landscape)),
            "max_complexity": float(np.max(landscape)),
            "std_complexity": float(np.std(landscape))
        }
    
    def reset_cache(self):
        """Réinitialise le cache"""
        self.cache.clear()


# Test rapide
if __name__ == "__main__":
    # Création de grilles test
    random_grid = np.random.randint(0, 2, (16, 16), dtype=np.int8)
    
    # Grille périodique (échequier)
    periodic_grid = np.zeros((16, 16), dtype=np.int8)
    for i in range(16):
        for j in range(16):
            periodic_grid[i, j] = (i + j) % 2
    
    estimator = KolmogorovEstimator()
    
    print("=== Test de complexité de Kolmogorov ===\n")
    
    for name, grid in [("Aléatoire", random_grid), ("Périodique", periodic_grid)]:
        metrics = estimator.estimate_kolmogorov(grid)
        print(f"{name}:")
        print(f"  Taille brute: {metrics.raw_size} bytes")
        print(f"  Taille compressée: {metrics.compressed_size} bytes")
        print(f"  Ratio compression: {metrics.compression_ratio:.3f}")
        print(f"  Entropie de Shannon: {metrics.shannon_entropy:.3f} bits")
        print(f"  Complexité LZ: {metrics.lz_complexity:.3f}")
        print(f"  K(x) estimée: {metrics.estimated_kolmogorov:.1f}\n")
    
    # Distance entre les deux grilles
    delta = estimator.distance(random_grid, periodic_grid)
    print(f"Distance (Δ) entre aléatoire et périodique: {delta:.4f}")
    
    # Gain d'information
    gain = estimator.information_gain(periodic_grid, random_grid)
    print(f"Gain d'information (périodique → aléatoire): {gain:.4f}")