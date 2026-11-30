import io
import re
import json
import base64
import hashlib
import requests
import toml
import streamlit as st
from datetime import date
import db_cloud
import generador_word

try:
    from PIL import Image, ImageOps
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False

MAX_FOTOS_ITEM = 10
MAX_HALLAZGOS_ITEM = 10

st.set_page_config(
    page_title="SGCS PBIP | Terminal Portuario San Nicolás",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# ESTILO VISUAL EJECUTIVO DE ALTO CONTRASTE (CELULAR + PC)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
    }

    /* Sidebar limpio de alto contraste */
    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #cbd5e1 !important;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] h5 {
        color: #0f172a !important;
    }

    /* Tarjeta institucional del Sidebar */
    .sidebar-brand {
        background: linear-gradient(135deg, #0a192f 0%, #133b6e 100%) !important;
        border-left: 4px solid #e63946 !important;
        border-radius: 10px;
        padding: 0.95rem 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 10px rgba(10, 25, 47, 0.14);
    }
    .sidebar-brand-title {
        font-size: 1.02rem !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        letter-spacing: 0.4px;
        margin: 0 !important;
    }
    .sidebar-brand-sub {
        font-size: 0.76rem !important;
        color: #cbd5e1 !important;
        margin: 0.25rem 0 0 0 !important;
    }

    /* Banner Hero Superior con contraste forzado */
    .hero-banner {
        background: linear-gradient(125deg, #0a192f 0%, #133b6e 65%, #1d4e89 100%) !important;
        border-radius: 16px;
        padding: 1.5rem 1.8rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 25px rgba(10, 25, 47, 0.16);
        border-bottom: 4px solid #e63946;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(230, 57, 70, 0.28) !important;
        border: 1px solid rgba(255, 214, 218, 0.5) !important;
        color: #ffffff !important;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.65rem;
    }
    .hero-title {
        margin: 0 !important;
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: #ffffff !important;
        line-height: 1.25 !important;
    }
    .hero-subtitle {
        margin: 0.45rem 0 0 0 !important;
        font-size: 0.92rem !important;
        color: #e2e8f0 !important;
        font-weight: 400;
    }
    .hero-meta {
        margin-top: 0.9rem;
        display: flex;
        flex-wrap: wrap;
        gap: 0.6rem;
    }
    .hero-chip {
        background: rgba(255, 255, 255, 0.14) !important;
        color: #ffffff !important;
        font-size: 0.78rem;
        font-weight: 500;
        padding: 0.3rem 0.75rem;
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.25);
    }
    .hero-chip b {
        color: #ffffff !important;
    }

    /* Pestañas de zonas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        padding-bottom: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px;
        padding: 0.5rem 1.05rem;
        font-weight: 600;
        color: #1e293b !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0f2d52 !important;
        color: #ffffff !important;
        border-color: #0f2d52 !important;
    }
    .stTabs [aria-selected="true"] p {
        color: #ffffff !important;
    }

    /* Tarjetas de ítems */
    .item-card {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 1rem 1.2rem 0.85rem 1.2rem;
        margin-top: 0.75rem;
        margin-bottom: 0.45rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
    }
    .card-ok { border-left: 5px solid #10b981 !important; }
    .card-alert { border-left: 5px solid #ef4444 !important; background-color: #fff5f5 !important; }
    .card-warn { border-left: 5px solid #f59e0b !important; background-color: #fffbeb !important; }

    .item-header {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 10px;
    }
    .item-num-badge {
        display: inline-block;
        background: #0f2d52 !important;
        color: #ffffff !important;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        margin-right: 0.45rem;
    }
    .item-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #0f172a !important;
    }
    .item-sub {
        font-size: 0.82rem;
        color: #475569 !important;
        margin-top: 0.25rem;
    }
    .status-pill {
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        white-space: nowrap;
    }
    .pill-ok { background: #dcfce7 !important; color: #166534 !important; }
    .pill-alert { background: #fee2e2 !important; color: #991b1b !important; }
    .pill-warn { background: #fef3c7 !important; color: #92400e !important; }

    /* Etiqueta de hallazgo interno */
    .hallazgo-badge {
        display: inline-block;
        background: #e2e8f0;
        color: #0f2d52 !important;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.2rem 0.65rem;
        border-radius: 6px;
        border-left: 3px solid #e63946;
    }
    .foto-counter-chip {
        display: inline-block;
        background: #eff6ff;
        color: #1d4ed8 !important;
        border: 1px solid #bfdbfe;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.3rem 0.75rem;
        border-radius: 8px;
        margin-top: 0.3rem;
    }

    /* Grabador de voz estilizado para móvil y PC */
    div[data-testid="stAudioInput"] {
        background: #f8fafc;
        border: 1px dashed #94a3b8;
        border-radius: 10px;
        padding: 0.45rem 0.7rem;
        margin-bottom: 0.45rem;
    }
    div[data-testid="stAudioInput"] label {
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        color: #0f2d52 !important;
    }

    /* Tarjetas de sugerencias IA */
    .ai-box {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 4px solid #2563eb;
        border-radius: 10px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 0.45rem;
    }
    .ai-tag {
        display: inline-block;
        background: #dbeafe;
        color: #1e40af !important;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.14rem 0.55rem;
        border-radius: 999px;
        margin-bottom: 0.35rem;
        text-transform: uppercase;
    }
    .ai-text {
        font-size: 0.87rem;
        color: #0f172a !important;
        line-height: 1.4;
        margin: 0;
    }

    /* KPIs */
    .kpi-card {
        background: #ffffff !important;
        border: 1px solid #cbd5e1;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        text-align: center;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
    }
    .kpi-value { font-size: 1.5rem; font-weight: 800; color: #0a192f !important; }
    .kpi-label { font-size: 0.73rem; font-weight: 600; color: #475569 !important; text-transform: uppercase; margin-top: 0.35rem; }

    /* Botones principales */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #b91c1c 0%, #e63946 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 700 !important;
    }
    div.stDownloadButton > button {
        background: linear-gradient(135deg, #047857 0%, #10b981 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# Inicialización automática de la base de datos en Turso
if "db_initialized_v4" not in st.session_state:
    try:
        db_cloud.init_tablas()
        st.session_state["db_initialized_v4"] = True
    except Exception:
        pass

# ==============================================================================
# DESCUBRIMIENTO AUTOMÁTICO DE MODELOS (PRIORIDAD #1: GEMINI 4 HYDROGEN • BAJO)
# ==============================================================================
MODELOS_RESPALDO = [
    "gemini-4-hydrogen",
    "gemini-3-flash-preview",
    "gemini-3-pro-preview",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]


def obtener_gemini_api_key() -> str:
    """Obtiene GEMINI_API_KEY desde Streamlit Secrets o .streamlit/secrets.toml."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    try:
        cfg = toml.load(".streamlit/secrets.toml")
        if "GEMINI_API_KEY" in cfg:
            return str(cfg["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return ""


@st.cache_data(ttl=300, show_spinner=False)
def consultar_modelos_habilitados(api_key: str) -> list:
    """
    Consulta la API de Google para listar los modelos activos de esta API key
    y coloca Gemini 4 Hydrogen como prioridad #1 seguido de Gemini 3 Flash.
    """
    if not api_key:
        return MODELOS_RESPALDO

    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return MODELOS_RESPALDO

        data = resp.json()
        pares_validos = []
        exclusiones = ("embedding", "imagen", "veo", "aqa", "tts", "robotics", "computer-use", "genie")

        for m in data.get("models", []):
            metodos = m.get("supportedGenerationMethods", [])
            if "generateContent" not in metodos:
                continue
            nombre = m.get("name", "").replace("models/", "").strip()
            display = str(m.get("displayName", "") or "").strip()
            combo = f"{nombre} {display}".lower()

            if not nombre or any(ex in combo for ex in exclusiones):
                continue
            if "gemini" in combo or "hydrogen" in combo:
                pares_validos.append((nombre, display))

        if not pares_validos:
            return MODELOS_RESPALDO

        def prioridad_modelo(par: tuple) -> int:
            combo = f"{par[0]} {par[1]}".lower()
            if "hydrogen" in combo:
                return 0
            if "gemini-4" in combo or "gemini 4" in combo:
                return 1
            if ("gemini-3" in combo or "gemini 3" in combo) and "flash" in combo:
                return 2
            if ("gemini-3" in combo or "gemini 3" in combo) and "pro" in combo:
                return 3
            if "gemini-2.5-flash" in combo and "lite" not in combo:
                return 4
            if "gemini-2.5-flash-lite" in combo:
                return 5
            if "gemini-2.5-pro" in combo:
                return 6
            return 10

        ordenados = sorted(pares_validos, key=prioridad_modelo)
        unicos = list(dict.fromkeys(n for n, _ in ordenados))
        return unicos
    except Exception:
        return MODELOS_RESPALDO


def construir_generation_config(modelo: str, nivel_razonamiento: str, temperatura: float, como_json: bool = False) -> dict:
    """
    Configura el nivel de razonamiento (Bajo / Medio / Alto) para Gemini 4, 3 y 2.5.
    """
    cfg = {"temperature": temperatura}
    if como_json:
        cfg["responseMimeType"] = "application/json"

    ml = modelo.lower()
    mapa_nivel = {"Bajo": "LOW", "Medio": "MEDIUM", "Alto": "HIGH"}
    mapa_budget_g25 = {"Bajo": 1024, "Medio": 8192, "Alto": 24576}

    if "hydrogen" in ml or "gemini-4" in ml or "gemini-3" in ml:
        cfg["thinkingConfig"] = {"thinkingLevel": mapa_nivel.get(nivel_razonamiento, "LOW")}
    elif "gemini-2.5" in ml and "lite" not in ml:
        cfg["thinkingConfig"] = {"thinkingBudget": mapa_budget_g25.get(nivel_razonamiento, 1024)}

    return cfg


def ejecutar_llamada_gemini(
    api_key: str,
    contents: list,
    modelo_preferido: str,
    modelos_disponibles: list,
    nivel_razonamiento: str,
    temperatura: float,
    como_json: bool = False
) -> str:
    """Ejecuta generateContent probando el modelo elegido y haciendo respaldo automático si llega a cuota o falla."""
    candidatos = [modelo_preferido] + [m for m in modelos_disponibles if m != modelo_preferido]
    ultimo_error = "Sin respuesta del servidor"

    for modelo in candidatos:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}"
        gen_cfg = construir_generation_config(modelo, nivel_razonamiento, temperatura, como_json)
        payload = {"contents": contents, "generationConfig": gen_cfg}

        try:
            resp = requests.post(url, json=payload, timeout=30)

            # Si el modelo rechaza thinkingConfig con 400, reintentar sin thinkingConfig
            if resp.status_code == 400 and "thinkingConfig" in gen_cfg:
                gen_cfg_sin_thinking = {k: v for k, v in gen_cfg.items() if k != "thinkingConfig"}
                resp = requests.post(
                    url,
                    json={"contents": contents, "generationConfig": gen_cfg_sin_thinking},
                    timeout=30
                )

            if resp.status_code in (401, 403):
                raise RuntimeError("Clave GEMINI_API_KEY inválida o sin permisos. Verifica tu clave en Google AI Studio.")

            if resp.status_code == 429:
                ultimo_error = f"Cuota temporal alcanzada en {modelo}."
                continue

            if resp.status_code != 200:
                try:
                    detalle = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
                except Exception:
                    detalle = f"HTTP {resp.status_code}"
                ultimo_error = f"{modelo}: {detalle}"
                continue

            data = resp.json()
            partes = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            textos = [p.get("text", "") for p in partes if "text" in p and not p.get("thought", False)]
            resultado = " ".join(textos).strip()
            if resultado:
                return resultado

        except RuntimeError:
            raise
        except Exception as err:
            ultimo_error = f"{modelo}: {err}"
            continue

    raise RuntimeError(f"No se pudo completar la solicitud con IA ({ultimo_error}).")


def transcribir_audio_ia(
    audio_bytes: bytes,
    mime_type: str,
    formato: str,
    ubicacion: str,
    item_desc: str,
    modelo_preferido: str,
    modelos_disponibles: list
) -> str:
    """Transcribe un dictado de voz (celular o PC) a texto limpio PBIP/BASC siempre en nivel Bajo."""
    api_key = obtener_gemini_api_key()
    if not api_key:
        raise ValueError(
            "Falta configurar GEMINI_API_KEY en Streamlit Cloud → Settings → Secrets para usar el dictado por voz."
        )

    audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
    prompt = (
        "Transcribe fielmente al español el siguiente audio dictado por un inspector de seguridad "
        "portuaria en el Terminal Portuario San Nicolás (Shougang Hierro Perú).\n"
        f"Contexto del punto inspeccionado: Formato {formato} | Zona: {ubicacion} | Ítem: {item_desc}.\n"
        "Reglas estrictas:\n"
        "1. Elimina muletillas ('eh', 'mmm', 'este') y corrige puntuación y ortografía.\n"
        "2. Conserva con exactitud todos los números de puertas, candados, fechas, marcas y nombres mencionados.\n"
        "3. Reconoce términos frecuentes del terminal: PBIP, BASC, OPIP, APP, CCTV, S.E.E., Gantry, Cabezo, Garita, Muelle, CORPRISEG.\n"
        "4. NO agregues prefijos como 'a)', 'OBS (1)' ni inventes información que no esté en el audio.\n"
        "5. Devuelve ÚNICAMENTE el texto transcrito limpio. Si el audio solo contiene ruido o silencio, devuelve vacío."
    )

    contents = [{
        "parts": [
            {"text": prompt},
            {
                "inlineData": {
                    "mimeType": mime_type or "audio/wav",
                    "data": audio_b64
                }
            }
        ]
    }]

    return ejecutar_llamada_gemini(
        api_key=api_key,
        contents=contents,
        modelo_preferido=modelo_preferido,
        modelos_disponibles=modelos_disponibles,
        nivel_razonamiento="Bajo",
        temperatura=0.1,
        como_json=False
    )


def generar_3_opciones_ia(
    borrador: str,
    formato: str,
    ubicacion: str,
    item_desc: str,
    modelo_preferido: str,
    modelos_disponibles: list,
    nivel_razonamiento: str
) -> list:
    """Da forma técnica y equilibrada al hallazgo del inspector, sin recomendaciones ni relleno."""
    api_key = obtener_gemini_api_key()
    if not api_key:
        raise ValueError(
            "Falta configurar GEMINI_API_KEY en Streamlit Cloud → Settings → Secrets."
        )

    prompt = (
        "Eres un redactor técnico de reportes de inspección portuaria (PBIP/BASC). "
        "Tu única tarea es dar forma profesional y clara al hallazgo descrito en el borrador del inspector, "
        "sustentando con precisión todos los detalles mencionados.\n\n"
        f"Contexto solo de referencia (no lo repitas si no aporta): "
        f"Formato {formato} | Zona: {ubicacion} | Ítem: {item_desc}.\n"
        f"Borrador del inspector: {borrador}\n\n"
        "REGLAS ESTRICTAS:\n"
        "1. PROHIBIDO RECOMENDAR O SUGERIR ACCIONES: NO indiques qué hacer, ni pidas reparaciones, "
        "cambios o mantenimientos (nunca escribas 'requiere mantenimiento', 'se debe cambiar', "
        "'se recomienda', 'es necesario reparar', 'solicitar revisión', etc.). "
        "Limítate exclusivamente a describir la condición o hecho observado.\n"
        "2. EXTENSIÓN EQUILIBRADA: Ni telegráfico/muy corto ni extenso con relleno. "
        "Sustenta de forma clara cada punto del borrador en 1 o 2 oraciones bien estructuradas.\n"
        "3. CERO FLORO: Evita introducciones vacías como 'Durante la inspección realizada se pudo evidenciar que...', "
        "'con la finalidad de garantizar la seguridad portuaria...' o 'en cumplimiento de la normativa vigente...'.\n"
        "4. FIDELIDAD TOTAL: No inventes fechas, códigos, números de puerta, marcas, causas ni consecuencias "
        "que no estén en el borrador.\n"
        "5. NO pongas prefijos como 'a)', '1)', 'OBS' ni 'Ítem X:'.\n"
        "6. Genera exactamente 3 opciones estrictamente descriptivas (sin recomendaciones):\n"
        "   - Opción 1 (estilo: 'Técnica objetiva'): Directa y precisa, entre 22 y 32 palabras.\n"
        "   - Opción 2 (estilo: 'Descriptiva equilibrada'): Redacción fluida que sustenta claramente cada detalle del borrador, entre 28 y 38 palabras.\n"
        "   - Opción 3 (estilo: 'Formal de reporte'): Tono sobrio y estructurado de informe técnico, entre 30 y 42 palabras.\n\n"
        'Responde ÚNICAMENTE con un JSON válido con esta estructura exacta:\n'
        '{"opciones": [{"estilo": "Técnica objetiva", "texto": "..."}, {"estilo": "Descriptiva equilibrada", "texto": "..."}, {"estilo": "Formal de reporte", "texto": "..."}]}'
    )

    contents = [{"parts": [{"text": prompt}]}]
    texto_raw = ejecutar_llamada_gemini(
        api_key=api_key,
        contents=contents,
        modelo_preferido=modelo_preferido,
        modelos_disponibles=modelos_disponibles,
        nivel_razonamiento=nivel_razonamiento,
        temperatura=0.3,
        como_json=True
    )

    texto_limpio = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto_raw, flags=re.IGNORECASE).strip()
    try:
        parsed = json.loads(texto_limpio)
    except json.JSONDecodeError as e_json:
        raise RuntimeError(f"La IA devolvió un formato inesperado ({e_json}). Intenta nuevamente.")

    opciones = parsed.get("opciones", []) if isinstance(parsed, dict) else parsed
    validas = []
    for idx_o, op in enumerate(opciones[:3]):
        if isinstance(op, dict) and op.get("texto"):
            validas.append({
                "estilo": str(op.get("estilo", f"Opción {idx_o + 1}")),
                "texto": str(op["texto"]).strip()
            })
        elif isinstance(op, str) and op.strip():
            validas.append({
                "estilo": f"Opción {idx_o + 1}",
                "texto": op.strip()
            })

    if not validas:
        raise RuntimeError("La IA no devolvió opciones válidas. Intenta nuevamente.")
    return validas


# ==============================================================================
# CALLBACKS PARA HALLAZGOS Y SUGERENCIAS IA
# ==============================================================================
def agregar_hallazgo_cb(state_key: str, next_key: str):
    if len(st.session_state[state_key]) < MAX_HALLAZGOS_ITEM:
        nuevo_id = st.session_state[next_key]
        st.session_state[state_key].append(nuevo_id)
        st.session_state[next_key] = nuevo_id + 1


def quitar_hallazgo_cb(state_key: str, hid_borrar: int):
    if len(st.session_state[state_key]) > 1 and hid_borrar in st.session_state[state_key]:
        st.session_state[state_key].remove(hid_borrar)


def aplicar_sugerencia_ia_cb(txt_key: str, sug_key: str, texto_elegido: str):
    st.session_state[txt_key] = texto_elegido
    if sug_key in st.session_state:
        del st.session_state[sug_key]


def cerrar_sugerencias_ia_cb(sug_key: str):
    if sug_key in st.session_state:
        del st.session_state[sug_key]


# ==============================================================================
# CATÁLOGO OFICIAL DE FORMATOS PBIP
# ==============================================================================
CATALOGO_FORMATOS = {
    "R01-004-21": {
        "titulo": "R01-004-21 | Equipos Electrónicos de Protección",
        "subtitulo": "Verificación de operatividad de radios, CCTV, teléfonos, alarmas y luces de emergencia",
        "opciones": ["OP", "INP"]
    },
    "R03-004-21": {
        "titulo": "R03-004-21 | Barreras Perimetrales y Accesos",
        "subtitulo": "Inspección de muros, cercos, control de pases, visitas y estacionamientos (32 puntos)",
        "opciones": ["SI", "NO", "N/A", "P/A"]
    },
    "R06-004-21": {
        "titulo": "R06-004-21 | Control e Inspección de Iluminación",
        "subtitulo": "Evaluación de luminarias perimetrales, áreas operativas, muelle, escaleras y luces de emergencia",
        "opciones": ["SI", "NO", "N/A", "P/A"]
    },
    "R07-004-21": {
        "titulo": "R07-004-21 | Puertas de Acceso al Terminal",
        "subtitulo": "Verificación de estructura, supervisión, tableros de llaves, CCTV y registros de acceso",
        "opciones": ["SI", "NO", "N/A", "P/A"]
    },
    "R08-004-21": {
        "titulo": "R08-004-21 | Dispositivos de Cierre, Candados y Llaves",
        "subtitulo": "Control de candados, chapas, puertas peatonales/vehiculares, S.E.E., Gantry y tablero de llaves",
        "opciones": ["SI", "NO", "N/A", "P/A"]
    }
}

INVENTARIO_R01 = [
    {"it": 1, "ubi": "Garita Muelle", "eq": "Radio Base", "marca": "ICOM", "serie": "410-283"},
    {"it": 2, "ubi": "Garita Muelle", "eq": "Radio Portátil con cargador", "marca": "MOTOROLA", "serie": "752EYXH436"},
    {"it": 3, "ubi": "Garita Muelle", "eq": "Detector metales", "marca": "HAND-HELD", "serie": "GP 3003B1"},
    {"it": 4, "ubi": "Garita Muelle", "eq": "Teléfono 3431", "marca": "PANASONIC", "serie": "7HCKJ557818"},
    {"it": 5, "ubi": "Garita Muelle", "eq": "PC", "marca": "HP", "serie": "284160"},
    {"it": 6, "ubi": "Garita Muelle", "eq": "Luces de emergencia", "marca": "EXPLORER", "serie": "S/N"},
    {"it": 7, "ubi": "Garita Muelle", "eq": "Otro: Linterna", "marca": "OPALUX", "serie": "OP-8795R"},
    {"it": 8, "ubi": "Garita Muelle", "eq": "Otro: Linterna del bastón de espejo", "marca": "ENERGIZER", "serie": "S/N"},
    {"it": 9, "ubi": "Garita Muelle", "eq": "Otro: Estabilizador Radio Base", "marca": "América Suooy", "serie": "406-457"},
    {"it": 10, "ubi": "Cabezo", "eq": "Radio Portátil con cargador", "marca": "MOTOROLA", "serie": "752EZ53120"},
    {"it": 11, "ubi": "Cabezo", "eq": "Anexo teléfono 3431", "marca": "PANASONIC", "serie": "KX15105LXW"},
    {"it": 12, "ubi": "Cabezo", "eq": "Altavoz de Muelle", "marca": "GAI –TRONICS", "serie": "S/N"},
    {"it": 13, "ubi": "Cabezo", "eq": "Otro: Linterna", "marca": "ENERGIZER", "serie": "S/N"},
    {"it": 14, "ubi": "Cabezo", "eq": "Otro: Luces de Emergencia", "marca": "ORALUX", "serie": "S/N"},
    {"it": 15, "ubi": "CCTV", "eq": "Equipo de monitoreo- DVR", "marca": "PELCO Y HIKVISION", "serie": "S/N"},
    {"it": 16, "ubi": "CCTV", "eq": "Cámara 1 (Ingreso a IP)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 17, "ubi": "CCTV", "eq": "Cámara 2 (Planta Desaladora)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 18, "ubi": "CCTV", "eq": "Cámara 3 (Garita Principal)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 19, "ubi": "CCTV", "eq": "Cámara 4 (Tanques de Petróleo)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 20, "ubi": "CCTV", "eq": "Cámara 5 (Rompe Olas)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 21, "ubi": "CCTV", "eq": "Cámara 6 (Cabezo Muelle)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 22, "ubi": "CCTV", "eq": "Cámara 7 (Garita Muelle Nueva)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 23, "ubi": "CCTV", "eq": "Cámara 8 (Balanza-Control 4)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 24, "ubi": "CCTV", "eq": "Cámara 9 (Plataforma Muelle SS.EE 10)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 25, "ubi": "CCTV", "eq": "Cámara 10 (Bajo Plataforma Muelle)", "marca": "HIKVISION", "serie": "S/N"},
    {"it": 26, "ubi": "CCTV", "eq": "Altavoz de Muelle", "marca": "GAI - TRONICS", "serie": "S/N"},
    {"it": 27, "ubi": "CCTV", "eq": "Radio Portátil", "marca": "MOTOROLA", "serie": "752EYXH546"},
    {"it": 28, "ubi": "CCTV", "eq": "Teléfono 3119", "marca": "PANASONIC", "serie": "1JBKD119348"},
    {"it": 29, "ubi": "CCTV", "eq": "Alarma", "marca": "SM", "serie": "S/N"},
    {"it": 30, "ubi": "CCTV", "eq": "UPS", "marca": "ALLEN BRADLEY", "serie": "S/N"},
    {"it": 31, "ubi": "CCTV", "eq": "Otro: Luces de emergencia", "marca": "EXPLORER", "serie": "388553"},
    {"it": 32, "ubi": "Móvil", "eq": "Radio VHF fijo", "marca": "ICOM", "serie": "---"},
    {"it": 33, "ubi": "Móvil", "eq": "Radio Portátil", "marca": "MOTOROLA", "serie": "752EZAD507"},
    {"it": 34, "ubi": "Móvil", "eq": "Linterna / faro", "marca": "SM", "serie": "S/N"},
    {"it": 35, "ubi": "OPIP", "eq": "PC (OPIP)", "marca": "HP", "serie": "287-432/ 287-433"},
    {"it": 36, "ubi": "OPIP", "eq": "PC (secretaria)", "marca": "HP", "serie": "287-470/287-471"},
    {"it": 37, "ubi": "OPIP", "eq": "Radio Portátil (canal 14)", "marca": "ICOM IC-M32", "serie": "P6"},
    {"it": 38, "ubi": "OPIP", "eq": "Radio Portátil (canal 14)", "marca": "JVCKENWOOD", "serie": "410-608"},
    {"it": 39, "ubi": "OPIP", "eq": "Radio Portátil (canal 14)", "marca": "JVCKENWOOD", "serie": "410-401"},
    {"it": 40, "ubi": "OPIP", "eq": "Radio Portátil (canal 14)", "marca": "JVCKENWOOD", "serie": "410-403"},
    {"it": 41, "ubi": "OPIP", "eq": "Celular", "marca": "-----------", "serie": "-----------"},
    {"it": 42, "ubi": "OPIP", "eq": "Teléfono 3428 (OPIP)", "marca": "PANASONIC", "serie": "BBKCO67326"},
    {"it": 43, "ubi": "OPIP", "eq": "Teléfono 3510 (Oficina 1)", "marca": "PANASONIC", "serie": "3HBKC094325"}
]

PREGUNTAS_CHECKLIST = {
    "R03-004-21": [
        {"it": 1, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Existe un muro, reja o cerco perimetral adecuado y conforme a los estándares reconocidos de la industria?"},
        {"it": 2, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿El muro, reja o cerco perimetral está intacto?"},
        {"it": 3, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Se inspecciona las murallas de albañilería o ladrillo cada 3 meses para determinar su efectividad y estimar cualquier reparación necesaria debido a erosión y uso?"},
        {"it": 4, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "Si hay murallas de edificios, pisos o techos que formen parte de la barrera ¿Se complementan con otros medios de detección de intrusos, como CCTV o sensores de detección de movimiento?"},
        {"it": 5, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿El área adyacente a las barreras perimétricas están libre de escombros o basura?"},
        {"it": 6, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Son las barreras u otras entradas en las barreras perimetrales, mantenidas en un número mínimo para seguridad y eficiencia de la operación?"},
        {"it": 7, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Las barreras de acceso proveen una protección equivalente a la de la barrera de la cual forman parte?"},
        {"it": 8, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Las puertas de ingreso del exterior están aseguradas?"},
        {"it": 9, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿El encargado del área tiene las llaves de estas puertas?"},
        {"it": 10, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Se usa un sistema de identificación de pase o placa para identificar a todo el personal?"},
        {"it": 11, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿El muro o cercado posee coronamiento de alambre de púas u otro obstáculo?"},
        {"it": 12, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Posee red de luz perimetral?"},
        {"it": 13, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Existen garitas de control?"},
        {"it": 14, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Se requiere de todo el personal que porte una tarjeta de identificación con foto, a la vista, todo el tiempo que trabaje dentro de la instalación?"},
        {"it": 15, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "¿Provee el sistema de identificación en uso, el grado adecuado de seguridad?"},
        {"it": 16, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "El personal al que no se le ha entregado una tarjeta de identificación permanente ¿Es tratado como visita y se le entrega una tarjeta de visita?"},
        {"it": 17, "ubi": "Hoja 1 - Barreras y Accesos", "eq": "En los puntos de acceso, ¿Los guardias comparan los pases con los portadores al ingreso?"},
        {"it": 18, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Es adecuada la supervisión de la identificación del personal y del sistema de control?"},
        {"it": 19, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se registran y controlan los pases y números de serie por procedimientos estrictos de contabilidad?"},
        {"it": 20, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se reemplazan las tarjetas de identificación perdidas con TI con diferente número de serie?"},
        {"it": 21, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se ha establecido un procedimiento para la entrega de pases temporales para los individuos que olvidaron su pase permanente?"},
        {"it": 22, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Son los pases de un diseño y apariencia tales que permitan a los guardias y otro personal reconocer rápida y positivamente las autorizaciones y limitaciones aplicables al portador?"},
        {"it": 23, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Existe un procedimiento para exigir la devolución del pase de identificación al término del empleo o asignación?"},
        {"it": 24, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Les está prohibido a los choferes de camiones, vendedores y otros visitantes el ingreso a las oficinas, excepto para lo requerido por el negocio, y solamente el personal autorizado está permitido en las bodegas?"},
        {"it": 25, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se mantiene y está fácilmente accesible un registro permanente de visitas?"},
        {"it": 26, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se efectúan inspecciones administrativas aleatorias a los vehículos que ingresan a las instalaciones?"},
        {"it": 27, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Es el acceso a las áreas de estacionamiento supervisado y restringido por un sistema de permiso para los vehículos particulares y de contratistas?"},
        {"it": 28, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se mantiene registros de permisos de estacionamiento que incluyan parear al personal con el número de permiso y de placa patente?"},
        {"it": 29, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Se exige a todos los vehículos estacionar en las áreas designadas?"},
        {"it": 30, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Está el estacionamiento para empleados, estibadores y visitantes, alejado al menos 20 metros de los muelles y dársenas y fuera de las áreas operacionales, de manejo de carga y de almacenamiento?"},
        {"it": 31, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Están todos los permisos temporales de estacionamiento entregados a vendedores y visitantes, circunscritos a determinada área?"},
        {"it": 32, "ubi": "Hoja 2 - Pases y Estacionamiento", "eq": "¿Están aseguradas apropiadamente todas las aberturas tales como las cámaras de alcantarillado y de servicios y cualquier otra que permita acceso a la Instalación?"}
    ],
    "R06-004-21": [
        {"it": 1, "ubi": "Iluminación General", "eq": "¿La iluminación perimetral es adecuada?"},
        {"it": 2, "ubi": "Iluminación General", "eq": "¿La iluminación del Área Operativa del Terminal es adecuada?"},
        {"it": 3, "ubi": "Iluminación General", "eq": "¿Las áreas de talleres se encuentran iluminadas?"},
        {"it": 4, "ubi": "Iluminación General", "eq": "¿Las áreas de almacenaje están bien iluminadas?"},
        {"it": 5, "ubi": "Iluminación General", "eq": "¿Las áreas de embarque y recepción de carga están debidamente iluminadas?"},
        {"it": 6, "ubi": "Iluminación General", "eq": "¿Las puertas principales de acceso, zonas de carga y áreas restringidas están correctamente iluminadas?"},
        {"it": 7, "ubi": "Iluminación General", "eq": "¿Los parqueaderos se encuentran correctamente iluminados?"},
        {"it": 8, "ubi": "Iluminación General", "eq": "¿Las áreas restringidas poseen sistema de iluminación de emergencia?"},
        {"it": 9, "ubi": "Iluminación General", "eq": "¿Se mantienen limpios los postes y luminarias del Terminal?"},
        {"it": 10, "ubi": "Iluminación General", "eq": "¿Los interruptores se encuentran en buen estado?"},
        {"it": 11, "ubi": "Iluminación General", "eq": "¿Las luminarias de la parte inferior del muelle están operativas?"},
        {"it": 12, "ubi": "Iluminación General", "eq": "¿La iluminación de la parte inferior del muelle es apropiada?"},
        {"it": 13, "ubi": "Iluminación General", "eq": "¿Se cuenta con reflectores o faros piratas?"},
        {"it": 14, "ubi": "Escaleras y Emergencia", "eq": "a.- Gantry (¿Las escalas o escaleras se encuentran iluminadas?)"},
        {"it": 15, "ubi": "Escaleras y Emergencia", "eq": "b.- Muelle (¿Las escalas o escaleras se encuentran iluminadas?)"},
        {"it": 16, "ubi": "Escaleras y Emergencia", "eq": "c.- Cabezo (¿Las escalas o escaleras se encuentran iluminadas?)"},
        {"it": 17, "ubi": "Escaleras y Emergencia", "eq": "¿Existen luces de emergencia?"},
        {"it": 18, "ubi": "Escaleras y Emergencia", "eq": "¿Se cumple el programa de mantenimiento?"}
    ],
    "R07-004-21": [
        {"it": 1, "ubi": "Puertas de Acceso", "eq": "¿Las puertas de acceso al terminal son adecuadas en cuanto a su estructura?"},
        {"it": 2, "ubi": "Puertas de Acceso", "eq": "¿Las puertas de acceso al Terminal son controladas por personal de seguridad?"},
        {"it": 3, "ubi": "Puertas de Acceso", "eq": "¿Los operadores de las puertas son supervisados?"},
        {"it": 4, "ubi": "Puertas de Acceso", "eq": "¿Las puertas tienen candados o chapas que dificultan un fácil acceso a personal no autorizado?"},
        {"it": 5, "ubi": "Puertas de Acceso", "eq": "¿El encargado del área mantiene las llaves de las puertas?"},
        {"it": 6, "ubi": "Puertas de Acceso", "eq": "¿El tablero de llaves permanece cerrado y en lugar seguro?"},
        {"it": 7, "ubi": "Puertas de Acceso", "eq": "¿La llave que abre el tablero de llaves se conserva en sobre lacrado?"},
        {"it": 8, "ubi": "Puertas de Acceso", "eq": "¿El área adyacente a las puertas está libre de obstáculos como escombros y basura?"},
        {"it": 9, "ubi": "Puertas de Acceso", "eq": "¿Se cuenta con algún sistema de registro que incluya fotografía para personas y vehículos?"},
        {"it": 10, "ubi": "Puertas de Acceso", "eq": "¿Las puertas están monitoreadas por CCTV y se cuenta con central de monitoreo y grabación de este sistema?"},
        {"it": 11, "ubi": "Puertas de Acceso", "eq": "¿Se cuenta con un sistema que registra la hora de ingreso y salida de las personas y vehículos que usan las puertas?"},
        {"it": 12, "ubi": "Puertas de Acceso", "eq": "¿El número de puertas de la instalación es el mínimo necesario que requiere la instalación para el acceso de personas y carga?"},
        {"it": 13, "ubi": "Puertas de Acceso", "eq": "¿Las puertas al estar cerradas proporcionan tanta seguridad como las barreras perimétricas de la cual forman parte?"}
    ],
    "R08-004-21": [
        {"it": 1, "ubi": "Candados y Control de Llaves", "eq": "¿Las puertas y ventanas que dan al exterior cuentan con dispositivos y candados para su protección?"},
        {"it": 2, "ubi": "Candados y Control de Llaves", "eq": "¿Las llaves son debidamente guardadas y controladas?"},
        {"it": 3, "ubi": "Candados y Control de Llaves", "eq": "¿Se les da un mantenimiento apropiado a los dispositivos de cierre y seguros?"},
        {"it": 4, "ubi": "Candados y Control de Llaves", "eq": "¿Los candados son cambiados regularmente?"},
        {"it": 5, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso peatonal está en buen estado?"},
        {"it": 6, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso vehicular está en buen estado?"},
        {"it": 7, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso a la garita de control está en buen estado?"},
        {"it": 8, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso al CCTV está en buen estado?"},
        {"it": 9, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso a las S.E.E. están en buen estado?"},
        {"it": 10, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de acceso a la caseta de control del gantry está en buen estado?"},
        {"it": 11, "ubi": "Candados y Control de Llaves", "eq": "¿El candado, chapa o seguro de la puerta de la garita del cabezo está en buen estado?"},
        {"it": 12, "ubi": "Candados y Control de Llaves", "eq": "¿Todas las otras áreas que deben poseer dispositivos de cierre y candados cuentan con estos mecanismos de seguridad?"},
        {"it": 13, "ubi": "Candados y Control de Llaves", "eq": "¿Las llaves están separadas de acuerdo a la sensibilidad en diferentes dispositivos de almacenamiento?"},
        {"it": 14, "ubi": "Candados y Control de Llaves", "eq": "¿Las llaves son guardadas en un lugar establecido al finalizar la jornada de trabajo?"},
        {"it": 15, "ubi": "Candados y Control de Llaves", "eq": "¿Existe procedimiento de control de llaves?"},
        {"it": 16, "ubi": "Candados y Control de Llaves", "eq": "¿Está implementado tablero de control de llaves?"},
        {"it": 17, "ubi": "Candados y Control de Llaves", "eq": "¿El Agente domina el procedimiento a seguir para el empleo del tablero de control de llaves?"}
    ]
}


def optimizar_y_codificar_b64(archivo_subido) -> str:
    """Corrige orientación EXIF de cámara móvil, comprime a JPEG liviano y codifica en Base64."""
    if archivo_subido is None:
        return None
    raw_bytes = archivo_subido.getvalue()
    if not PIL_DISPONIBLE:
        return base64.b64encode(raw_bytes).decode("utf-8")

    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.thumbnail((720, 720), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=68, optimize=True)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return base64.b64encode(raw_bytes).decode("utf-8")


# ==============================================================================
# BARRA LATERAL EJECUTIVA
# ==============================================================================
api_key_actual = obtener_gemini_api_key()
ia_activa = bool(api_key_actual)
micro_disponible = hasattr(st, "audio_input")
modelos_disponibles = consultar_modelos_habilitados(api_key_actual) if ia_activa else MODELOS_RESPALDO

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <p class="sidebar-brand-title">⚓ SHP • TP SAN NICOLÁS</p>
        <p class="sidebar-brand-sub">Sistema Digital de Inspecciones PBIP / BASC</p>
    </div>
    """, unsafe_allow_html=True)

    formato_sel = st.selectbox(
        "📂 Formato Oficial de Inspección",
        options=list(CATALOGO_FORMATOS.keys()),
        format_func=lambda k: CATALOGO_FORMATOS[k]["titulo"]
    )

    st.divider()
    st.markdown("##### 📌 Datos de la Inspección")
    fecha = st.date_input("Fecha de Inspección", date.today())
    turno = st.radio("Turno Operativo", ["Diurno", "Nocturno"], horizontal=True)
    responsable = st.selectbox("Inspector / Responsable", ["OPIP", "Supervisor de Protección", "APP de Guardia"])

    st.divider()
    st.markdown("##### 🧠 Asistente IA y Voz")
    modelo_ia_sel = st.selectbox(
        "Modelo Gemini activo (detectado):",
        options=modelos_disponibles,
        index=0
    )
    nivel_razonamiento_sel = st.select_slider(
        "Nivel de razonamiento:",
        options=["Bajo", "Medio", "Alto"],
        value="Bajo"
    )

    st.divider()
    st.markdown("##### 🔍 Consultar Folio Histórico")
    folio_antiguo = st.number_input("Número de Folio ID:", min_value=1, value=1, step=1)
    if st.button("📄 Reimprimir Folio", use_container_width=True):
        try:
            with st.spinner("Generando documento histórico..."):
                doc_ant = generador_word.generar_desde_plantilla(inspeccion_id=int(folio_antiguo))
            with open(doc_ant, "rb") as f:
                st.download_button(
                    label=f"⬇️ Descargar Folio #{folio_antiguo}",
                    data=f,
                    file_name=doc_ant,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
        except Exception as err:
            st.error(f"Error: {err}")

    st.divider()
    estado_ia_lbl = (
        f"✨ {modelo_ia_sel} ({nivel_razonamiento_sel})"
        if ia_activa
        else "⚠️ Falta GEMINI_API_KEY"
    )
    st.caption(f"{estado_ia_lbl} | Streamlit v{st.__version__}")

# ==============================================================================
# ENCABEZADO HERO CORPORATIVO
# ==============================================================================
info_fmt = CATALOGO_FORMATOS[formato_sel]
fecha_str_bonita = fecha.strftime("%d/%m/%Y")

st.markdown(f"""
<div class="hero-banner">
    <div class="hero-badge">SGCS • CÓDIGO PBIP / BASC</div>
    <div class="hero-title">{info_fmt['titulo']}</div>
    <p class="hero-subtitle">{info_fmt['subtitulo']}</p>
    <div class="hero-meta">
        <span class="hero-chip">📅 Fecha: <b>{fecha_str_bonita}</b></span>
        <span class="hero-chip">🕒 Turno: <b>{turno}</b></span>
        <span class="hero-chip">👤 Inspector: <b>{responsable}</b></span>
        <span class="hero-chip">📷 Hasta <b>{MAX_FOTOS_ITEM} fotos</b> por ítem</span>
        <span class="hero-chip">🧠 IA: <b>{modelo_ia_sel}</b> (Razonamiento <b>{nivel_razonamiento_sel}</b>)</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# CUERPO DE EVALUACIÓN POR ZONAS (HALLAZGOS MÚLTIPLES + DICTADO VOZ + IA)
# ==============================================================================
items_actuales = INVENTARIO_R01 if formato_sel == "R01-004-21" else PREGUNTAS_CHECKLIST[formato_sel]
opciones_estado = info_fmt["opciones"]
estado_alerta = "INP" if formato_sel == "R01-004-21" else "NO"

zonas = []
for item in items_actuales:
    if item["ubi"] not in zonas:
        zonas.append(item["ubi"])

tabs = st.tabs([f"📍 {z}" for z in zonas])
respuestas = []

for idx, zona in enumerate(zonas):
    with tabs[idx]:
        items_zona = [e for e in items_actuales if e["ubi"] == zona]
        for eq in items_zona:
            key_prefix = f"{formato_sel}_{eq['it']}"
            est_prev = st.session_state.get(f"est_{key_prefix}", opciones_estado[0])

            if est_prev in ["OP", "SI"]:
                card_cls, pill_cls, pill_txt = "card-ok", "pill-ok", f"✓ {est_prev}"
            elif est_prev == estado_alerta:
                card_cls, pill_cls, pill_txt = "card-alert", "pill-alert", f"✕ {est_prev}"
            else:
                card_cls, pill_cls, pill_txt = "card-warn", "pill-warn", f"• {est_prev}"

            sub_info = (
                f"Marca: <b>{eq.get('marca', '-')}</b> &nbsp;•&nbsp; Serie: <b>{eq.get('serie', '-')}</b>"
                if formato_sel == "R01-004-21"
                else "Punto de verificación normativa PBIP"
            )

            st.markdown(f"""
            <div class="item-card {card_cls}">
                <div class="item-header">
                    <div>
                        <span class="item-num-badge">#{eq['it']:02d}</span>
                        <span class="item-title">{eq['eq']}</span>
                        <div class="item-sub">{sub_info}</div>
                    </div>
                    <span class="status-pill {pill_cls}">{pill_txt}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_est, col_chk = st.columns([1.5, 1.5])
            with col_est:
                estado = st.radio(
                    f"Estado {eq['it']}",
                    options=opciones_estado,
                    horizontal=True,
                    key=f"est_{key_prefix}",
                    label_visibility="collapsed"
                )
            with col_chk:
                tiene_obs = st.checkbox(
                    f"📝 Registrar Hallazgos / Voz / Fotos (hasta {MAX_FOTOS_ITEM} fotos)",
                    value=(estado == estado_alerta),
                    key=f"chk_{key_prefix}"
                )

            hallazgos_item = []

            if tiene_obs or (estado == estado_alerta):
                state_key = f"h_ids_{key_prefix}"
                next_key = f"h_next_{key_prefix}"
                if state_key not in st.session_state:
                    st.session_state[state_key] = [1]
                    st.session_state[next_key] = 2

                fotos_usadas_item = 0
                lista_ids = st.session_state[state_key]

                for idx_h, hid in enumerate(lista_ids):
                    letra = chr(97 + idx_h) if idx_h < 26 else str(idx_h + 1)
                    txt_key = f"obs_{key_prefix}_{hid}"
                    sug_key = f"ia_sug_{key_prefix}_{hid}"
                    aud_key = f"aud_{key_prefix}_{hid}"
                    aud_hash_key = f"aud_hash_{key_prefix}_{hid}"
                    aud_err_key = f"aud_err_{key_prefix}_{hid}"

                    with st.container(border=True):
                        c_hdr_l, c_hdr_r = st.columns([4, 1])
                        with c_hdr_l:
                            st.markdown(
                                f'<span class="hallazgo-badge">Hallazgo {letra}) — Ítem #{eq["it"]:02d}</span>',
                                unsafe_allow_html=True
                            )
                        with c_hdr_r:
                            if len(lista_ids) > 1:
                                st.button(
                                    "🗑️ Quitar",
                                    key=f"del_{key_prefix}_{hid}",
                                    on_click=quitar_hallazgo_cb,
                                    args=(state_key, hid),
                                    use_container_width=True
                                )

                        c_obs, c_fot = st.columns([1.35, 1.15])
                        with c_obs:
                            if micro_disponible:
                                audio_grabado = st.audio_input(
                                    f"🎙️ Dictar hallazgo {letra}) por voz (toca el micrófono, habla y detén):",
                                    key=aud_key
                                )
                                if audio_grabado is not None:
                                    audio_bytes = audio_grabado.getvalue()
                                    audio_hash = hashlib.md5(audio_bytes).hexdigest()
                                    if st.session_state.get(aud_hash_key) != audio_hash:
                                        st.session_state[aud_hash_key] = audio_hash
                                        st.session_state.pop(aud_err_key, None)
                                        try:
                                            with st.spinner("🎙️ Transcribiendo dictado de voz..."):
                                                texto_dictado = transcribir_audio_ia(
                                                    audio_bytes=audio_bytes,
                                                    mime_type=audio_grabado.type or "audio/wav",
                                                    formato=formato_sel,
                                                    ubicacion=eq["ubi"],
                                                    item_desc=eq["eq"],
                                                    modelo_preferido=modelo_ia_sel,
                                                    modelos_disponibles=modelos_disponibles
                                                )
                                            if texto_dictado:
                                                previo = st.session_state.get(txt_key, "").strip()
                                                st.session_state[txt_key] = (
                                                    f"{previo} {texto_dictado}".strip()
                                                    if previo
                                                    else texto_dictado
                                                )
                                            else:
                                                st.session_state[aud_err_key] = (
                                                    "No se detectó voz clara en la grabación. "
                                                    "Intenta hablar más cerca del micrófono."
                                                )
                                        except Exception as err_aud:
                                            st.session_state[aud_err_key] = str(err_aud)
                                else:
                                    st.session_state.pop(aud_hash_key, None)

                                if st.session_state.get(aud_err_key):
                                    st.warning(f"⚠️ {st.session_state[aud_err_key]}")
                            else:
                                st.info("🎙️ Actualiza Streamlit (`pip install --upgrade streamlit`) para habilitar el micrófono.")

                            txt_h = st.text_area(
                                f"Descripción del hallazgo {letra}):",
                                key=txt_key,
                                placeholder="Dicta con el micrófono arriba o escribe una idea breve y pulsa ✨ Redactar con IA...",
                                height=95
                            )

                            if st.button(
                                f"✨ Redactar con IA (3 opciones • {nivel_razonamiento_sel})",
                                key=f"btn_ia_{key_prefix}_{hid}",
                                use_container_width=True
                            ):
                                borrador_actual = st.session_state.get(txt_key, "").strip()
                                if not borrador_actual:
                                    st.warning("✍️ Dicta o escribe primero un borrador breve del hallazgo para que la IA lo redacte.")
                                else:
                                    try:
                                        with st.spinner(f"✨ Redactando con {modelo_ia_sel} (razonamiento {nivel_razonamiento_sel.lower()})..."):
                                            st.session_state[sug_key] = generar_3_opciones_ia(
                                                borrador=borrador_actual,
                                                formato=formato_sel,
                                                ubicacion=eq["ubi"],
                                                item_desc=eq["eq"],
                                                modelo_preferido=modelo_ia_sel,
                                                modelos_disponibles=modelos_disponibles,
                                                nivel_razonamiento=nivel_razonamiento_sel
                                            )
                                    except Exception as err_ia:
                                        st.error(f"⚠️ {err_ia}")

                        with c_fot:
                            archivos_h = st.file_uploader(
                                f"📷 Foto(s) del hallazgo {letra}) (opcional):",
                                type=["jpg", "jpeg", "png"],
                                accept_multiple_files=True,
                                key=f"fot_{key_prefix}_{hid}"
                            )
                            fotos_h_b64 = []
                            if archivos_h:
                                cupo_restante = max(0, MAX_FOTOS_ITEM - fotos_usadas_item)
                                if len(archivos_h) > cupo_restante:
                                    st.warning(
                                        f"⚠️ Límite de {MAX_FOTOS_ITEM} fotos por ítem alcanzado. "
                                        f"Solo se incluirán {cupo_restante} foto(s) en este hallazgo."
                                    )
                                seleccionadas = archivos_h[:cupo_restante]
                                if seleccionadas:
                                    cols_prev = st.columns(min(3, len(seleccionadas)))
                                    for idx_f, arch in enumerate(seleccionadas):
                                        b64_img = optimizar_y_codificar_b64(arch)
                                        if b64_img:
                                            fotos_h_b64.append(b64_img)
                                        with cols_prev[idx_f % 3]:
                                            st.image(arch, caption=f"{letra}) Foto {idx_f + 1}", use_container_width=True)
                                    fotos_usadas_item += len(seleccionadas)

                        if sug_key in st.session_state and st.session_state[sug_key]:
                            st.markdown("**✨ Elige una redacción sugerida:**")
                            opciones_ia = st.session_state[sug_key]
                            cols_ia = st.columns(len(opciones_ia))
                            for idx_op, op_data in enumerate(opciones_ia):
                                with cols_ia[idx_op]:
                                    st.markdown(
                                        f'<div class="ai-box">'
                                        f'<div class="ai-tag">Opción {idx_op + 1} • {op_data["estilo"]}</div>'
                                        f'<p class="ai-text">{op_data["texto"]}</p>'
                                        f'</div>',
                                        unsafe_allow_html=True
                                    )
                                    st.button(
                                        f"✅ Usar opción {idx_op + 1}",
                                        key=f"use_ia_{key_prefix}_{hid}_{idx_op}",
                                        on_click=aplicar_sugerencia_ia_cb,
                                        args=(txt_key, sug_key, op_data["texto"]),
                                        use_container_width=True
                                    )
                            st.button(
                                "✖️ Cerrar sugerencias",
                                key=f"close_ia_{key_prefix}_{hid}",
                                on_click=cerrar_sugerencias_ia_cb,
                                args=(sug_key,)
                            )

                        if txt_h.strip() or fotos_h_b64:
                            hallazgos_item.append({
                                "texto": txt_h.strip(),
                                "fotos": fotos_h_b64
                            })

                c_add, c_cnt = st.columns([1.6, 1.4])
                with c_add:
                    if len(lista_ids) < MAX_HALLAZGOS_ITEM:
                        st.button(
                            f"➕ Añadir otro hallazgo al Ítem #{eq['it']:02d}",
                            key=f"add_{key_prefix}",
                            on_click=agregar_hallazgo_cb,
                            args=(state_key, next_key)
                        )
                    else:
                        st.caption(f"Máximo de {MAX_HALLAZGOS_ITEM} hallazgos alcanzado en este ítem.")
                with c_cnt:
                    st.markdown(
                        f'<div style="text-align:right;"><span class="foto-counter-chip">'
                        f'📸 Fotos en Ítem #{eq["it"]:02d}: <b>{fotos_usadas_item} / {MAX_FOTOS_ITEM}</b>'
                        f'</span></div>',
                        unsafe_allow_html=True
                    )

            respuestas.append({
                "it": eq["it"],
                "ubi": eq["ubi"],
                "eq": eq["eq"],
                "marca": eq.get("marca", ""),
                "serie": eq.get("serie", ""),
                "estado": estado,
                "hallazgos": hallazgos_item
            })

# ==============================================================================
# PANEL DE RESUMEN KPI Y GUARDADO EN LA NUBE
# ==============================================================================
st.divider()
total_it = len(respuestas)
total_ok = sum(1 for r in respuestas if r["estado"] in ["OP", "SI"])
total_hallazgos = sum(len(r["hallazgos"]) for r in respuestas)
total_items_obs = sum(1 for r in respuestas if len(r["hallazgos"]) > 0)
total_fotos_gral = sum(len(h["fotos"]) for r in respuestas for h in r["hallazgos"])
pct_conf = (total_ok / total_it * 100) if total_it > 0 else 0

st.markdown("#### 📊 Resumen de la Inspección en Curso")
st.progress(pct_conf / 100, text=f"Índice de Conformidad / Operatividad: {pct_conf:.1f}% ({total_ok} de {total_it} ítems)")

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-value">{formato_sel}</div><div class="kpi-label">Formato Activo</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-value" style="color:#059669;">{total_ok} / {total_it}</div><div class="kpi-label">Conformes / OP</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-value" style="color:#dc2626;">{total_hallazgos}</div><div class="kpi-label">Hallazgos ({total_items_obs} ítems)</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-value" style="color:#2563eb;">{total_fotos_gral}</div><div class="kpi-label">Fotos Adjuntas</div></div>', unsafe_allow_html=True)

st.write("")
obs_gral = st.text_input(
    "Comentario General (Se mostrará en el Word únicamente si no hay observaciones registradas):",
    "Sin observaciones."
)

if st.button("💾 GUARDAR INSPECCIÓN EN LA NUBE Y GENERAR WORD OFICIAL", type="primary", use_container_width=True):
    try:
        with st.spinner("1/2 Sincronizando hallazgos y fotografías con Turso Cloud..."):
            sql_cab = """
            INSERT INTO inspecciones_cabecera (codigo_formato, fecha_inspeccion, responsable_inspeccion, turno, observacion_general)
            VALUES (?, ?, ?, ?, ?);
            """
            db_cloud.ejecutar_sql(sql_cab, [formato_sel, str(fecha), responsable, turno, obs_gral])

            res_id = db_cloud.ejecutar_sql("SELECT MAX(id) FROM inspecciones_cabecera;")
            cab_id = int(res_id["rows"][0][0]["value"])

            for r in respuestas:
                hallazgos_r = r["hallazgos"]
                if len(hallazgos_r) == 1:
                    obs_resumen = hallazgos_r[0]["texto"]
                elif len(hallazgos_r) > 1:
                    obs_resumen = "\n".join(
                        f"{chr(97 + i)}) {h['texto']}" for i, h in enumerate(hallazgos_r) if h["texto"]
                    )
                else:
                    obs_resumen = ""

                fotos_json_str = (
                    json.dumps({"v": 2, "hallazgos": hallazgos_r})
                    if hallazgos_r
                    else None
                )

                sql_det = """
                INSERT INTO inspecciones_detalle
                (cabecera_id, item_nro, ubicacion, equipo_elemento, marca, serie, estado_operativo, observacion_item, accion_correctiva, foto_1, foto_2, fotos_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """
                db_cloud.ejecutar_sql(sql_det, [
                    cab_id,
                    r["it"],
                    r["ubi"],
                    r["eq"],
                    r["marca"],
                    r["serie"],
                    r["estado"],
                    obs_resumen,
                    "",
                    None,
                    None,
                    fotos_json_str
                ])

        with st.spinner("2/2 Compilando formato Word oficial con hallazgos ordenados y bordes completos..."):
            archivo_generado = generador_word.generar_desde_plantilla(inspeccion_id=cab_id)
            st.success(
                f"✅ ¡Inspección {formato_sel} guardada con éxito! "
                f"(Folio N° {cab_id} — {total_hallazgos} hallazgos y {total_fotos_gral} fotos procesadas)"
            )

            with open(archivo_generado, "rb") as f:
                st.download_button(
                    label=f"⬇️ DESCARGAR FORMATO OFICIAL {formato_sel} (FOLIO #{cab_id})",
                    data=f,
                    file_name=archivo_generado,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
    except Exception as e:
        st.error(f"❌ Error al procesar la inspección: {e}")
