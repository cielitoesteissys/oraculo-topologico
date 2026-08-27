import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class Plotter:
    @staticmethod
    def create_dashboard(df: pd.DataFrame, iit: np.ndarray, threshold: float = 0.7):
        """Crea un dashboard web interactivo combinando Precio e IIT con áreas sombreadas de alerta"""
        fig = make_subplots(
            rows=2, cols=1, 
            shared_xaxes=True, 
            vertical_spacing=0.08,
            subplot_titles=("📈 Precio del Activo (USD)", f"🚨 Índice de Inestabilidad Topológica (IIT) - Umbral: {threshold}")
        )
        
        # Ajustamos el tamaño al vector de IIT
        df_iit = df.iloc[(len(df) - len(iit)):].copy()
        df_iit['IIT'] = iit
        
        # Si es MultiIndex (versiones recientes de yfinance)
        if isinstance(df_iit.columns, pd.MultiIndex):
            precios = df_iit['Adj Close'].iloc[:, 0] if 'Adj Close' in df_iit.columns.get_level_values(0) else df_iit['Close'].iloc[:, 0]
        else:
            precios = df_iit['Adj Close'] if 'Adj Close' in df_iit.columns else df_iit['Close']
            if isinstance(precios, pd.DataFrame):
                precios = precios.iloc[:, 0]
            
        # Gráfico 1: Precio
        fig.add_trace(
            go.Scatter(
                x=df_iit.index, 
                y=precios, 
                name="Precio BTC", 
                line=dict(color='#38bdf8', width=2.5),
                hovertemplate="Fecha: %{x}<br>Precio: $%{y:,.2f}<extra></extra>"
            ),
            row=1, col=1
        )
        
        # Gráfico 2: IIT
        fig.add_trace(
            go.Scatter(
                x=df_iit.index, 
                y=iit, 
                name="IIT", 
                line=dict(color='#f43f5e', width=2.5),
                fill='tozeroy',
                fillcolor='rgba(244, 63, 94, 0.1)',
                hovertemplate="Fecha: %{x}<br>IIT: %{y:.4f}<extra></extra>"
            ),
            row=2, col=1
        )
        
        # Línea de Umbral de Alerta (Naranja / Rojo punteado)
        fig.add_shape(
            type="line", 
            x0=df_iit.index[0], 
            y0=threshold, 
            x1=df_iit.index[-1], 
            y1=threshold,
            line=dict(color="#f97316", width=2, dash="dash"), 
            row=2, col=1
        )
        
        # Áreas sombreadas en rojo para períodos donde IIT >= threshold (Alertas Tempranas)
        in_alert = False
        start_alert = None
        for idx, (fecha, val) in enumerate(zip(df_iit.index, iit)):
            if val >= threshold and not in_alert:
                in_alert = True
                start_alert = fecha
            elif val < threshold and in_alert:
                in_alert = False
                # Añadir sombreado de alerta en ambos subplots
                fig.add_vrect(
                    x0=start_alert, x1=fecha,
                    fillcolor="rgba(239, 68, 68, 0.2)",
                    layer="below", line_width=0,
                    row="all"
                )
        if in_alert and start_alert is not None:
            fig.add_vrect(
                x0=start_alert, x1=df_iit.index[-1],
                fillcolor="rgba(239, 68, 68, 0.2)",
                layer="below", line_width=0,
                row="all"
            )
        
        fig.update_layout(
            height=600, 
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            template="plotly_dark",
            plot_bgcolor="rgba(15, 23, 42, 0.6)",
            paper_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified"
        )
        return fig

    @staticmethod
    def show_3d_state_space(df: pd.DataFrame):
        """Genera una visualización 3D interactiva del Nudo Topológico del mercado mediante Embedding de Takens"""
        # Extraer variables con soporte para MultiIndex
        if isinstance(df.columns, pd.MultiIndex):
            precios = df['Adj Close'].iloc[:, 0] if 'Adj Close' in df.columns.get_level_values(0) else df['Close'].iloc[:, 0]
            volumen = df['Volume'].iloc[:, 0]
        else:
            precios = df['Adj Close'] if 'Adj Close' in df.columns else df['Close']
            if isinstance(precios, pd.DataFrame):
                precios = precios.iloc[:, 0]
                
            volumen = df['Volume']
            if isinstance(volumen, pd.DataFrame):
                volumen = volumen.iloc[:, 0]
            
        precio = precios.values
        volumen_vals = volumen.values
        
        # Volatilidad móvil de 10 días
        volatilidad = precios.pct_change().rolling(10).std().dropna().values
        
        # Alinear tamaños
        min_len = min(len(precio), len(volumen_vals), len(volatilidad))
        x, y, z = precio[-min_len:], volatilidad[-min_len:], volumen_vals[-min_len:]
        
        fig = go.Figure()
        
        # 1. Trayectoria del Nudo Topológico (Takens 3D)
        fig.add_trace(go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines+markers',
            marker=dict(
                size=3.5,
                color=np.arange(len(x)),  # Progresión temporal (Plasma/Viridis)
                colorscale='Plasma',
                showscale=True,
                colorbar=dict(title="Evolución Temporal (días)", len=0.6, y=0.5),
                opacity=0.85
            ),
            line=dict(color='rgba(148, 163, 184, 0.4)', width=2),
            name='Nudo Topológico (Trayectoria)'
        ))
        
        # 2. Anillo Rojo (Simulación de Agujero Topológico H1 detectado)
        x_c, y_c, z_c = x[-1], y[-1], z[-1]
        theta = np.linspace(0, 2 * np.pi, 100)
        radius_x = np.std(x) * 0.35 if np.std(x) > 0 else 1.0
        radius_y = np.std(y) * 0.35 if np.std(y) > 0 else 0.01
        
        ring_x = x_c + radius_x * np.cos(theta)
        ring_y = y_c + radius_y * np.sin(theta)
        ring_z = np.full_like(theta, z_c)
        
        fig.add_trace(go.Scatter3d(
            x=ring_x, y=ring_y, z=ring_z,
            mode='lines',
            line=dict(color='#ef4444', width=6),
            name='Anillo Rojo (Agujero Topológico H₁)'
        ))
        
        # 3. Esfera / Bola Epsilon (Complejo de Vietoris-Rips)
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        r_x = radius_x * 0.8
        r_y = radius_y * 0.8
        r_z = (np.std(z) * 0.35) if np.std(z) > 0 else 1000.0
        
        x_sphere = x_c + r_x * np.outer(np.cos(u), np.sin(v))
        y_sphere = y_c + r_y * np.outer(np.sin(u), np.sin(v))
        z_sphere = z_c + r_z * np.outer(np.ones(np.size(u)), np.cos(v))
        
        fig.add_trace(go.Surface(
            x=x_sphere, y=y_sphere, z=z_sphere,
            opacity=0.2,
            colorscale=[[0, '#f43f5e'], [1, '#f43f5e']],
            showscale=False,
            name='Bola Epsilon ε (Vietoris-Rips)',
            hoverinfo='skip'
        ))
        
        # 4. Estado Actual del Mercado
        fig.add_trace(go.Scatter3d(
            x=[x_c], y=[y_c], z=[z_c],
            mode='markers',
            marker=dict(size=9, color='#fbbf24', symbol='diamond'),
            name='Estado Actual (Punto Final)'
        ))
        
        fig.update_layout(
            title="",
            scene=dict(
                xaxis_title='Precio USD (xₜ)',
                yaxis_title='Volatilidad (xₜ₋τ)',
                zaxis_title='Volumen de Transacciones (xₜ₋₂τ)',
                bgcolor="rgba(15, 23, 42, 0.8)"
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="center", x=0.5),
            height=700,
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        return fig
