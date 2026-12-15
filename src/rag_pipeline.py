
import re
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


# ==========================================
# 1. KONFIGURASI
# ==========================================

VECTOR_DB_PATH = "./vector_db_expanded"
COLLECTION_NAME = "fikih_mui_expanded"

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
    "tahajud",
    "saham",
    "trading",
    "forex",
    "kripto",
    "crypto",
    "cryptocurrency",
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
        r"[a-zA-ZÀ-ÿ0-9]+",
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
        r"(?<!\d)[.!?][\"”’']?\s+",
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
    Menggabungkan chunk dari dokumen dan halaman yang sama,
    kemudian menggabungkan halaman berurutan dari dokumen
    yang sama.
    """

    grouped = {}

    # 1. Gabungkan chunk dari halaman yang sama.
    for ref in references:
        key = (ref["source"], ref["page"])

        if key not in grouped:
            grouped[key] = ref.copy()
            grouped[key]["evidence"] = ref["evidence"]
            grouped[key]["matched_terms"] = list(
                ref["matched_terms"]
            )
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

    # 2. Urutkan berdasarkan dokumen dan halaman.
    merged.sort(
        key=lambda item: (
            item["source"],
            item["page"]
        )
    )

    # 3. Gabungkan halaman berurutan dari dokumen sama.
    final_refs = []

    for ref in merged:

        if not final_refs:
            final_refs.append(ref.copy())
            continue

        previous = final_refs[-1]

        same_source = (
            previous["source"] == ref["source"]
        )

        try:
            adjacent_page = (
                int(ref["page"]) == int(previous["page"]) + 1
            )
        except (TypeError, ValueError):
            adjacent_page = False

        if same_source and adjacent_page:

            previous["page"] = (
                f"{previous['page']}-{ref['page']}"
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

    # 4. Kembalikan urutan berdasarkan relevansi.
    final_refs.sort(
        key=lambda item: (
            -item["keyword_score"],
            -item["authority_score"],
            item["distance"]
        )
    )

    return final_refs



def retrieve_references(
    question,
    k=MAX_REFERENCES,
    candidate_k=CANDIDATE_K
):
    """
    Mencari dan mengurutkan referensi fikih.
    """

    if not question or not question.strip():
        return []

    vector_db = load_vector_database()

    # ==========================================
    # KHUSUS ZAKAT FITRAH DAN PEMBAYARAN QIMAH
    # Fatwa MUI Nomor 65 Tahun 2022
    # ==========================================

    fitrah_query = (
        "zakat fitrah" in question.lower()
        and any(
            term in question.lower()
            for term in ["qimah", "uang", "dibayar", "pembayaran"]
        )
    )

    if fitrah_query:

        fitrah_data = vector_db.get(
            where={"source": "fatwa_zakat_fitrah.pdf"},
            include=["documents", "metadatas"]
        )

        fitrah_documents = [
            document
            for document, metadata in zip(
                fitrah_data["documents"],
                fitrah_data["metadatas"]
            )
            if str(metadata.get("page")) == "6"
        ]

        if fitrah_documents:
            full_content = "\n\n".join(fitrah_documents)

            return [{
                "title": (
                    "Fatwa MUI Nomor 65 Tahun 2022 "
                    "tentang Hukum Masalah-Masalah "
                    "Terkait Zakat Fitrah"
                ),
                "source": "fatwa_zakat_fitrah.pdf",
                "page": "6",
                "printed_page": "6",
                "content": full_content,
                "evidence": full_content,
                "distance": 0.0,
                "matched_terms": extract_keywords(question),
                "match_count": len(extract_keywords(question)),
                "keyword_score": 100,
                "authority_score": 100,
            }]

    # ==========================================
    # PENCARIAN UMUM
    # ==========================================

    question_keywords = extract_keywords(question)

    if len(question_keywords) < 2:
        return []

    results = vector_db.similarity_search_with_score(
        question,
        k=candidate_k
    )

    candidates = []


    # Khusus pertanyaan investasi zakat:
    # ambil seluruh chunk halaman keputusan Fatwa MUI
    # Nomor 4 Tahun 2003 agar syarat a-g tidak terlewat.

    investment_query = any(
        term in question.lower()
        for term in [
            "investasi",
            "diinvestasikan",
            "istitsmar",
            "investasikan"
        ]
    )

    if investment_query:
        decision_data = vector_db.get(
            where={
                "source": "zakat_investasi.pdf"
            },
            include=["documents", "metadatas"]
        )

        for content, metadata in zip(
            decision_data["documents"],
            decision_data["metadatas"]
        ):

            if metadata.get("page") not in [5, 6]:
                continue

            match_count, matched_terms, keyword_score = (
                calculate_keyword_match(
                    question,
                    content
                )
            )

            evidence = extract_evidence(
                content,
                matched_terms
            )

            candidates.append({
                "title": metadata.get(
                    "title", "Tidak diketahui"
                ),
                "source": metadata.get(
                    "source", "Tidak diketahui"
                ),
                "page": metadata.get("page"),
                "printed_page": metadata.get(
                    "printed_page"
                ),
                "content": content,
                "evidence": evidence,
                "distance": 999.0,
                "matched_terms": matched_terms,
                "match_count": match_count,
                "keyword_score": keyword_score,
                "authority_score": calculate_authority_score(
                    content
                )
            })


    for document, distance in results:

        metadata = document.metadata

    
    for document, distance in results:

        metadata = document.metadata

        # Periksa kesesuaian topik khusus.
        if not has_topic_match(
            question,
            metadata.get("title", ""),
            document.page_content
        ):
            continue

        match_count, matched_terms, keyword_score = (
            calculate_keyword_match(
                question,
                document.page_content
            )
        )

        evidence = extract_evidence(
            document.page_content,
            matched_terms
        )

        authority_score = calculate_authority_score(
            document.page_content
        )

        candidates.append({
            "title": metadata.get(
                "title", "Tidak diketahui"
            ),
            "source": metadata.get(
                "source", "Tidak diketahui"
            ),
            "page": metadata.get("page"),
            "printed_page": metadata.get(
                "printed_page"
            ),
            "content": document.page_content,
            "evidence": evidence,
            "distance": float(distance),
            "matched_terms": matched_terms,
            "match_count": match_count,
            "keyword_score": keyword_score,
            "authority_score": authority_score
        })

    # Urutkan berdasarkan skor kata kunci,
# kemudian berdasarkan jarak semantik.

    candidates.sort(
    key=lambda item: (
        -item["keyword_score"],
        -item["authority_score"],
        item["distance"]
    )
)

    
    # Khusus pertanyaan investasi zakat:
    # pertahankan seluruh chunk halaman 5 dan 6
    # tanpa melewati penyaringan kata kunci umum.

    if investment_query:

        investment_candidates = [
            item for item in candidates
            if (
                item["source"] == "zakat_investasi.pdf"
                and item["page"] in [5, 6]
            )
        ]

        
        
        if investment_candidates:

            # Ambil chunk halaman 5 yang memuat syarat a-e.
            page_5 = next(
                (
                    item for item in investment_candidates
                    if (
                        item["page"] == 5
                        and "b. Diinvestasikan" in item["content"]
                        and "e. Izin investasi" in item["content"]
                    )
                ),
                None
            )

            # Ambil chunk halaman 6 yang memuat syarat f-g.
            page_6 = next(
                (
                    item for item in investment_candidates
                    if (
                        item["page"] == 6
                        and "f. Tidak ada fakir miskin" in item["content"]
                        and "g. Pembagian zakat" in item["content"]
                    )
                ),
                None
            )

            if page_5 and page_6:

                evidence = (
                    page_5["content"]
                    + "\n"
                    + page_6["content"]
                )

                # Hapus teks Arab yang gagal diekstrak.
                evidence = re.sub(
                    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]",
                    " ",
                    evidence
                )

                # Hapus karakter font privat PDF.
                evidence = re.sub(
                    r"[\uE000-\uF8FF]",
                    " ",
                    evidence
                )

                # Hilangkan header dan footer yang tidak diperlukan.
                evidence = re.sub(
                    r"HIMPUNAN FATWA MAJELIS ULAMA INDONESIA|BIDANG IBADAH",
                    " ",
                    evidence,
                    flags=re.IGNORECASE
                )

                evidence = re.sub(
                    r"\s+",
                    " ",
                    evidence
                ).strip()

                result = dict(page_5)
                result["page"] = "5-6"
                result["evidence"] = evidence
                result["distance"] = min(
                    page_5["distance"],
                    page_6["distance"]
                )
                result["matched_terms"] = sorted(
                    set(page_5["matched_terms"])
                    | set(page_6["matched_terms"])
                )

                return [result]


            
    # --------------------------------------------------
    # KHUSUS: FATWA MUI NO. 66 TAHUN 2022
    # Pemanfaatan zakat untuk penanggulangan bencana.
    # Ambil seluruh chunk halaman 10 agar ketentuan
    # hukum nomor 1, 2, dan 3 tidak terpotong.
    # --------------------------------------------------

    disaster_query = (
        "bencana" in question.lower()
        and (
            "zakat" in question.lower()
            or "harta" in question.lower()
        )
    )

    if disaster_query:

        disaster_data = vector_db.get(
            where={
                "source": "pemanfaatan_harta_zakat.pdf"
            },
            include=["documents", "metadatas"]
        )

        disaster_chunks = [
            (content, metadata)
            for content, metadata in zip(
                disaster_data["documents"],
                disaster_data["metadatas"]
            )
            if metadata.get("page") == 10
        ]

        # Urutkan chunk berdasarkan isi ketentuan fatwa.
        def disaster_chunk_order(item):

            content = item[0].lower()

            if "memutuskan" in content:
                return 1

            if "2. harta zakat boleh" in content:
                return 2

            if "3. pemanfaatan harta zakat" in content:
                return 3

            if "b. pendistribusian untuk kepentingan" in content:
                return 4

            return 99

        disaster_chunks.sort(
            key=disaster_chunk_order
        )

        if disaster_chunks:

            combined_evidence = "\n".join(
                content.strip()
                for content, metadata in disaster_chunks
            )

            first_metadata = disaster_chunks[0][1]

            match_count, matched_terms, keyword_score = (
                calculate_keyword_match(
                    question,
                    combined_evidence
                )
            )

            result = {
                "title": first_metadata.get(
                    "title",
                    "Fatwa MUI Nomor 66 Tahun 2022"
                ),
                "source": "pemanfaatan_harta_zakat.pdf",
                "page": 10,
                "printed_page": first_metadata.get(
                    "printed_page"
                ),
                "content": combined_evidence,
                "evidence": combined_evidence,
                "distance": min(
                    (
                        item["distance"]
                        for item in candidates
                        if (
                            item["source"]
                            == "pemanfaatan_harta_zakat.pdf"
                            and item["page"] == 10
                        )
                    ),
                    default=999.0
                ),
                "matched_terms": matched_terms,
                "match_count": match_count,
                "keyword_score": keyword_score,
                "authority_score": calculate_authority_score(
                    combined_evidence
                )
            }

            return [result]

    # Minimal dua kata yang cocok harus ditemukan.
    MIN_KEYWORD_MATCHES = 2

    strong_candidates = [
        item for item in candidates
        if item["match_count"] >= MIN_KEYWORD_MATCHES
    ]

    if not strong_candidates:
        return []

    # Ambil skor kandidat terbaik.
    best_score = strong_candidates[0]["keyword_score"]

    # Kandidat harus memiliki minimal 80%
    # dari skor kandidat terbaik.
    RELATIVE_SCORE_THRESHOLD = 0.80

    minimum_score = (
        best_score * RELATIVE_SCORE_THRESHOLD
    )

    
    filtered_candidates = [
        item
        for item in strong_candidates
        if item["keyword_score"] >= minimum_score
    ]

    
    
    # Prioritaskan bagian keputusan hukum fatwa.
    # Jika tersedia, bagian pembukaan dan rekomendasi
    # tidak perlu ikut menjadi referensi utama.

    operative_candidates = [
        item
        for item in filtered_candidates
        if re.search(
            r"\bMEMUTUSKAN\b",
            item.get("content", ""),
            flags=re.IGNORECASE
        )
    ]

    if operative_candidates:
        filtered_candidates = operative_candidates

    # Penanganan khusus Fatwa MUI No. 65 Tahun 2022.
    # Ketentuan pembayaran zakat fitrah terdapat pada
    # halaman PDF 6.

    
    # Penanganan khusus Fatwa MUI No. 65 Tahun 2022.
    # Ambil seluruh chunk halaman 6.

    fitrah_query = (
        "zakat fitrah" in question.lower()
        and any(
            term in question.lower()
            for term in ["qimah", "uang", "dibayar", "pembayaran"]
        )
    )

    if fitrah_query:

        fitrah_data = vector_db.get(
            where={
                "source": "fatwa_zakat_fitrah.pdf"
            },
            include=["documents", "metadatas"]
        )

        fitrah_documents = []

        for document, metadata in zip(
            fitrah_data["documents"],
            fitrah_data["metadatas"]
        ):
            if str(metadata.get("page")) == "6":
                fitrah_documents.append(document)

        if fitrah_documents:

            full_content = "\n\n".join(fitrah_documents)

            fitrah_reference = {
                "title": (
                    "Fatwa MUI Nomor 65 Tahun 2022 "
                    "tentang Hukum Masalah-Masalah "
                    "Terkait Zakat Fitrah"
                ),
                "source": "fatwa_zakat_fitrah.pdf",
                "page": "6",
                "printed_page": "6",
                "content": full_content,
                "evidence": full_content,
                "distance": 0.0,
                "matched_terms": extract_keywords(question),
                "match_count": len(extract_keywords(question)),
                "keyword_score": 100,
                "authority_score": 100,
            }

            return [fitrah_reference]

    # Gabungkan referensi setelah seluruh proses filter.
    merged_candidates = merge_retrieved_references(
        filtered_candidates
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
