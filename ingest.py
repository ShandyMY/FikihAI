
from pathlib import Path
import hashlib

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from src.document_loader import process_fikih_documents


# ==========================================
# KONFIGURASI DATABASE BARU
# ==========================================

VECTOR_DB_PATH = "./vector_db_expanded"
COLLECTION_NAME = "fikih_mui_expanded"

EMBEDDING_MODEL = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


# ==========================================
# MEMUAT MODEL EMBEDDING
# ==========================================

def load_embedding_model():

    print("\nMemuat model embedding...")

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={
            "normalize_embeddings": True
        }
    )


# ==========================================
# MEMBANGUN DATABASE
# ==========================================

def build_vector_database():

    print("\n========== INGESTION FIKIHAI ==========")

    # 1. Membaca dan memproses dokumen.
    chunks = process_fikih_documents()

    if not chunks:
        raise ValueError(
            "Tidak ada chunk yang dapat diproses."
        )

    # 2. Memuat embedding.
    embeddings = load_embedding_model()

    # 3. Membuat ID deterministik.
    ids = []

    for chunk in chunks:

        metadata = chunk.metadata

        unique_text = (
            str(metadata.get("source", ""))
            + "|"
            + str(metadata.get("page", ""))
            + "|"
            + chunk.page_content
        )

        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        ids.append(chunk_id)

    # 4. Membuka database baru.
    vector_db = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embeddings
    )

    # 5. Upsert agar ingestion dapat diulang.
    vector_db.update_documents(
        ids=ids,
        documents=chunks
    ) if False else vector_db._collection.upsert(
        ids=ids,
        documents=[
            chunk.page_content for chunk in chunks
        ],
        metadatas=[
            chunk.metadata for chunk in chunks
        ]
    )

    # 6. Menampilkan hasil.
    total_data = vector_db._collection.count()

    print("\n========== INGESTION SELESAI ==========")
    print(f"Jumlah chunk diproses : {len(chunks)}")
    print(f"Jumlah data database  : {total_data}")
    print(f"Lokasi database       : {VECTOR_DB_PATH}")
    print(f"Collection            : {COLLECTION_NAME}")

    return vector_db


if __name__ == "__main__":
    build_vector_database()
