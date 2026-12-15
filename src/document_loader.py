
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

MIN_LATIN_CHARACTERS = 80
MIN_LATIN_RATIO = 0.65


# ==========================================
# IDENTITAS DOKUMEN
# ==========================================

DOCUMENT_METADATA = {
    "fatwa_zakat_fitrah.pdf": {
        "title": (
            "Fatwa MUI Nomor 65 Tahun 2022 "
            "tentang Hukum Masalah-Masalah "
            "Terkait Zakat Fitrah"
        ),
        "category": "Zakat",
        "document_type": "Fatwa MUI"
    },

    "himpunan_fatwa_mui.pdf": {
        "title": "Intensifikasi Pelaksanaan Zakat",
        "category": "Zakat",
        "document_type": "Himpunan Fatwa MUI"
    },

    "pemanfaatan_harta_zakat.pdf": {
        "title": (
            "Fatwa MUI Nomor 66 Tahun 2022 "
            "tentang Pemanfaatan Harta Zakat "
            "untuk Penanggulangan Bencana dan Dampaknya"
        ),
        "category": "Zakat dan Sosial",
        "document_type": "Fatwa MUI"
    },

    "shalat_jumat.pdf": {
        "title": (
            "Fatwa MUI Nomor 28 Tahun 2021 "
            "tentang Hukum Penyelenggaraan "
            "Shalat Jum'at Secara Virtual"
        ),
        "category": "Ibadah",
        "document_type": "Fatwa MUI"
    },

    "zakat_investasi.pdf": {
        "title": (
            "Fatwa MUI Nomor 4 Tahun 2003 "
            "tentang Penggunaan Dana Zakat "
            "untuk Istitsmar (Investasi)"
        ),
        "category": "Zakat dan Muamalah",
        "document_type": "Fatwa MUI"
    }
}


# ==========================================
# MEMUAT DOKUMEN PDF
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

    print("\n========== PEMBACAAN DOKUMEN ==========")

    for pdf_file in pdf_files:

        print(f"\nMembaca: {pdf_file.name}")

        metadata_info = DOCUMENT_METADATA.get(
            pdf_file.name
        )

        if metadata_info is None:
            print(
                "Dokumen dilewati: metadata belum "
                "dikonfigurasi."
            )
            continue

        loader = PyPDFLoader(str(pdf_file))
        pages = loader.load()

        loaded_pages = 0
        skipped_pages = 0

        for page in pages:

            page_number = (
                int(page.metadata.get("page", 0)) + 1
            )

            page_text = page.page_content.strip()

            # Lewati halaman yang tidak memiliki teks.
            if not page_text:
                skipped_pages += 1
                continue

            # Nomor halaman cetak hanya diberikan
            # jika sudah diketahui dari dokumen.
            printed_page = None

            if pdf_file.name == "himpunan_fatwa_mui.pdf":
                printed_page = page_number + 160

            page.metadata.update({
                "source": pdf_file.name,
                "title": metadata_info["title"],
                "category": metadata_info["category"],
                "document_type": metadata_info["document_type"],
                "page": page_number,
                "printed_page": printed_page
            })

            documents.append(page)
            loaded_pages += 1

        print(f"Halaman berhasil dibaca: {loaded_pages}")
        print(f"Halaman dilewati: {skipped_pages}")

    return documents


# ==========================================
# FILTER TEKS
# ==========================================

def is_readable_indonesian(text):

    latin_count = len(
        re.findall(r"[A-Za-zÀ-ÿ]", text)
    )

    arabic_count = len(
        re.findall(r"[\u0600-\u06FF]", text)
    )

    total_letters = latin_count + arabic_count

    if latin_count < MIN_LATIN_CHARACTERS:
        return False

    if total_letters == 0:
        return False

    latin_ratio = latin_count / total_letters

    return latin_ratio >= MIN_LATIN_RATIO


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
        if is_readable_indonesian(chunk.page_content)
    ]

    discarded = len(all_chunks) - len(readable_chunks)

    print("\n========== PENYARINGAN TEKS ==========")
    print(f"Total chunk awal: {len(all_chunks)}")
    print(f"Chunk dipertahankan: {len(readable_chunks)}")
    print(f"Chunk diabaikan: {discarded}")

    return readable_chunks


# ==========================================
# PROSES UTAMA
# ==========================================

def process_fikih_documents():

    documents = load_fikih_documents()

    chunks = split_documents(documents)

    print("\n========== HASIL PEMROSESAN ==========")
    print(f"Jumlah halaman terbaca: {len(documents)}")
    print(f"Jumlah chunks akhir: {len(chunks)}")

    if chunks:

        print("\nContoh teks:")
        print(chunks[0].page_content[:500])

        print("\nMetadata:")
        print(chunks[0].metadata)

    return chunks


if __name__ == "__main__":
    process_fikih_documents()
