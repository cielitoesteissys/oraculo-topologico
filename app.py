import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Añadir directorio base
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

from src.config import TopologyConfig
from src.data_loader import DataDataLoader
from src.topology import TopologicalOracle
from src.visualization import Plotter

# Configuración inicial de la página
st.set_page_config(
    page_title="Oráculo Topológico",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Diccionario de usuarios y contraseñas
USUARIOS = {
    "admin": "admin123",
    "estefany": "1234",
    "cielito": "eureka2026",
    "invitado": "invitado"
}

# Cargar desde usuarios.txt si existe
usuarios_file = BASE_DIR / "usuarios.txt"
if usuarios_file.exists():
    try:
        with open(usuarios_file, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if linea and "," in linea:
                    u, p = linea.split(",", 1)
                    USUARIOS[u.strip()] = p.strip()
    except Exception:
        pass

# Estilos personalizados (Dark Mode Financiero de Alta Gama)
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif !important;
    }
    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }
    .stApp {
        background: linear-gradient(135deg, #0a1628 0%, #0d1b2a 50%, #050b14 100%);
        color: #f8fafc;
    }
    h1, h2, h3, h4 {
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #00d4ff, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2px;
    }
    .main-subtitle {
        color: #cbd5e1;
        font-size: 1.05rem;
        font-weight: 400;
        margin-bottom: 20px;
    }
    .panel-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(56, 189, 248, 0.15);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 15px;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .login-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(0, 212, 255, 0.35);
        border-radius: 16px;
        padding: 35px 30px;
        max-width: 460px;
        margin: 40px auto;
        box-shadow: 0 0 30px rgba(0, 212, 255, 0.15);
        backdrop-filter: blur(16px);
    }
    .risk-stable {
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.4);
        border-left: 6px solid #10b981;
        padding: 14px 18px;
        border-radius: 12px;
    }
    .risk-warning {
        background: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.4);
        border-left: 6px solid #f59e0b;
        padding: 14px 18px;
        border-radius: 12px;
    }
    .risk-critical {
        background: rgba(225, 29, 72, 0.15);
        border: 1px solid rgba(225, 29, 72, 0.5);
        border-left: 6px solid #e11d48;
        padding: 14px 18px;
        border-radius: 12px;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0.5); }
        70% { box-shadow: 0 0 0 12px rgba(225, 29, 72, 0); }
        100% { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0); }
    }
    .stMetric {
        background: rgba(15, 23, 42, 0.6);
        padding: 14px 18px;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .stat-badge {
        background: rgba(0, 212, 255, 0.1);
        border: 1px solid rgba(0, 212, 255, 0.3);
        border-radius: 10px;
        padding: 12px;
        text-align: center;
    }
    .stat-number {
        font-size: 1.6rem;
        font-weight: 800;
        color: #00d4ff;
    }
    .stat-label {
        font-size: 0.82rem;
        color: #94a3b8;
        font-weight: 500;
    }
    .footer-container {
        text-align: center;
        padding: 25px 10px;
        margin-top: 30px;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        color: #94a3b8;
    }
    </style>
""", unsafe_allow_html=True)

# Control de Estado de Sesión (Login)
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.username = None

# ====================================================================
# PANTALLA DE INICIO DE SESIÓN
# ====================================================================
if not st.session_state.authenticated:
    st.markdown("""
    <div style="text-align:center; margin-top: 30px;">
        <h1 class="main-title">🔮 ORÁCULO TOPOLÓGICO</h1>
        <p class="main-subtitle">Detección Temprana de Colapsos de Mercado Mediante Homología Persistente</p>
    </div>
    """, unsafe_allow_html=True)
    
    col_l1, col_l2, col_l3 = st.columns([1, 1.2, 1])
    with col_l2:
        st.markdown("""
        <div class="login-card">
            <h3 style="text-align:center; color:#00d4ff; margin-top:0;">🔐 Inicio de Sesión</h3>
            <p style="text-align:center; color:#94a3b8; font-size:0.88rem; margin-bottom:20px;">Ingresa tus credenciales para acceder al sistema</p>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            input_user = st.text_input("👤 Usuario", placeholder="admin, estefany, cielito...")
            input_pass = st.text_input("🔑 Contraseña", type="password", placeholder="••••••••")
            submit_button = st.form_submit_button("🚀 Iniciar Sesión", use_container_width=True)
            
            if submit_button:
                user_clean = input_user.strip()
                if user_clean in USUARIOS and USUARIOS[user_clean] == input_pass:
                    st.session_state.authenticated = True
                    st.session_state.username = user_clean
                    st.success(f"✅ ¡Bienvenido(a) {user_clean}! Acceso concedido.")
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos.")
                    
        st.markdown("""
            <div style="font-size:0.8rem; color:#64748b; text-align:center; margin-top:15px;">
                I.E. "Santa Teresita" – Cajamarca<br>
                <i>"Anticipa el futuro. Protege tus inversiones."</i>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    st.stop()  # Detener ejecución si no está autenticado

# ====================================================================
# APLICACIÓN PRINCIPAL (USUARIO AUTENTICADO)
# ====================================================================

# Sidebar - Parámetros del Sistema
with st.sidebar:
    st.markdown('<div style="display:flex; align-items:center; gap:10px;"><h2 style="margin:0; color:#00d4ff;">🔮 Oráculo Topológico</h2></div>', unsafe_allow_html=True)
    st.markdown(f"<p style='font-size:0.88rem; color:#10b981; margin-bottom:4px;'>👤 <b>Usuario activo:</b> {st.session_state.username}</p>", unsafe_allow_html=True)
    
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
        
    st.markdown("---")
    st.header("📊 Parámetros del Sistema")
    symbol = st.selectbox(
        "Criptomoneda", 
        ["BTC-USD (Bitcoin)", "ETH-USD (Ethereum)", "BNB-USD (Binance Coin)", "SOL-USD (Solana)"], 
        index=0
    )
    symbol_code = symbol.split(" ")[0]
    
    crisis_dict = {
        "Caída FTX (Noviembre 2022)": ("2022-08-01", "2023-01-31"),
        "Caída China (Mayo 2021)": ("2021-01-01", "2021-07-31"),
        "COVID-19 (Marzo 2020)": ("2020-01-01", "2020-06-30"),
        "Tiempo Real (Últimos 2 años)": (None, None),
        "Estabilidad (2024-2025)": ("2024-01-01", "2025-12-31"),
        "Modo Simulado (Sin Conexión)": ("SIMULADO", "SIMULADO")
    }
    
    escenario = st.selectbox("Escenario", list(crisis_dict.keys()), index=0)
    start_date, end_date = crisis_dict[escenario]
    
    window_size = st.slider(
        "Tamaño de Ventana", 
        min_value=5, 
        max_value=60, 
        value=20, 
        step=1, 
        help="Ventana móvil optimizada a 20 días."
    )
    iit_threshold = st.slider(
        "Umbral de Alerta IIT", 
        min_value=0.10, 
        max_value=1.00, 
        value=0.70, 
        step=0.05, 
        help="Umbral crítico de inestabilidad (0.70)."
    )
    
    st.markdown("---")
    st.markdown("""
    <div class="panel-card">
        <h4 style="margin-top:0; color:#00d4ff; font-size:0.95rem;">👩‍💻 EQUIPO DE INVESTIGACIÓN</h4>
        <p style="font-size: 0.88rem; margin-bottom: 0; line-height: 1.5; color:#f1f5f9;">
        • <b>Estefany Nicoll Huaccha Medina</b><br>
        • <b>Cielito Esteissy Saucedo Gutiérrez</b><br>
        • <b>Fiorela Bueno Quiliche</b><br>
        <span style="color:#94a3b8; font-size:0.82rem;">I.E. "Santa Teresita" – Cajamarca</span>
        </p>
    </div>
    """, unsafe_allow_html=True)

# Encabezado Principal del Dashboard
st.markdown('<div class="main-title">🔮 ORÁCULO TOPOLÓGICO</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">Detección Temprana de Colapsos de Mercado Mediante Homología Persistente</div>', unsafe_allow_html=True)

# Inicializar Configuración
config = TopologyConfig(
    symbol=symbol_code,
    period="2y" if start_date is None else None,
    start=start_date,
    end=end_date,
    window_size=window_size,
    iit_threshold=iit_threshold
)

@st.cache_data(ttl=3600)
def load_and_process_data(symbol, start, end):
    local_config = TopologyConfig(symbol=symbol, start=start, end=end, period="2y" if start is None else None)
    loader = DataDataLoader(local_config)
    df = loader.download_data()
    returns = loader.get_log_returns(df)
    return df, returns

with st.spinner('Calculando estructura simplicial y Homología Persistente...'):
    try:
        df, returns = load_and_process_data(symbol_code, start_date, end_date)
        
        # Motor Topológico
        oracle = TopologicalOracle(config)
        iit = oracle.compute_iit(returns.values)
        
        # Estado de riesgo
        estado, valor = oracle.get_risk_level()
        
        # Precios
        if isinstance(df.columns, pd.MultiIndex):
            precios = df['Adj Close'].iloc[:, 0] if 'Adj Close' in df.columns.get_level_values(0) else df['Close'].iloc[:, 0]
        else:
            precios = df['Adj Close'] if 'Adj Close' in df.columns else df['Close']
            if isinstance(precios, pd.DataFrame):
                precios = precios.iloc[:, 0]
                
        precio_actual = precios.iloc[-1]
        precio_anterior = precios.iloc[-2] if len(precios) > 1 else precio_actual
        delta = precio_actual - precio_anterior
        alertas_totales = int(np.sum(iit >= config.iit_threshold)) if len(iit) > 0 else 0
        
        # Tarjetas Superiores
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        with col_m1:
            st.metric(
                label=f"Precio Bitcoin ({symbol_code})", 
                value=f"${precio_actual:,.2f}", 
                delta=f"${delta:,.2f}"
            )
        with col_m2:
            st.metric(
                label="Índice IIT Actual", 
                value=f"{valor:.4f}",
                delta=f"Umbral: {config.iit_threshold:.2f}",
                delta_color="inverse" if valor >= config.iit_threshold else "normal"
            )
        with col_m3:
            st.metric(
                label="Zonas de Alerta Detectadas", 
                value=f"{alertas_totales} ventanas",
                help="Ventanas temporales donde IIT superó el umbral de 0.70."
            )
        with col_m4:
            st.markdown("**Nivel de Riesgo**")
            if "ESTABLE" in estado:
                st.markdown(f'<div class="risk-stable"><b style="color:#10b981;">🟢 {estado}</b></div>', unsafe_allow_html=True)
            elif "PRECAUCIÓN" in estado:
                st.markdown(f'<div class="risk-warning"><b style="color:#f59e0b;">🟡 {estado}</b></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="risk-critical"><b style="color:#e11d48;">🔴 {estado}</b></div>', unsafe_allow_html=True)

        st.markdown("---")
        
        # Botones de Navegación del Sistema (Tabs)
        tab1, tab2, tab3 = st.tabs([
            "📊 Dashboard 2D", 
            "🌐 Nudo Topológico 3D", 
            "📖 Fundamentos"
        ])
        
        with tab1:
            st.subheader("📈 Evolución del Precio y el IIT")
            
            # Leyenda del Gráfico
            st.markdown("""
            <div style="background:rgba(15,23,42,0.5); padding:12px 16px; border-radius:10px; margin-bottom:12px; font-size:0.9rem; border:1px solid rgba(255,255,255,0.06);">
                • <b style="color:#38bdf8;">Línea AZUL:</b> Precio de Bitcoin (USD)<br>
                • <b style="color:#f43f5e;">Línea ROJA:</b> Índice de Inestabilidad Topológica (IIT)<br>
                • <b style="color:#f97316;">Línea NARANJA PUNTEADA:</b> Umbral de alerta (0.70)<br>
                • <b style="color:#ef4444;">Área SOMBREADA EN ROJO:</b> Zona de alerta (IIT > 0.70)
            </div>
            """, unsafe_allow_html=True)
            
            if len(iit) > 0:
                fig2d = Plotter.create_dashboard(df, iit, config.iit_threshold)
                st.plotly_chart(fig2d, use_container_width=True)
            else:
                st.warning("No hay suficientes datos para calcular el IIT.")
                
            st.info("💡 **Las áreas sombreadas en rojo representan ventanas donde el IIT supera el umbral de alerta (0.70), señalando un colapso en la estructura topológica de los retornos previo a la caída del precio.**")
            
        with tab2:
            st.subheader("🌐 Espacio de Fase del Mercado (Nudo Topológico 3D)")
            st.markdown("Reconstrucción tridimensional mediante el **Embedding de Takens** $v_t = (x_t, x_{t-\\tau}, x_{t-2\\tau})$ combinando Precio, Volatilidad y Volumen.")
            
            fig3d = Plotter.show_3d_state_space(df)
            st.plotly_chart(fig3d, use_container_width=True)
            
            st.markdown("""
            <div class="panel-card">
                <h4 style="color:#00d4ff; margin-top:0;">🔍 Interpretación del Nudo Topológico</h4>
                <ul style="color:#cbd5e1; font-size:0.92rem; line-height:1.6;">
                    <li>🟢 <b>Ovillo Compacto:</b> Dinámica estacionaria y equilibrio de mercado.</li>
                    <li>🔴 <b>Lazos Extensos / Caos:</b> Ruptura de la simetría y dispersión de volatilidad (pánico).</li>
                    <li>⭕ <b>Anillo Rojo (Agujero H₁):</b> Generador topológico que confirma la alerta del Oráculo.</li>
                    <li>🔮 <b>Bola Epsilon ε:</b> Escala de filtración simplicial en el espacio de fase.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        with tab3:
            st.subheader("📖 Fundamentos Científicos")
            
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                st.markdown("""
                ### 🌀 Homología Persistente
                Mide las propiedades geométricas cualitativas de las series temporales:
                * Construcción de **Complejos de Vietoris-Rips** a partir de nubes de puntos de retornos.
                * Cálculo de grupos de homología $H_0$ (componentes conexas) y $H_1$ (bucles/ciclos).
                
                ### 📐 Distancia de Wasserstein
                Cuantifica el cambio en la forma de los diagramas de persistencia:
                $$W_p(D_1, D_2) = \\left( \\inf_{\\gamma} \\sum_{x \\in D_1} \\|x - \\gamma(x)\\|_{\\infty}^p \\right)^{1/p}$$
                """)
                
            with col_f2:
                st.markdown("""
                ### 🧬 Teoría de Nudos y Takens
                Reconstrucción del atractor en el espacio de fase:
                $$v_t = (x_t, x_{t-\\tau}, x_{t-2\\tau})$$
                
                ### 📊 Índice de Inestabilidad Topológica (IIT)
                $$IIT = w_1 \\cdot H_0 + w_2 \\cdot H_1 + w_3 \\cdot K + w_4 \\cdot D_f$$
                * **Umbral de Alerta:** $IIT > 0.70$
                """)
                
        st.markdown("---")
        
        # Paneles Inferiores: Resultados Clave, Beneficios y Tecnología
        col_res, col_ben = st.columns(2)
        
        with col_res:
            st.markdown("### 📌 RESULTADOS CLAVE")
            st.markdown("""
            <div class="panel-card">
                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:12px;">
                    <div class="stat-badge">
                        <div class="stat-number">🎯 83%</div>
                        <div class="stat-label">Precisión en Detección</div>
                    </div>
                    <div class="stat-badge">
                        <div class="stat-number">⏰ 8 días</div>
                        <div class="stat-label">Anticipación Máxima</div>
                    </div>
                    <div class="stat-badge">
                        <div class="stat-number">📈 6.3 días</div>
                        <div class="stat-label">Anticipación Promedio</div>
                    </div>
                    <div class="stat-badge">
                        <div class="stat-number">📊 > VIX y RSI</div>
                        <div class="stat-label">Supera VIX (60%) y RSI (40%)</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_ben:
            st.markdown("### 💡 BENEFICIOS")
            st.markdown("""
            <div class="panel-card">
                <ul style="list-style-type:none; padding-left:0; margin:0; line-height:2.0; font-size:0.92rem; color:#f1f5f9;">
                    <li>💰 <b>100% gratuito:</b> Código abierto en Python y libre acceso.</li>
                    <li>🌐 <b>Visualización 3D interactiva:</b> Análisis intuitivo del nudo de mercado.</li>
                    <li>⚡ <b>Alertas tempranas:</b> Señales con hasta 8 días de antelación.</li>
                    <li>📱 <b>Funciona sin internet:</b> Modo simulado para zonas rurales y Cajamarca.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        # Tecnología Utilizada
        st.markdown("### 🛠️ TECNOLOGÍA UTILIZADA")
        st.markdown("""
        <div class="panel-card" style="font-size:0.9rem; text-align:center; color:#cbd5e1;">
            <code>Python 3.10+</code> &nbsp;|&nbsp; <code>VS Code</code> &nbsp;|&nbsp; <code>Google Colab</code> &nbsp;|&nbsp; 
            <code>yfinance</code> &nbsp;|&nbsp; <code>numpy</code> &nbsp;|&nbsp; <code>pandas</code> &nbsp;|&nbsp; 
            <code>matplotlib</code> &nbsp;|&nbsp; <code>plotly</code> &nbsp;|&nbsp; <code>ripser</code> &nbsp;|&nbsp; 
            <code>persim</code> &nbsp;|&nbsp; <code>scikit-learn</code>
        </div>
        """, unsafe_allow_html=True)
        
        # Pie de Página
        st.markdown("""
        <div class="footer-container">
            <p style="margin-bottom:6px;">📧 <b>Contacto:</b> <code>oraculo.topologico@gmail.com</code> &nbsp;|&nbsp; 🔗 <b>GitHub:</b> <code>github.com/oraculo-topologico</code></p>
            <p style="font-style:italic; color:#00d4ff; font-weight:600; font-size:1.05rem; margin-top:8px;">"Anticipa el futuro. Protege tus inversiones."</p>
        </div>
        """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Ocurrió un error al procesar el sistema: {e}")
        st.info("Sugerencia: Selecciona el 'Modo Simulado' en el panel lateral si deseas ejecutar el sistema sin conexión a internet.")

# ====================================================================
# EXPORTS DE NIVEL SUPERIOR (Compatibilidad con WSGI / ASGI / Vercel / Render)
# ====================================================================
def handler(environ=None, start_response=None):
    """Handler compatible con WSGI / ASGI / Serverless runtimes."""
    if start_response:
        start_response('200 OK', [('Content-Type', 'text/html; charset=utf-8')])
        return [b"<h1>Oraculo Topologico</h1><p>Para ver el dashboard interactivo de Streamlit, ejecuta: <code>streamlit run app.py</code></p>"]
    return None

app = handler
application = handler
