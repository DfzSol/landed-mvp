import streamlit as st
import google.generativeai as genai
import PyPDF2
import plotly.graph_objects as go
from docx import Document
import json
import io

# --- 1. CONFIGURACIÓN DE PÁGINA Y ESTILO (Mint & Charcoal Theme) ---
st.set_page_config(
    page_title="Landed. | AI Resume Optimizer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS implementation
st.markdown("""
<style>
    /* Fuente Moderna */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

    /* Fondo Global - Dark Charcoal */
    .stApp {
        background-color: #111827; 
        color: #F9FAFB;
        font-family: 'Inter', sans-serif;
    }

    /* Títulos limpios */
    h1, h2, h3 {
        color: #F3F4F6 !important;
        font-weight: 800;
        font-family: 'Inter', sans-serif;
    }

    /* Botones - Mint Green / Emerald */
    .stButton>button {
        color: #111827;
        background-color: #10B981; /* Mint Green */
        border: none;
        border-radius: 8px;
        font-weight: 700;
        padding: 0.6rem 1.2rem;
        transition: all 0.2s;
    }
    
    .stButton>button:hover {
        background-color: #34D399; /* Lighter Mint */
        transform: translateY(-2px);
        box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.4);
    }

    /* Inputs y Text Areas */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #1F2937; /* Gray 800 */
        color: #F9FAFB;
        border: 1px solid #374151;
        border-radius: 8px;
    }
    
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #10B981;
        box-shadow: 0 0 0 1px #10B981;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: #1F2937;
        border-radius: 8px;
        padding: 5px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 5px;
        color: #9CA3AF;
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        background-color: #111827;
        color: #10B981;
    }
    
    /* Social Card Style */
    .social-card {
        background-color: #1F2937;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #10B981;
        margin-top: 20px;
    }
    
    .viral-text {
        font-family: 'Courier New', monospace;
        color: #34D399;
        font-size: 1.1em;
    }

</style>
""", unsafe_allow_html=True)

# --- 2. CONFIGURACIÓN API (Seguridad y Resiliencia) ---
try:
    # Usamos st.secrets para producción
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
except Exception as e:
    st.error("⚠️ API Key Error: Please set GOOGLE_API_KEY in .streamlit/secrets.toml")
    st.stop()

# --- 3. FUNCIONES CORE ---

def extract_text_from_pdf(pdf_file):
    """Extrae texto crudo del PDF con PyPDF2."""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        return None

def get_gemini_stream(prompt):
    """Generador para efecto máquina de escribir (Streaming)."""
    try:
        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            yield chunk.text
    except Exception as e:
        yield f"⚠️ API Error: {str(e)}"

def get_ats_score(cv_text, job_text):
    """Consulta específica para obtener el Score ATS y Título Gamificado."""
    prompt = f"""
    Act as an ATS (Applicant Tracking System) Scanner.
    Analyze the match between the CV and Job Description.
    
    Return ONLY a JSON object with this exact structure (no markdown formatting):
    {{
        "score": <integer_0_to_100>,
        "missing_keywords": ["list", "of", "missing", "skills"],
        "title": "<Gamified_Title_Like_StartUp_Zombie>"
    }}
    
    CV: {cv_text[:2000]}
    JOB: {job_text[:2000]}
    """
    try:
        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(prompt)
        cleaned_text = response.text.replace('```json', '').replace('```', '').strip()
        data = json.loads(cleaned_text)
        return data
    except Exception:
        # Fallback safe values
        return {"score": 50, "missing_keywords": ["Error parsing"], "title": "Mystery Candidate"}

def create_docx_report(content):
    """Genera archivo .docx descargable."""
    doc = Document()
    doc.add_heading('Landed. Optimization Report', 0)
    doc.add_paragraph(content)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

def create_gauge_chart(score):
    """Crea velocímetro visual para ATS Score."""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "ATS Compatibility Score", 'font': {'color': "white", 'size': 24}},
        number = {'font': {'color': "#10B981"}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': "#10B981"},
            'bgcolor': "#1F2937",
            'borderwidth': 2,
            'bordercolor': "#374151",
            'steps': [
                {'range': [0, 50], 'color': '#EF4444'}, # Red
                {'range': [50, 80], 'color': '#F59E0B'}  # Yellow
            ],
        }
    ))
    fig.update_layout(paper_bgcolor = "rgba(0,0,0,0)", font = {'color': "white", 'family': "Inter"})
    return fig


# --- 4. UI INTERFACE ---

# Sidebar: Monetization & Credits
with st.sidebar:
    st.image("https://em-content.zobj.net/source/microsoft-teams/363/rocket_1f680.png", width=50)
    st.title("Landed.")
    st.markdown("---")
    st.subheader("💡 Support the dev")
    st.markdown("""
    Did this tool get you an interview?
    
    [**🍺 Buy me a beer**](https://www.buymeacoffee.com)
    """)
    st.markdown("---")
    st.caption("v2.0 | 'Mint' Release")

# Main Header
st.title("Landed. 🚀")
st.markdown("### The job is yours.")

# Inputs Area
col_upload, col_job = st.columns([1, 1])
with col_upload:
    uploaded_file = st.file_uploader("📂 Upload PDF Resume", type="pdf")
with col_job:
    job_description = st.text_area("📋 Paste Job Description", height=150, placeholder="Required Skills: Python, AWS, ...")

# Logic Container
cv_text = None
if uploaded_file and job_description:
    cv_text = extract_text_from_pdf(uploaded_file)

# --- 5. TABS & FEATURES ---
tab_roast, tab_optimize, tab_faq = st.tabs(["🔥 Roast Mode", "🚀 Get Me Landed", "❓ FAQ"])

# --- TAB 1: ROAST (Viral) ---
with tab_roast:
    st.markdown("### 💀 Prepare to be humbled.")
    if st.button("🔥 IGNITE ROAST", use_container_width=True):
        if cv_text and job_description:
            roast_prompt = f"""
            Act as a cynical, viral Twitter tech influencer.
            Roast this CV based on the JD. Be savage but funny.
            Give the candidate a ruthless 'Title' (e.g. 'Bootcamp Bro', 'Corporate Drone').
            End with 3 sarcastic but actually useful tips.
            
            CV: {cv_text}
            JD: {job_description}
            """
            
            # Stream response
            response_container = st.empty()
            full_response = ""
            for chunk in get_gemini_stream(roast_prompt):
                full_response += chunk
                response_container.markdown(full_response + "▌")
            response_container.markdown(full_response)
            
            # Social Share Card
            short_quote = full_response[:100].replace('"', '').replace('\n', ' ') + "..."
            st.markdown(f"""
            <div class="social-card">
                <h4>🐦 Share your pain:</h4>
                <p class="viral-text">"I just let an AI roast my CV on Landed and it told me: '{short_quote}' 💀 Try it here: landed.ai"</p>
            </div>
            """, unsafe_allow_html=True)
            
        else:
            st.warning("Please upload a PDF and Job Description first.")

# --- TAB 2: OPTIMIZER (Value) ---
with tab_optimize:
    st.markdown("### ✨ Optimize for ATS & Humans")
    
    if st.button("🚀 LAUNCH OPTIMIZER", use_container_width=True):
        if cv_text and job_description:
            
            # 1. ATS Visualization
            with st.spinner("Calculating ATS Score..."):
                ats_data = get_ats_score(cv_text, job_description)
                
            c_gauge, c_stats = st.columns([1, 2])
            with c_gauge:
                st.plotly_chart(create_gauge_chart(ats_data.get('score', 0)), use_container_width=True)
            with c_stats:
                st.info(f"**Candidate Archetype:** {ats_data.get('title', 'Unknown')}")
                st.write("**Missing Keywords:**")
                st.write(", ".join(ats_data.get('missing_keywords', [])))

            st.divider()

            # 2. Optimization Stream
            st.subheader("📝 Optimized Content")
            opt_prompt = f"""
            Act as a Resume Expert. Rewrite the summary and top 3 experience bullet points to utilize these keywords: {ats_data.get('missing_keywords')}.
            Match the tone of the JD.
            
            CV: {cv_text}
            JD: {job_description}
            """
            
            output_placeholder = st.empty()
            final_opt_text = ""
            for chunk in get_gemini_stream(opt_prompt):
                final_opt_text += chunk
                output_placeholder.markdown(final_opt_text + "▌")
            output_placeholder.markdown(final_opt_text)
            
            # 3. Docx Download
            docx_file = create_docx_report(final_opt_text)
            st.download_button(
                label="📥 Download Report (.docx)",
                data=docx_file,
                file_name="Landed_Optimization_Report.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

        else:
            st.warning("Please upload a PDF and Job Description first.")

# --- TAB 3: FAQ ---
with tab_faq:
    with st.expander("Is my data safe?"):
        st.write("Yes, files are processed in memory and not saved.")
    with st.expander("How does the ATS score work?"):
        st.write("We use Gemini AI to cross-reference your resume keywords against the job description.")
    with st.expander("Why 'Landed'?"):
        st.write("Because 'Applied' isn't arguably the goal.")