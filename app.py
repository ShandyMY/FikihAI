from base64 import b64encode
from pathlib import Path

import streamlit as st


ASSETS = Path(__file__).parent / "assets"
EXAMPLES = [
    "Bagaimana ketentuan zakat penghasilan?",
    "Siapa saja yang berhak menerima zakat?",
    "Bagaimana ketentuan zakat dari gaji pegawai?",
]


def illustration(name):
    data = b64encode((ASSETS / f"{name}.svg").read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" alt="">'


st.set_page_config(
    page_title="FikihAI · Asisten Fikih Terbimbing",
    page_icon=":material/menu_book:",
    layout="wide",
)
font_data = b64encode((ASSETS / "plus-jakarta-sans-latin-wght-normal.woff2").read_bytes()).decode()
styles = (ASSETS / "style.css").read_text(encoding="utf-8-sig")
st.html("<style>" + styles.replace("__FONT_DATA__", font_data) + "</style>")
st.session_state.setdefault("messages", [])


@st.dialog("Panduan FikihAI")
def guide():
    st.markdown("""
    1. Tulis pertanyaan fikih atau pilih salah satu contoh.
    2. FikihAI mencari dokumen yang relevan dan menyusun jawaban.
    3. Buka bagian **Sumber referensi** untuk memeriksa kutipan dan halaman dokumen.

    Gunakan **Chat baru** untuk menghapus percakapan saat ini.
    """)
    with st.expander("Tentang FikihAI", icon=":material/info:"):
        st.write(
            "FikihAI adalah prototipe akademik berbasis model fatwa hibrida. "
            "Aplikasi Python dan Streamlit ini menggunakan Sentence Transformers "
            "dan ChromaDB untuk mencari referensi. Google Gemini menyusun jawaban "
            "dengan pendekatan Retrieval-Augmented Generation (RAG)."
        )


def process_question(question):
    st.session_state.messages.append({"role": "user", "content": question})
    try:
        with st.spinner("Mencari referensi dan menyusun jawaban…"):
            from src.fikih_generator import ask_fikih

            result = ask_fikih(question)
        reply = {"content": result["answer"], "references": result["references"]}
    except Exception as error:
        reply = {
            "content": "Maaf, pertanyaan belum dapat diproses. Silakan coba kembali.",
            "error": str(error),
        }
    st.session_state.messages.append({"role": "assistant", **reply})


def render_message(message):
    icon = "person" if message["role"] == "user" else "menu_book"
    with st.chat_message(message["role"], avatar=f":material/{icon}:"):
        st.markdown(message["content"])
        if message.get("error"):
            with st.expander("Detail kesalahan"):
                st.code(message["error"])
        references = message.get("references", [])
        if references:
            with st.expander(
                f"Sumber referensi ({len(references)})", icon=":material/library_books:"
            ):
                for index, ref in enumerate(references, 1):
                    if index > 1:
                        st.divider()
                    st.markdown(f"**{index}. {ref.get('title', 'Tidak tersedia')}**")
                    st.caption(
                        f"{ref.get('source', 'Tidak tersedia')} · "
                        f"Halaman PDF {ref.get('page', '-')} · "
                        f"Halaman cetak {ref.get('printed_page', '-')}"
                    )
                    if ref.get("evidence"):
                        st.info(ref["evidence"])


with st.container(key="nav", horizontal=True, vertical_alignment="center"):
    st.html(f'<div class="brand">{illustration("logo")}<span>Fikih<b>AI</b></span></div>')
    if st.button("Panduan", icon=":material/help_outline:", type="tertiary"):
        guide()
    if st.button("Chat baru", icon=":material/add:", key="new"):
        st.session_state.messages = []


def composer():
    with st.container(key="composer"):
        return st.chat_input("Tulis pertanyaan fikih…", key="question")


with st.container(key="workspace"):
    if not st.session_state.messages:
        st.html(f"""
        <div class="welcome">
            <div>
                <h1>Assalamu’alaikum</h1>
                <p>Apa yang ingin Anda tanyakan seputar fikih?</p>
            </div>
            {illustration("mosque")}
        </div>
        """)
        question = composer()
        st.html('<h2 class="examples">Seputar zakat</h2>')
        with st.container(key="suggestions"):
            for index, example in enumerate(EXAMPLES):
                if st.button(example, key=f"example_{index}", width="stretch"):
                    question = example
    else:
        for message in st.session_state.messages:
            render_message(message)
        question = composer()

    st.html("""
    <div class="notice">
        Periksa kembali sumber rujukan yang disertakan.<br>
        Jawaban AI bukan fatwa dan tidak menggantikan konsultasi dengan ulama.
    </div>
    """)

if question and question.strip():
    process_question(question.strip())
    st.rerun()
