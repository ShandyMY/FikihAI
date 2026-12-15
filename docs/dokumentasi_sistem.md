# Dokumentasi Sistem FikihAI

## 1. Gambaran Umum

FikihAI merupakan prototipe asisten AI fikih terbimbing yang dikembangkan menggunakan pendekatan Retrieval-Augmented Generation (RAG).

Sistem dirancang untuk membantu pengguna mencari dan memahami referensi fikih berdasarkan dokumen yang telah dimasukkan ke dalam basis pengetahuan.

FikihAI tidak dimaksudkan untuk menggantikan ulama, ahli fikih, maupun lembaga pemberi fatwa.

## 2. Arsitektur Sistem

Sistem terdiri atas beberapa komponen utama:

1. **Antarmuka pengguna (Streamlit)**  
   Menyediakan halaman interaksi bagi pengguna untuk memasukkan pertanyaan dan membaca jawaban.

2. **Fikih Generator**  
   Mengelola proses pembentukan jawaban dengan menggabungkan pertanyaan pengguna dan konteks referensi yang diperoleh.

3. **Retrieval Pipeline**  
   Mencari potongan dokumen yang relevan berdasarkan kemiripan semantik menggunakan embedding.

4. **ChromaDB**  
   Menyimpan representasi vektor dan metadata dokumen sebagai basis pengetahuan.

5. **Google Gemini**  
   Menghasilkan jawaban berdasarkan konteks referensi yang diberikan kepada model.

## 3. Alur Kerja Sistem

Alur kerja FikihAI adalah sebagai berikut:

```text
Pengguna
   |
   v
Antarmuka Streamlit
   |
   v
Pertanyaan diteruskan ke Fikih Generator
   |
   v
Retrieval Pipeline
   |
   v
Pencarian referensi pada ChromaDB
   |
   v
Pengambilan konteks dan metadata sumber
   |
   v
Google Gemini
   |
   v
Pemeriksaan kecukupan referensi dan penyusunan jawaban
   |
   v
Jawaban beserta informasi sumber ditampilkan
```

Apabila referensi yang ditemukan tidak mencukupi, sistem dapat memberikan respons abstensi daripada menghasilkan jawaban yang tidak didukung sumber.

## 4. Komponen dan Direktori

| Komponen | Fungsi |
|---|---|
| `app.py` | Antarmuka aplikasi Streamlit |
| `src/fikih_generator.py` | Pengelolaan generasi jawaban |
| `src/rag_pipeline.py` | Pengambilan referensi dari basis data |
| `src/document_loader.py` | Pemuatan dan pemrosesan dokumen PDF |
| `ingest.py` | Proses memasukkan dokumen ke basis data vektor |
| `vector_db_expanded/` | Penyimpanan basis data ChromaDB hasil ingestion |
| `data/fikih/` | Lokasi dokumen referensi PDF |
| `evaluate_rag.py` | Evaluasi proses retrieval |
| `evaluate_generator.py` | Pengujian generator jawaban |
| `evaluate_grounding.py` | Evaluasi keterkaitan jawaban dengan referensi |

## 5. Teknologi yang Digunakan

- Python sebagai bahasa pemrograman.
- Streamlit sebagai framework antarmuka web.
- LangChain untuk pengelolaan dokumen dan retrieval.
- ChromaDB sebagai penyimpanan vektor.
- Sentence Transformers untuk menghasilkan embedding.
- `paraphrase-multilingual-MiniLM-L12-v2` sebagai model embedding.
- Google Gemini sebagai model generatif.
- PyPDF untuk pemrosesan dokumen PDF.

## 6. Mekanisme Keamanan Jawaban

FikihAI menerapkan pendekatan berbasis referensi untuk mengurangi jawaban yang tidak memiliki dasar dokumen.

Mekanisme yang digunakan meliputi:

- Mengambil konteks dari dokumen yang tersedia.
- Menyertakan informasi sumber pada jawaban.
- Membatasi jawaban berdasarkan konteks yang ditemukan.
- Memberikan respons abstensi ketika referensi tidak mencukupi.
- Mendorong pemeriksaan ulang oleh manusia yang kompeten.

## 7. Prinsip Pengembangan

Pengembangan sistem mempertimbangkan dua tujuan maqashid syariah:

- **Hifz al-Din:** membantu pengguna memperoleh informasi fikih yang disertai referensi.
- **Hifz al-Aql:** mendukung pemahaman dan penalaran kritis pengguna.

Prinsip human-in-the-loop diterapkan dengan menempatkan AI sebagai alat bantu, bukan otoritas penetapan hukum.

## 8. Keterbatasan Sistem

- Jawaban bergantung pada kelengkapan dan kualitas dokumen yang tersedia.
- Hasil pencarian tidak selalu menjamin relevansi hukum secara menyeluruh.
- Model generatif masih berpotensi menghasilkan kesalahan.
- Keputusan hukum fikih tetap memerlukan penilaian ahli yang kompeten.
- Cakupan pengetahuan prototipe masih terbatas pada dokumen yang telah diproses.

