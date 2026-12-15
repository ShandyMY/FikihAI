
import re
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


# ==========================================
# 1. KONFIGURASI
# ==========================================

VECTOR_DB_PATH = "./vector_db_264"
COLLECTION_NAME = "fikih_mui_264"

EMBEDDING_MODEL = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)

# Jumlah kandidat yang dicari dari ChromaDB
CANDIDATE_K = 90

# Jumlah referensi yang diberikan kepada Gemini
MAX_REFERENCES = 3

# Kata umum yang tidak terlalu membantu pencarian

STOPWORDS = {
    "bagaimana", "apakah", "mengapa", "kapan",
    "dimana", "yang", "dan", "atau", "dari",
    "dengan", "untuk", "pada", "dalam", "itu",
    "ini", "saja", "juga", "dapat", "bisa",
    "apa", "cara", "ketentuan", "tentang",
    "sebuah", "suatu", "oleh", "ke", "di",
    "nya", "saya", "kami", "anda", "pegawai",

    # Kata umum dalam pertanyaan
    "islam", "menurut", "harus", "setiap",
    "berapa", "nominal", "bulan", "bulanan",
    "hukum", "hukumnya", "jika"
}

# Istilah topik khusus yang harus ditemukan
# secara eksplisit dalam dokumen sumber.

TOPIC_ANCHORS = {
    "zakat",
    "fitrah",
    "meningitis",
    "vaksin",
    "tahajud",
    "saham",
    "trading",
    "forex",
    "kripto",
    "crypto",
    "cryptocurrency"
}

# ==========================================
# 2. MODEL EMBEDDING
# ==========================================

@lru_cache(maxsize=1)
def load_embedding_model():
    """Memuat model embedding satu kali."""

    print("Memuat model embedding...")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={
            "normalize_embeddings": True
        }
    )

    return embeddings


# ==========================================
# 3. KONEKSI CHROMADB
# ==========================================

@lru_cache(maxsize=1)
def load_vector_database():
    """Menghubungkan aplikasi dengan ChromaDB."""

    embeddings = load_embedding_model()

    vector_db = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embeddings
    )

    return vector_db


# ==========================================
# 4. PEMROSESAN KATA KUNCI
# ==========================================

def extract_keywords(text):
    """Mengambil kata penting dari pertanyaan."""

    words = re.findall(
        r"[a-zA-Z0-9]+",
        text.lower()
    )

    keywords = {
        word for word in words
        if len(word) > 2 and word not in STOPWORDS
    }

    return keywords



# ==========================================
# PERLUASAN KATA KUNCI / QUERY EXPANSION
# ==========================================


# ==========================================
# PERLUASAN KATA KUNCI / QUERY EXPANSION
# ==========================================

QUERY_SYNONYMS = {
    # Penerima zakat
    "golongan": {
        "ashnaf", "delapan", "penerima"
    },
    "penerima": {
        "ashnaf", "delapan", "golongan"
    },
    "menerima": {
        "ashnaf", "delapan", "penerima"
    },

    # Hasil pertanian
    "pertanian": {
        "buah", "buah-buahan",
        "biji-bijian", "makanan",
        "pokok", "disimpan"
    },
    "hasil": {
        "buah-buahan", "biji-bijian",
        "makanan", "pokok"
    },

    # Ilmu dan kemaslahatan umum
    "bermanfaat": {
        "syara", "fardu", "kifayah",
        "maslahat", "kepentingan"
    },
    "masyarakat": {
        "orang", "banyak", "maslahat",
        "umum", "kepentingan"
    },
    "ilmu": {
        "syara", "fardu", "kifayah"
    },

    # Pungutan oleh Ulil Amri
    "pungutan": {
        "infaq", "shadaqah", "ulil",
        "amri", "diatur", "wajib",
        "ditaati", "pungutannya"
    },
    "pemerintah": {
        "ulil", "amri", "diatur",
        "pungutannya"
    },
    "dilakukan": {
        "diatur", "pungutannya"
    }
}


def expand_query_keywords(question):
    """
    Memperluas kata kunci pertanyaan berdasarkan
    istilah yang ditemukan dalam dokumen sumber.
    """

    original_keywords = extract_keywords(question)

    expanded_keywords = set(original_keywords)

    for word in original_keywords:
        synonyms = QUERY_SYNONYMS.get(word, set())

        for synonym in synonyms:
            expanded_keywords.update(
                extract_keywords(synonym)
            )

    return original_keywords, expanded_keywords


def calculate_keyword_match(question, content):
    """
    Menghitung kecocokan kata kunci.

    Kata kunci asli dan kata hasil perluasan
    dibedakan agar kecocokan asli tetap lebih kuat.
    """

    original_keywords, expanded_keywords = (
        expand_query_keywords(question)
    )

    content_keywords = extract_keywords(content)

    # Kata yang benar-benar ditemukan dalam dokumen.
    matched = expanded_keywords.intersection(
        content_keywords
    )

    # Kecocokan langsung dari pertanyaan.
    exact_matches = original_keywords.intersection(
        content_keywords
    )

    # Kecocokan langsung diberi bobot lebih tinggi.
    keyword_score = (
        len(exact_matches) * 2
        + len(matched - exact_matches)
    )

    return (
        len(matched),
        sorted(matched),
        keyword_score
    )


# ==========================================
# 5. MENGAMBIL KUTIPAN PENDUKUNG
# ==========================================




def extract_evidence(content, matched_terms):
    """
    Mengambil bukti dari dokumen fatwa.

    Prioritas:
    1. Mempertahankan bagian MEMUTUSKAN/MENETAPKAN.
    2. Mempertahankan ketentuan investasi secara utuh.
    3. Mengambil kalimat relevan untuk dokumen lainnya.
    """

    if not content or not content.strip():
        return ""

    # Rapikan spasi hasil ekstraksi PDF.
    text = re.sub(r"\s+", " ", content).strip()

    # --------------------------------------------------
    # 1. Prioritaskan bagian keputusan fatwa.
    # --------------------------------------------------

    decision_match = re.search(
        r"\bMEMUTUSKAN\b|\bMENETAPKAN\b",
        text,
        flags=re.IGNORECASE
    )

    if decision_match:
        decision_text = text[decision_match.start():].strip()

        # Pertahankan seluruh bagian keputusan pada chunk.
        # Jangan memotong daftar persyaratan fatwa.
        return decision_text[:4000].strip()

    # --------------------------------------------------
    # 2. Pertahankan ketentuan investasi.
    # --------------------------------------------------

    investment_pattern = re.search(
        r"diinvestasikan|istitsmar|investasi",
        text,
        flags=re.IGNORECASE
    )

    if investment_pattern:
        return text[:4000].strip()

    # --------------------------------------------------
    # 3. Ekstraksi kalimat relevan untuk dokumen lain.
    # --------------------------------------------------

    sentences = re.split(
        r"(?<!\d)[.!?][\"â€â€™']?\s+",
        text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    relevant_sentences = []

    for sentence in sentences:

        sentence_words = set(
            extract_keywords(sentence)
        )

        matched = sentence_words.intersection(
            matched_terms
        )

        if matched:
            relevant_sentences.append(sentence)

    if not relevant_sentences:
        return (
            "Tidak ditemukan kutipan yang cocok secara "
            "leksikal. Silakan periksa dokumen sumber."
        )

    # Pertahankan kutipan relevan sampai 2500 karakter.
    evidence = "\n".join(relevant_sentences)

    if len(evidence) > 2500:
        evidence = evidence[:2500]

    return evidence.strip()



def calculate_authority_score(content):
    if not content:
        return 0

    text = re.sub(r"\s+", " ", content).lower()
    score = 0

    # Bagian ketentuan hukum memiliki prioritas tinggi.
    if re.search(r"\bketentuan\s+hukum\b", text):
        score += 3

    # Bagian keputusan operasional.
    if re.search(r"\bmemutuskan\b|\bmenetapkan\b", text):
        score += 2

    # Ketentuan pembayaran zakat secara langsung.
    operative_patterns = [
        r"zakat fitrah dibayarkan",
        r"zakat fitrah dapat dibayarkan",
        r"zakat fitrah dikeluarkan",
        r"nilai zakat fitrah",
        r"waktu wajib membayar",
        r"hukumnya boleh",
        r"tidak sah",
        r"dilarang",
        r"diperbolehkan",
        r"diwajibkan",
    ]

    for pattern in operative_patterns:
        if re.search(pattern, text):
            score += 3

    # Mengurangi prioritas bagian pendahuluan.
    if re.search(r"\bmenimbang\b", text):
        score -= 3

    # Bagian rekomendasi bukan ketentuan hukum utama.
    if re.search(
        r"ketiga\s*:\s*rekomendasi|ketentuan penutup",
        text
    ):
        score -= 2

    return score


# ==========================================
# 6. RETRIEVAL REFERENSI
# ==========================================


def has_topic_match(question, title, content):
    """
    Memastikan istilah topik khusus dalam pertanyaan
    benar-benar ditemukan pada judul atau isi dokumen.
    """

    question_keywords = extract_keywords(question)

    required_topics = (
        question_keywords.intersection(TOPIC_ANCHORS)
    )

    if not required_topics:
        return True

    document_text = (
        str(title) + " " + str(content)
    ).lower()

    for topic in required_topics:
        pattern = r"\b" + re.escape(topic) + r"\b"

        if not re.search(pattern, document_text):
            return False

    return True



def merge_retrieved_references(references):
    """
    Menggabungkan chunk pada halaman yang sama,
    kemudian menggabungkan halaman berurutan dari
    dokumen PDF yang sama.
    """

    grouped = {}

    # 1. Gabungkan chunk dari halaman yang sama.
    for ref in references:
        key = (ref["source"], ref["page"])

        if key not in grouped:
            current = ref.copy()
            current["evidence"] = ref["evidence"]
            current["matched_terms"] = list(
                ref["matched_terms"]
            )

            try:
                current["_first_page"] = int(ref["page"])
                current["_last_page"] = int(ref["page"])
            except (TypeError, ValueError):
                current["_first_page"] = None
                current["_last_page"] = None

            grouped[key] = current

        else:
            current = grouped[key]

            if ref["evidence"] not in current["evidence"]:
                current["evidence"] += "\n" + ref["evidence"]

            current["matched_terms"] = sorted(
                set(current["matched_terms"])
                | set(ref["matched_terms"])
            )

            current["keyword_score"] = max(
                current["keyword_score"],
                ref["keyword_score"]
            )

            current["authority_score"] = max(
                current["authority_score"],
                ref["authority_score"]
            )

            current["distance"] = min(
                current["distance"],
                ref["distance"]
            )

    merged = list(grouped.values())

    # 2. Urutkan berdasarkan sumber dan nomor halaman.
    merged.sort(
        key=lambda item: (
            item["source"],
            item["_first_page"]
            if item["_first_page"] is not None
            else float("inf")
        )
    )

    # 3. Gabungkan halaman berurutan.
    final_refs = []

    for ref in merged:

        if not final_refs:
            final_refs.append(ref.copy())
            continue

        previous = final_refs[-1]

        same_source = (
            previous["source"] == ref["source"]
        )

        adjacent_page = (
            previous["_last_page"] is not None
            and ref["_first_page"] is not None
            and ref["_first_page"]
            == previous["_last_page"] + 1
        )

        if same_source and adjacent_page:

            previous["_last_page"] = ref["_last_page"]

            previous["page"] = (
                f"{previous['_first_page']}-"
                f"{previous['_last_page']}"
            )

            previous["evidence"] += (
                "\n" + ref["evidence"]
            )

            previous["matched_terms"] = sorted(
                set(previous["matched_terms"])
                | set(ref["matched_terms"])
            )

            previous["keyword_score"] = max(
                previous["keyword_score"],
                ref["keyword_score"]
            )

            previous["authority_score"] = max(
                previous["authority_score"],
                ref["authority_score"]
            )

            previous["distance"] = min(
                previous["distance"],
                ref["distance"]
            )

        else:
            final_refs.append(ref.copy())

    # 4. Urutkan berdasarkan relevansi.
    final_refs.sort(
        key=lambda item: (
            -item["keyword_score"],
            -item["authority_score"],
            item["distance"]
        )
    )

    # 5. Hapus metadata internal.
    for ref in final_refs:
        ref.pop("_first_page", None)
        ref.pop("_last_page", None)

    return final_refs


def retrieve_references(
    question,
    k=MAX_REFERENCES,
    candidate_k=CANDIDATE_K
):
    """
    Mengambil referensi fikih dengan pendekatan hybrid:
    semantic similarity, keyword matching, dan authority score.

    Referensi yang tidak memiliki kecocokan topik atau kata kunci
    yang memadai tidak akan diteruskan ke generator.
    """

    if not question or not question.strip():
        return []

    vector_db = load_vector_database()

    # 1. Ambil kandidat berdasarkan pencarian semantik.
    results = vector_db.similarity_search_with_score(
        question.strip(),
        k=candidate_k
    )

    if not results:
        return []

    question_keywords = extract_keywords(question)

    # Minimal kecocokan kata kunci.
    minimum_matches = (
        1 if len(question_keywords) <= 3
        else 2
    )

    candidates = []

    # 2. Evaluasi relevansi setiap kandidat.
    for document, distance in results:
        metadata = document.metadata or {}
        content = document.page_content or ""

        if not content.strip():
            continue

        title = metadata.get(
            "title",
            "Dokumen Fatwa MUI"
        )

        # Pengunci topik khusus.
        if not has_topic_match(question, title, content):
            continue

        match_count, matched_terms, keyword_score = (
            calculate_keyword_match(question, content)
        )

        # Abaikan dokumen yang tidak memiliki kecocokan kata.
        if match_count < minimum_matches:
            continue

        evidence = extract_evidence(
            content,
            matched_terms
        )

        if not evidence:
            evidence = content[:4000]

        authority_score = calculate_authority_score(content)

        candidates.append({
            "title": title,
            "source": metadata.get("source", "Tidak diketahui"),
            "page": metadata.get("page"),
            "printed_page": metadata.get("printed_page"),
            "content": content,
            "evidence": evidence,
            "distance": float(distance),
            "matched_terms": matched_terms,
            "match_count": match_count,
            "keyword_score": keyword_score,
            "authority_score": authority_score
        })

    if not candidates:
        return []

    # 3. Ranking hybrid.
    # Kata kunci dan otoritas menjadi prioritas,
    # sementara semantic distance menjadi pembeda berikutnya.
    candidates.sort(
        key=lambda item: (
            -item["keyword_score"],
            -item["authority_score"],
            item["distance"]
        )
    )

    # 4. Batasi kandidat sebelum penggabungan halaman.
    candidates = candidates[:candidate_k]

    # 5. Gabungkan chunk dari halaman berdekatan.
    merged_candidates = merge_retrieved_references(
        candidates
    )

    # 6. Pertahankan urutan ranking hybrid.
    merged_candidates.sort(
        key=lambda item: (
            -item["keyword_score"],
            -item["authority_score"],
            item["distance"]
        )
    )

    return merged_candidates[:k]


# ==========================================
# 7. MEMBANGUN KONTEKS GEMINI
# ==========================================

def build_context(references):
    """
    Menggabungkan kutipan referensi
    untuk diberikan kepada model generatif.
    """

    if not references:
        return ""

    context_parts = []

    for index, reference in enumerate(
        references, 1
    ):

        context = f"""
REFERENSI {index}

Judul: {reference['title']}
Sumber: {reference['source']}
Halaman PDF: {reference['page']}
Halaman cetak: {reference['printed_page']}

Kutipan pendukung:
{reference['evidence']}
"""

        context_parts.append(context.strip())

    return "\n\n".join(context_parts)


# ==========================================
# 8. PENGUJIAN MANDIRI
# ==========================================

if __name__ == "__main__":

    question = (
        "Bagaimana ketentuan zakat penghasilan "
        "dari jasa atau gaji pegawai?"
    )

    print("\n========== PENGUJIAN RAG ==========")

    print("\nPERTANYAAN:")
    print(question)

    print("\nMencari referensi...")

    references = retrieve_references(
    question,
    k=3
    )

    print("\n========== HASIL RETRIEVAL ==========")

    if not references:
        print("Tidak ditemukan referensi.")
    else:
        for index, reference in enumerate(
            references, 1
        ):

            print(f"\nREFERENSI {index}")
            print("Judul:", reference["title"])
            print("Sumber:", reference["source"])
            print("Halaman PDF:", reference["page"])
            print(
                "Halaman cetak:",
                reference["printed_page"]
            )
            print("Jarak:", reference["distance"])
            print(
                "Kata cocok:",
                reference["matched_terms"]
            )

            print("\nKutipan pendukung:")
            print(reference["evidence"])

    print("\n========== KONTEKS UNTUK GEMINI ==========")
    print(build_context(references))

