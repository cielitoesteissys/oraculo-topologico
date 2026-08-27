import numpy as np
import ripser
from persim import wasserstein
from sklearn.preprocessing import MinMaxScaler
from src.config import TopologyConfig

class TopologicalOracle:
    def __init__(self, config: TopologyConfig):
        self.config = config
        self.iit_values = []

    def embed_takens(self, series: np.ndarray, dim: int = 3, tau: int = 1) -> np.ndarray:
        """
        Aplica el Teorema de Embedding de Takens para reconstruir el espacio de fase:
        v_t = (x_t, x_{t-tau}, x_{t-2*tau}, ..., x_{t-(dim-1)*tau})
        """
        n_points = len(series) - (dim - 1) * tau
        if n_points <= 1:
            return series.reshape(-1, 1)
        point_cloud = np.array([series[i : i + dim * tau : tau] for i in range(n_points)])
        return point_cloud

    def clean_diagram(self, dgm: np.ndarray) -> np.ndarray:
        """Filtra puntos con tiempos de muerte infinitos en H0 para el cálculo de Wasserstein"""
        if len(dgm) == 0:
            return dgm
        return dgm[np.isfinite(dgm[:, 1])]

    def compute_persistence_diagrams(self, window_data: np.ndarray):
        """Calcula diagramas de persistencia H0 y H1 sobre la nube de puntos de Takens"""
        point_cloud = self.embed_takens(window_data, dim=3, tau=1)
        result = ripser.ripser(point_cloud, maxdim=self.config.max_dim)
        return result['dgms']

    def compute_wasserstein_distance(self, dgm1, dgm2):
        """Calcula la distancia combinada de Wasserstein para H0 y H1"""
        dgm1_0 = self.clean_diagram(dgm1[0])
        dgm2_0 = self.clean_diagram(dgm2[0])
        
        # Distancia para H0 (componentes conexas)
        d0 = wasserstein(dgm1_0, dgm2_0, matching=False) if (len(dgm1_0) > 0 or len(dgm2_0) > 0) else 0.0
        
        # Distancia para H1 (bucles/agujeros unidimensionales)
        d1 = wasserstein(dgm1[1], dgm2[1], matching=False) if (len(dgm1[1]) > 0 or len(dgm2[1]) > 0) else 0.0
        
        # Combinación de pesos (H0 y H1)
        return 0.5 * d0 + 0.5 * d1

    def compute_iit(self, series: np.ndarray) -> np.ndarray:
        """Calcula el Índice de Inestabilidad Topológica (IIT) sobre ventanas temporales móviles"""
        w = self.config.window_size
        n = len(series) - (2 * w) + 1
        
        if n <= 0:
            return np.array([])
            
        raw_iit = []
        for i in range(n):
            w1 = series[i : i + w]
            w2 = series[i + w : i + (2 * w)]
            
            dgm1 = self.compute_persistence_diagrams(w1)
            dgm2 = self.compute_persistence_diagrams(w2)
            
            dist = self.compute_wasserstein_distance(dgm1, dgm2)
            raw_iit.append(dist)
            
        scaler = MinMaxScaler()
        if not raw_iit:
            return np.array([])
            
        self.iit_values = scaler.fit_transform(np.array(raw_iit).reshape(-1, 1)).flatten()
        return self.iit_values

    def get_risk_level(self) -> tuple:
        """Devuelve el nivel de riesgo actual basado en el último valor del IIT"""
        if len(self.iit_values) == 0:
            return ("Sin datos suficientes", 0.0)
        current = self.iit_values[-1]
        if current >= self.config.iit_threshold:
            return ("CRÍTICO (Alta inestabilidad)", current)
        elif current >= (self.config.iit_threshold - 0.2):
            return ("PRECAUCIÓN (Inestabilidad media)", current)
        return ("ESTABLE (Normal)", current)
