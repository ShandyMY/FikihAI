import hashlib
import re
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# KONFIGURASI
# ==========================================

DATA_PATH = Path("data/fikih")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

MIN_CHUNK_LENGTH = 50


# ==========================================
# IDENTITAS DAN HASH DOKUMEN
# ==========================================

def calculate_file_hash(file_path):
    """Menghitung SHA-256 file PDF."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(block)

    return sha256.hexdigest()


def create_document_title(text, filename):
    """
    Mengambil perkiraan judul dari halaman pertama.
    Jika tidak ditemukan, gunakan nama file.
    """

    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
    ]

    lines = [
        line for line in lines
        if len(line) >= 8
    ]

    for line in lines[:20]:
        if len(line) > 180:
            continue

        if re.fullmatch(r"[\W\d_]+", line):
            continue

        return line

    return Path(filename).stem


# ==========================================
# MEMBACA SELURUH PDF
# ==========================================

def load_fikih_documents():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Folder tidak ditemukan: {DATA_PATH}"
        )

    pdf_files = sorted(DATA_PATH.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            "Tidak ditemukan PDF dalam data/fikih."
        )

    documents = []
    seen_hashes = {}

    total_pages = 0
    skipped_duplicates = 0
    failed_files = 0
    empty_pages = 0

    print("\n========== PEMBACAAN DOKUMEN ==========")
    print(f"Total PDF ditemukan: {len(pdf_files)}")

    for index, pdf_file in enumerate(pdf_files, start=1):

        print(
            f"\n[{index}/{len(pdf_files)}] "
            f"Membaca: {pdf_file.name}"
        )

        try:
            file_hash = calculate_file_hash(pdf_file)

            # Abaikan file dengan isi yang identik.
            if file_hash in seen_hashes:
                skipped_duplicates += 1

                print(
                    "DILEWATI: Duplikat dari "
                    f"{seen_hashes[file_hash]}"
                )
                continue

            seen_hashes[file_hash] = pdf_file.name

            loader = PyPDFLoader(str(pdf_file))
            pages = loader.load()

            if not pages:
                print("PERINGATAN: Tidak ada halaman terbaca.")
                failed_files += 1
                continue

            title = create_document_title(
                pages[0].page_content,
                pdf_file.name
            )

            loaded_pages = 0

            for page in pages:

                page_text = page.page_content.strip()

                if not page_text:
                    empty_pages += 1
                    continue

                page_number = (
                    int(page.metadata.get("page", 0)) + 1
                )

                page.metadata.update({
                    "source": pdf_file.name,
                    "source_hash": file_hash,
                    "title": title,
                    "category": "Umum",
                    "document_type": "Dokumen MUI",
                    "page": page_number,
                    "printed_page": None
                })

                documents.append(page)
                loaded_pages += 1

            total_pages += loaded_pages

            print(f"Judul: {title[:100]}")
            print(f"Halaman terbaca: {loaded_pages}")

        except Exception as error:
            failed_files += 1

            print(
                f"ERROR membaca {pdf_file.name}: {error}"
            )

    print("\n========== RINGKASAN PEMBACAAN ==========")
    print(f"PDF ditemukan       : {len(pdf_files)}")
    print(f"PDF unik diproses   : {len(seen_hashes)}")
    print(f"PDF duplikat dilewati: {skipped_duplicates}")
    print(f"Halaman terbaca     : {total_pages}")
    print(f"Halaman kosong      : {empty_pages}")
    print(f"File gagal diproses : {failed_files}")

    return documents


# ==========================================
# CHUNKING DOKUMEN
# ==========================================

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    all_chunks = splitter.split_documents(documents)

    readable_chunks = [
        chunk
        for chunk in all_chunks
        if len(chunk.page_content.strip()) >= MIN_CHUNK_LENGTH
    ]

    discarded = len(all_chunks) - len(readable_chunks)

    print("\n========== PEMBAGIAN CHUNK ==========")
    print(f"Total chunk awal    : {len(all_chunks)}")
    print(f"Chunk dipertahankan : {len(readable_chunks)}")
    print(f"Chunk diabaikan     : {discarded}")

    return readable_chunks


# ==========================================
# PROSES UTAMA
# ==========================================

def process_fikih_documents():

    documents = load_fikih_documents()

    chunks = split_documents(documents)

    print("\n========== HASIL PEMROSESAN ==========")
    print(f"Jumlah halaman: {len(documents)}")
    print(f"Jumlah chunks : {len(chunks)}")

    if chunks:
        print("\nContoh teks:")
        print(chunks[0].page_content[:500])

        print("\nMetadata:")
        print(chunks[0].metadata)

    return chunks


if __name__ == "__main__":
    process_fikih_documents()