
import streamlit as st
from src.fikih_generator import ask_fikih


# ==========================================
# KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="FikihAI - Asisten Fikih Terbimbing",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #F7F9F7;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: #123F2D;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    .brand-title {
        font-size: 27px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 0;
    }

    .brand-subtitle {
        color: #C5D9CC;
        font-size: 12px;
        margin-top: 3px;
    }

    .sidebar-label {
        color: #A9C8B5;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-top: 30px;
        margin-bottom: 10px;
    }

    .hero {
        background: linear-gradient(120deg, #174D36, #287A50);
        padding: 38px;
        border-radius: 20px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 32px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .hero p {
        color: #E0EEE4;
        font-size: 15px;
        line-height: 1.7;
        margin-bottom: 0;
    }

    .section-title {
        font-size: 19px;
        font-weight: 700;
        color: #194D36;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    .info-card {
        background: white;
        border: 1px solid #E5EBE6;
        border-radius: 14px;
        padding: 20px;
        min-height: 115px;
    }

    .info-card h4 {
        color: #194D36;
        font-size: 15px;
        margin-bottom: 8px;
    }

    .info-card p {
        color: #718078;
        font-size: 12px;
        margin-bottom: 0;
    }

    .disclaimer {
        background: #FFF8E8;
        border-left: 4px solid #D6A23B;
        border-radius: 8px;
        padding: 15px;
        color: #725923;
        font-size: 13px;
        line-height: 1.6;
        margin-top: 25px;
    }

    .source-card {
        background: #F0F6F1;
        border: 1px solid #DCE9DE;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 10px;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #DCE8DE;
        background: white;
        color: #24583B;
        font-weight: 600;
        min-height: 45px;
    }

    .stButton > button:hover {
        border-color: #287A50;
        color: #176B45;
        background: #F0F7F1;
    }

    [data-testid="stChatMessage"] {
        border-radius: 14px;
        border: 1px solid #E8EDE8;
        background: white;
        padding: 15px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border-color: #C9DCCF;
    }

    .footer {
        text-align: center;
        color: #8A978E;
        font-size: 12px;
        padding: 25px 0 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 15px 0 25px 0;">
        <div style="font-size: 38px;">📖</div>
        <div class="brand-title">FikihAI</div>
        <div class="brand-subtitle">
            Asisten AI Fikih Terbimbing
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">TENTANG APLIKASI</div>',
                unsafe_allow_html=True)

    st.write(
        "FikihAI membantu pengguna memahami persoalan "
        "fikih melalui pencarian referensi dokumen keislaman."
    )

    st.markdown('<div class="sidebar-label">TEKNOLOGI</div>',
                unsafe_allow_html=True)

    st.markdown("""
    - 🐍 Python
    - 💬 Streamlit
    - ✨ Google Gemini
    - 🔎 Retrieval-Augmented Generation
    - 🗂️ ChromaDB
    - 🧠 Sentence Transformers
    """)

    st.markdown('<div class="sidebar-label">PANDUAN</div>',
                unsafe_allow_html=True)

    st.markdown("""
    1. Tuliskan pertanyaan fikih.
    2. Sistem mencari referensi.
    3. AI menyusun jawaban.
    4. Periksa sumber dan halaman.
    """)

    st.divider()

    if st.button("🗑️ Hapus Percakapan", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("""
    <div style="
        color:#B9D1C1;
        font-size:11px;
        margin-top:25px;
        text-align:center;">
        FikihAI · Prototype Akademik<br>
        Berbasis Model Fatwa Hibrida
    </div>
    """, unsafe_allow_html=True)



# ==========================================
# HEADER / HERO
# ==========================================

st.markdown("""
<div style="
    background: linear-gradient(120deg, #174D36, #287A50);
    padding: 38px;
    border-radius: 20px;
    color: white;
">
    <div style="
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 1px;
        color: #D0E8D8;
    ">
        ASSISTED ISLAMIC KNOWLEDGE
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    "<h1 style='color:#194D36; margin-top:15px;'>"
    "Assalamu'alaikum Warahmatullahi Wabarakatuh 👋"
    "</h1>",
    unsafe_allow_html=True
)

st.write(
    "Selamat datang di FikihAI. Ajukan pertanyaan seputar "
    "persoalan fikih dan dapatkan jawaban berdasarkan "
    "referensi dokumen keislaman yang tersedia."
)

st.write(
    "Gunakan aplikasi ini sebagai alat bantu memahami "
    "referensi keislaman, bukan sebagai pengganti keputusan ulama."
)


# ==========================================
# INFORMATION CARDS
# ==========================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="info-card">
        <h4>🔎 Pencarian Referensi</h4>
        <p>Sistem menggunakan teknologi RAG untuk
        menemukan dokumen yang relevan.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="info-card">
        <h4>🤖 Generative AI</h4>
        <p>Google Gemini membantu menyusun jawaban
        berdasarkan konteks referensi.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="info-card">
        <h4>📚 Sumber Terlacak</h4>
        <p>Referensi dilengkapi informasi dokumen
        dan halaman sumber.</p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# FUNGSI MENJAWAB PERTANYAAN
# ==========================================

def process_question(question):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    try:
        with st.spinner(
            "Sedang mencari referensi dan menyusun jawaban..."
        ):
            result = ask_fikih(question)

        st.session_state.messages.append({
            "role": "assistant",
            "content": result["answer"],
            "references": result["references"]
        })

    except Exception as error:
        st.session_state.messages.append({
            "role": "assistant",
            "content": (
                "Maaf, terjadi kesalahan ketika memproses "
                "pertanyaan. Silakan coba kembali."
            ),
            "references": [],
            "error": str(error)
        })


# ==========================================
# CONTOH PERTANYAAN
# ==========================================

st.markdown(
    '<div class="section-title">💡 Mulai dengan pertanyaan berikut</div>',
    unsafe_allow_html=True
)

example_questions = [
    "Bagaimana ketentuan zakat penghasilan?",
    "Siapa saja yang berhak menerima zakat?",
    "Bagaimana ketentuan zakat dari gaji pegawai?"
]

example_cols = st.columns(3)

for index, example in enumerate(example_questions):
    with example_cols[index]:
        if st.button(example, key=f"example_{index}",
                     use_container_width=True):
            process_question(example)
            st.rerun()


# ==========================================
# RIWAYAT PERCAKAPAN
# ==========================================

st.markdown(
    '<div class="section-title">💬 Percakapan FikihAI</div>',
    unsafe_allow_html=True
)

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("error"):
                with st.expander("Detail kesalahan"):
                    st.code(message["error"])

            references = message.get("references", [])

            if references:
                with st.expander(
                    f"📚 Lihat {len(references)} sumber referensi",
                    expanded=True
                ):

                    for index, ref in enumerate(references, 1):

                        st.markdown(
                            f"""
                            **Referensi {index}**

                            - **Judul:** {ref.get('title', 'Tidak tersedia')}
                            - **Dokumen:** {ref.get('source', 'Tidak tersedia')}
                            - **Halaman PDF:** {ref.get('page', '-')}
                            - **Halaman cetak:** {ref.get('printed_page', '-')}
                            """
                        )

                        if ref.get("evidence"):
                            st.info(ref["evidence"])

                        if index < len(references):
                            st.divider()


# ==========================================
# INPUT PERTANYAAN
# ==========================================

question = st.chat_input(
    "Tuliskan pertanyaan fikih Anda di sini..."
)

if question:
    process_question(question)
    st.rerun()


# ==========================================
# DISCLAIMER
# ==========================================

st.markdown("""
<div class="disclaimer">
    <b>⚠️ Catatan Penting</b><br>
    FikihAI merupakan alat bantu pencarian dan pemahaman
    referensi keislaman. Jawaban AI bukan fatwa baru dan
    tidak menggantikan konsultasi kepada ulama atau ahli fikih.
</div>
""", unsafe_allow_html=True)


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    © 2026 FikihAI · Prototype Akademik<br>
    Asisten AI Fikih Terbimbing Berbasis Model Fatwa Hibrida
</div>
""", unsafe_allow_html=True)
