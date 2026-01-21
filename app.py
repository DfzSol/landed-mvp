import streamlit as st
import google.generativeai as genai
import PyPDF2

# --- 1. CONFIGURACIÓN DE PÁGINA Y ESTILO ---
st.set_page_config(
    page_title="Landed.",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS Moderno y Profesional (Elegancia SaaS)
st.markdown("""
    <style>
    /* Importamos una fuente más limpia si es posible */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

    /* Fondo sofisticado (Gris Charcoal en lugar de negro puro) */
    .stApp {
        background-color: #111827; 
        color: #F9FAFB;
        font-family: 'Inter', sans-serif;
    }
    
    /* Títulos limpios y blancos */
    h1, h2, h3 {
        color: #F3F4F6 !important;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
    }
    
    /* Botones: Verde Esmeralda (Éxito/Dinero) con bordes redondeados */
    .stButton>button {
        color: #FFFFFF;
        background-color: #10B981; /* Emerald 500 */
        border: none;
        border-radius: 8px; /* Look moderno */
        font-weight: 600;
        padding: 0.5rem 1rem;
        width: 100%;
        transition: all 0.2s ease-in-out;
    }
    
    /* Efecto Hover (al pasar el mouse) */
    .stButton>button:hover {
        background-color: #059669; /* Un verde más oscuro */
        transform: translateY(-2px); /* Pequeña elevación */
        box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.4);
    }

    /* Cajas de texto más integradas */
    .stTextArea textarea {
        background-color: #1F2937; /* Gray 800 */
        color: #F9FAFB;
        border: 1px solid #374151;
        border-radius: 8px;
    }
    
    /* Borde verde suave al escribir */
    .stTextArea textarea:focus {
        border-color: #10B981;
        box-shadow: 0 0 0 1px #10B981;
    }
    
    /* Ajuste del file uploader */
    .stFileUploader {
        border-radius: 8px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. SEGURIDAD & API ---
try:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
except Exception as e:
    st.error("⚠️ Error de API Key. Asegúrate de tener .streamlit/secrets.toml configurado.")
    st.stop()

# --- 3. FUNCIONES ---
def extract_text_from_pdf(pdf_file):
    """Extrae texto crudo del PDF."""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        return None

def get_gemini_response(prompt_type, cv_text, job_text):
    """
    Lógica principal de IA con manejo de errores robusto.
    Usa 'gemini-1.5-flash-001' para evitar errores de alias en librerías antiguas.
    """
    # Usamos la versión específica para evitar el error 404 de alias
    # Usamos la versión experimental más potente disponible en tu lista
    # Usamos Gemini 2.0 Flash: El equilibrio perfecto entre potencia y gratuidad
   # Usamos la versión EXPERIMENTAL (Gratis y sin límites de cuota "0")
    # Usamos el modelo ESTÁNDAR (El único que Google garantiza gratis siempre)
    # Usamos el alias MAESTRO que aparece en tu lista de diagnóstico
    model_name = 'gemini-flash-latest'

    try:
        model = genai.GenerativeModel(model_name)
        
        if prompt_type == "roast":
            base_prompt = f"""
            Actúa como un reclutador tech cínico, sarcástico y brutalmente honesto.
            Tu misión es hacer un 'Roast' del siguiente CV:
            1. Destroza los clichés aburridos.
            2. Critica el formato si es malo.
            3. Señala las 'Red Flags' con humor ácido.
            4. Al final, da 3 consejos reales pero escritos con tono agresivo-útil.
            
            CV DEL CANDIDATO: {cv_text}
            DESCRIPCIÓN DEL TRABAJO: {job_text}
            """
        else: # Mode: Landed
            base_prompt = f"""
            Actúa como un Coach de Carrera de élite.
            Tu objetivo es optimizar este perfil para garantizar la entrevista.
            1. Reescribe el Resumen Profesional para alinearlo 100% con la oferta.
            2. Extrae 3 'Bullet Points' clave de la experiencia y reescríbelos usando las palabras clave de la oferta.
            3. Mantén un tono ejecutivo, directo y persuasivo.
            
            CV DEL CANDIDATO: {cv_text}
            DESCRIPCIÓN DEL TRABAJO: {job_text}
            """

        # Llamada a la API
        response = model.generate_content(base_prompt)
        return response.text

    except Exception as e:
        # DIAGNÓSTICO DE EMERGENCIA
        # Si falla el modelo específico, listamos qué modelos SÍ están disponibles para tu Key
        error_msg = f"❌ Error conectando con {model_name}: {e}"
        
        try:
            available = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            debug_info = f"\n\n🔍 DIAGNÓSTICO: Tu API Key tiene acceso a estos modelos:\n{available}"
            return error_msg + debug_info
        except:
            return error_msg + "\n(No se pudo recuperar la lista de modelos)."

# --- 4. INTERFAZ DE USUARIO (UI) ---
st.title("Landed.")
st.markdown("### The job is yours. 🚀")
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 1. Upload Your Resume (PDF)")
    uploaded_file = st.file_uploader("Drop your CV here...", type="pdf")

with col2:
    st.markdown("#### 2. Job Description")
    job_description = st.text_area("Paste the JD here...", height=200, placeholder="Pega aquí la oferta de trabajo...")

st.markdown("### 3. Select Mode")
c1, c2 = st.columns(2)

result = None

if uploaded_file and job_description:
    cv_text = extract_text_from_pdf(uploaded_file)
    
    with c1:
        if st.button("🔥 Roast My CV"):
            with st.spinner("Analyzing clichés..."):
                result = get_gemini_response("roast", cv_text, job_description)
                st.subheader("💀 The Verdict")
    
    with c2:
        if st.button("🚀 Get Me Landed"):
            with st.spinner("Optimizing logic..."):
                result = get_gemini_response("landed", cv_text, job_description)
                st.subheader("✨ Optimization Strategy")

    if result:
        st.markdown("---")
        st.markdown(result)

elif uploaded_file is None:
    st.info("👆 Sube tu PDF para activar los botones.")
elif not job_description:
    st.info("👆 Pega la descripción del trabajo para continuar.")