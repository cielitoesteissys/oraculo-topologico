# 🔮 Oráculo Topológico: Detección Temprana de Colapsos de Mercado Mediante Homología Persistente

**XXVI Feria Escolar Nacional de Ciencia y Tecnología — EUREKA 2026**  
*Categoría: "E" | Área: Matemática*

---

### 👥 Equipo de Investigación e Institución
* **Estudiantes Investigadoras:**
  * **Estefany Nicoll Huaccha Medina** (`hm61777890@iesantateresita.edu.pe` | 974 292 064)
  * **Cielito Esteissy Saucedo Gutiérrez** (`sg61777840@iesantateresita.edu.pe` | 973 202 195)
  * **Fiorela Bueno Quiliche** (`bq62366443@iesantateresita.edu.pe` | 949 237 842)
* **Docente Asesora:**
  * **Prof. Celia de los Milagros Mejía Sáenz** (`milagros.mejia@iesantateresita.edu.pe` | 981 824 799)
* **Institución Educativa:**
  * **I.E. Embajadora "Santa Teresita"** (Av. Mario Urteaga N° 360, Cajamarca, Perú)

---

## 📌 ¿Qué es el Oráculo Topológico?

El **"Oráculo Topológico"** es un sistema computacional pionero que aplica conceptos avanzados de **Topología Algebraica**, **Homología Persistente** y **Teoría de Nudos** para modelar la estructura subyacente de las series temporales de Bitcoin (`BTC-USD`) y detectar señales tempranas de inestabilidad y colapsos de mercado antes de que ocurran las caídas de precio.

El núcleo analítico del sistema es el **Índice de Inestabilidad Topológica (IIT)**, calculado a partir de la **Distancia de Wasserstein** entre diagramas de persistencia de ventanas temporales consecutivas de 20 días. Cuando el IIT supera el umbral crítico de **0.70**, el sistema emite una alerta temprana preventiva.

---

## 📊 Parámetros del Sistema (Optimizados)

| Parámetro | Valor Óptimo | Justificación Científica |
| :--- | :--- | :--- |
| **Criptomoneda** | `BTC-USD` (Bitcoin) | Activo líder del mercado con mayor capitalización e impacto sistémico. |
| **Tamaño de Ventana ($w$)** | **20 días** | Optimizado de 50 a 20 días para capturar transiciones rápidas con menor latencia computacional. |
| **Umbral de Alerta IIT** | **0.70** | Determinado empíricamente para maximizar la sensibilidad y minimizar falsas alarmas. |
| **Embedding de Takens** | $d=3, \tau=1$ | Reconstruye el espacio de fase dinámico en 3D (Precio, Volatilidad, Volumen). |

---

## 🔍 Fundamentos Científicos y Matemáticos

1. **Homología Persistente ($H_0, H_1$):** Construye complejos simpliciales de Vietoris-Rips sobre nubes de puntos de retornos logarítmicos $r_t = \ln(P_t / P_{t-1})$ para detectar la formación y persistencia de ciclos y agujeros multidimensionales.
2. **Distancia de Wasserstein ($W_p$):** Cuantifica el costo métrico de deformación entre diagramas de persistencia sucesivos. Un salto en esta distancia denota una ruptura estructural en el mercado.
3. **Teoría de Nudos y Embedding de Takens:** Mediante $v_t = (x_t, x_{t-\tau}, x_{t-2\tau})$, se proyecta la trayectoria en 3D como un nudo matemático. La aparición de un anillo rojo en la visualización simula la detección de un agujero topológico de alerta.
4. **Índice de Inestabilidad Topológica (IIT):**
   $$IIT = w_1 \cdot H_0 + w_2 \cdot H_1 + w_3 \cdot K + w_4 \cdot D_f$$
5. **Modo Simulado (100% Offline):** Diseñado con generadores estocásticos de crisis artificiales para que el sistema funcione en zonas sin conexión a internet como áreas rurales de Cajamarca.

---

## 📈 Resultados Clave de Validación

* **Precisión Global (Accuracy):** **83%** (5 de 6 crisis detectadas).
* **Anticipación Promedio:** **6.3 días** antes de los colapsos.
* **Mejor Caso (Caída China Mayo 2021):** **8 días de anticipación** con alerta emitida previo a la caída principal.
* **Superioridad vs Indicadores Tradicionales:**
  * Frente al **VIX**: +5 días de mayor anticipación y +23% de mayor precisión.
  * Frente al **RSI**: +6 días de mayor anticipación y +43% de mayor precisión.
* **Tiempo de Cómputo:** Menor a 20 segundos por análisis.

---

## 🛠️ Requisitos de Instalación

El proyecto requiere **Python 3.10+**.

```bash
# Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

---

## 🚀 Cómo Ejecutar el Proyecto

### 1. Panel de Control Web Interactivo (Streamlit)
```bash
streamlit run app.py
```
*(Incluye Dashboard 2D con zonas sombreadas de alerta, Nudo 3D interactivo con Plotly, Fundamentos Teóricos y el Póster Científico Oficial).*

### 2. Ejecución Directa en Consola (CLI)
```bash
python scripts/run_analysis.py
```

---

## 📦 Estructura del Proyecto

```text
├── app.py                     # Dashboard interactivo web (Streamlit) con 4 pestañas
├── requirements.txt           # Dependencias (yfinance, ripser, persim, plotly, etc.)
├── Makefile                   # Automatización de setup, run y dashboard
├── README.md                  # Documentación integral del proyecto
├── POSTER.md                  # Póster científico formateado para Eureka 2026
├── data/
│   ├── raw/                   # Datos descargados de Yahoo Finance en caché
│   └── processed/             # Datos procesados y filtrados
├── scripts/
│   └── run_analysis.py        # Script de ejecución CLI para consola
└── src/
    ├── __init__.py
    ├── config.py              # Parámetros globales (BTC-USD, w=20, IIT=0.7)
    ├── data_loader.py         # Descarga Yahoo Finance con fallback offline simulado
    ├── topology.py            # Motor de Homología Persistente y Wasserstein
    └── visualization.py       # Gráficos 2D con alertas y Nudo Topológico 3D
```
