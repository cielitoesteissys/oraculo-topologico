import yfinance as yf
import pandas as pd
import numpy as np
from src.config import RAW_DATA_DIR, TopologyConfig

class DataDataLoader:
    def __init__(self, config: TopologyConfig):
        self.config = config

    def _generate_simulated_data(self) -> pd.DataFrame:
        """Genera datos de crisis simulada para demostración offline / EUREKA 2026"""
        np.random.seed(42)
        fechas = pd.date_range(start="2023-01-01", periods=300, freq="D")
        t = np.linspace(0, 10, 300)
        
        # Fase 1: Crecimiento y estabilidad
        precio_base = 30000 + 500 * t[:200] + np.random.normal(0, 500, 200)
        
        # Fase 2: Caída violenta con volatilidad caótica
        precio_caida = precio_base[-1] - 800 * (t[200:] - t[200])**2 + 4000 * np.sin(15 * t[200:]) + np.random.normal(0, 1500, 100)
        
        precio = np.concatenate([precio_base, precio_caida])
        precio = np.maximum(precio, 1000) # Evitar precios negativos
        
        volumen = np.random.normal(1e6, 2e5, 300)
        volumen[200:] *= 3.5 # El volumen explota durante la crisis
        
        df = pd.DataFrame({'Close': precio, 'Volume': volumen}, index=fechas)
        df.index.name = 'Date'
        return df

    def download_data(self) -> pd.DataFrame:
        """Descarga datos históricos de yfinance o genera datos simulados"""
        if self.config.start == "SIMULADO":
            return self._generate_simulated_data()

        print(f"Descargando datos para {self.config.symbol}...")
        try:
            if self.config.start and self.config.end:
                df = yf.download(
                    self.config.symbol, 
                    start=self.config.start,
                    end=self.config.end,
                    interval=self.config.interval
                )
            else:
                df = yf.download(
                    self.config.symbol, 
                    period=self.config.period, 
                    interval=self.config.interval
                )
            if df is None or df.empty:
                raise ValueError("No se obtuvieron datos de Yahoo Finance.")
                
            file_path = RAW_DATA_DIR / f"{self.config.symbol}_raw.csv"
            df.to_csv(file_path)
            print(f"Datos guardados en {file_path}")
            return df
        except Exception as e:
            file_path = RAW_DATA_DIR / f"{self.config.symbol}_raw.csv"
            if file_path.exists():
                print(f"Aviso de conectividad: ({e}). Cargando datos locales en caché ({file_path})...")
                try:
                    df_cached = pd.read_csv(file_path, header=[0, 1] if self._is_multiindex(file_path) else 0, index_col=0, parse_dates=True)
                    if not df_cached.empty:
                        return df_cached
                except Exception:
                    df_cached = pd.read_csv(file_path, index_col=0, parse_dates=True)
                    if not df_cached.empty:
                        return df_cached
            print(f"Aviso: Sin conexión a internet ({e}). Activando modo de crisis simulada para la demostración...")
            return self._generate_simulated_data()

    def _is_multiindex(self, file_path) -> bool:
        try:
            with open(file_path, 'r') as f:
                first_line = f.readline()
                second_line = f.readline()
                return "Price" in first_line or "Ticker" in second_line
        except Exception:
            return False

    def get_log_returns(self, df: pd.DataFrame) -> pd.Series:
        """Calcula retornos logarítmicos"""
        # Extraer precio según el formato (MultiIndex o Normal)
        if isinstance(df.columns, pd.MultiIndex):
            if 'Adj Close' in df.columns.get_level_values(0):
                precio_cierre = df['Adj Close'].iloc[:, 0]
            else:
                precio_cierre = df['Close'].iloc[:, 0]
        else:
            if 'Adj Close' in df.columns:
                precio_cierre = df['Adj Close']
            else:
                precio_cierre = df['Close']
            
            if isinstance(precio_cierre, pd.DataFrame):
                precio_cierre = precio_cierre.iloc[:, 0]
                
        log_returns = np.log(precio_cierre / precio_cierre.shift(1)).dropna()
        return log_returns
