import hashlib

import chromadb

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from src.document_loader import process_fikih_documents


# ==========================================
# KONFIGURASI DATABASE BARU
# ==========================================

VECTOR_DB_PATH = "./vector_db_264"
COLLECTION_NAME = "fikih_mui_264"

EMBEDDING_MODEL = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)

BATCH_SIZE = 64


# ==========================================
# MODEL EMBEDDING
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
# MEMBUAT ID CHUNK
# ==========================================

def create_chunk_id(chunk):

    metadata = chunk.metadata

    unique_text = (
        str(metadata.get("source_hash", ""))
        + "|"
        + str(metadata.get("page", ""))
        + "|"
        + chunk.page_content
    )

    return hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()


# ==========================================
# MEMBANGUN DATABASE
# ==========================================

def build_vector_database():

    print("\n========== INGESTION FIKIHAI ==========")

    # 1. Membaca dan memproses seluruh PDF.
    chunks = process_fikih_documents()

    if not chunks:
        raise ValueError(
            "Tidak ada chunk yang dapat dimasukkan "
            "ke database."
        )

    # 2. Membuat ID deterministik.
    ids = [
        create_chunk_id(chunk)
        for chunk in chunks
    ]

    # 3. Pastikan tidak ada ID chunk ganda.
    unique_items = {}

    for chunk_id, chunk in zip(ids, chunks):
        unique_items[chunk_id] = chunk

    ids = list(unique_items.keys())
    chunks = list(unique_items.values())

    print(f"\nChunk unik untuk database: {len(chunks)}")

    # 4. Menyiapkan database khusus dataset baru.
    client = chromadb.PersistentClient(
        path=VECTOR_DB_PATH
    )

    existing_collections = [
        collection.name
        for collection in client.list_collections()
    ]

    if COLLECTION_NAME in existing_collections:
        print("\nMenghapus koleksi lama pada database baru...")
        client.delete_collection(COLLECTION_NAME)

    # 5. Memuat embedding.
    embeddings = load_embedding_model()

    vector_db = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embeddings
    )

    # 6. Memasukkan data secara bertahap.
    total = len(chunks)

    for start in range(0, total, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total)

        print(
            f"\nMemasukkan chunk {start + 1} sampai {end} "
            f"dari {total}"
        )

        vector_db.add_documents(
            documents=chunks[start:end],
            ids=ids[start:end]
        )

    # 7. Memeriksa hasil.
    total_data = vector_db._collection.count()

    print("\n========== INGESTION SELESAI ==========")
    print(f"Chunk diproses : {total}")
    print(f"Data database  : {total_data}")
    print(f"Lokasi         : {VECTOR_DB_PATH}")
    print(f"Collection     : {COLLECTION_NAME}")

    if total_data != total:
        raise RuntimeError(
            "Jumlah data database tidak sesuai "
            "dengan jumlah chunk."
        )

    return vector_db


if __name__ == "__main__":
    build_vector_database()