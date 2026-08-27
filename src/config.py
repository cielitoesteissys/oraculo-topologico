from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

@dataclass
class TopologyConfig:
    """Configuración para el análisis topológico"""
    symbol: str = "BTC-USD"
    period: str = "2y"
    start: str = None
    end: str = None
    interval: str = "1d"
    window_size: int = 20
    max_dim: int = 1
    iit_threshold: float = 0.7

@dataclass
class IITWeights:
    """Pesos para el Índice de Inestabilidad Topológica"""
    h0: float = 0.25      # Homología dimensión 0
    h1: float = 0.25      # Homología dimensión 1
    k: float = 0.25       # Complejidad de nudo
    df: float = 0.25      # Dimensión fractal

# Crear directorios
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)
