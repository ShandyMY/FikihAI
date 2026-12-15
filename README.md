# FikihAI — Asisten AI Fikih Terbimbing

FikihAI merupakan prototipe asisten AI untuk membantu pengguna mencari dan memahami referensi fikih berdasarkan dokumen yang telah dikurasi.

Proyek ini dikembangkan dengan pendekatan Retrieval-Augmented Generation (RAG), yaitu menggabungkan pencarian referensi dari basis pengetahuan dengan model generatif untuk menyusun jawaban.

## Tujuan Proyek

1. Membantu pencarian informasi fikih berdasarkan dokumen rujukan.
2. Menampilkan sumber referensi yang digunakan dalam penyusunan jawaban.
3. Mengurangi risiko jawaban yang tidak memiliki landasan dokumen.
4. Menempatkan AI sebagai wasilah atau alat bantu, bukan sebagai mufti independen.
5. Mendukung prinsip Hifz al-Din dan Hifz al-Aql dalam penggunaan teknologi AI.

## Fitur Utama

- Antarmuka percakapan menggunakan Streamlit.
- Retrieval-Augmented Generation (RAG).
- Penyimpanan vektor menggunakan ChromaDB.
- Embedding multilingual menggunakan Sentence Transformers.
- Generasi jawaban menggunakan Google Gemini.
- Penampilan referensi dan informasi sumber dokumen.
- Mekanisme abstention ketika referensi yang tersedia tidak mencukupi.

## Teknologi

| Komponen | Teknologi |
|---|---|
| Bahasa pemrograman | Python |
| Antarmuka | Streamlit |
| Model generatif | Google Gemini |
| Framework RAG | LangChain |
| Vector database | ChromaDB |
| Embedding | paraphrase-multilingual-MiniLM-L12-v2 |
| Pemrosesan PDF | PyPDF / LangChain |

## Arsitektur Sistem

Alur kerja FikihAI:

1. Pengguna memasukkan pertanyaan.
2. Sistem melakukan pencarian pada basis pengetahuan.
3. ChromaDB mengambil potongan dokumen yang relevan.
4. Referensi terpilih disusun menjadi konteks.
5. Konteks dan pertanyaan dikirim ke Google Gemini.
6. Generator menyusun jawaban berdasarkan referensi.
7. Aplikasi menampilkan jawaban dan sumber rujukan.

Jika referensi tidak mencukupi, sistem diarahkan untuk tidak membuat kesimpulan hukum di luar dokumen yang tersedia.

## Struktur Proyek

```text
FikihAI/
├── app.py
├── ingest.py
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
├── README.md
├── src/
│   ├── document_loader.py
│   ├── fikih_generator.py
│   └── rag_pipeline.py
├── data/
│   └── README.md
└── docs/
│   ├── dokumentasi_sistem.md
│   ├── metodologi.md
│   └── hasil_evaluasi.md

```

## Persyaratan

- Python 3.10 atau lebih baru.
- Google Gemini API Key.
- Dokumen sumber yang diperoleh secara sah.
- Basis data ChromaDB yang sudah dibangun.

## Instalasi Lokal

1. Clone repository:

```bash
git clone https://github.com/ShandyMY/FikihAI.git
cd FikihAI

```

2. Buat virtual environment dan aktifkan:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. Instal dependensi:

```bash
python -m pip install -r requirements.txt
```

4. Buat file `.env` pada direktori utama:

```env
GEMINI_API_KEY=masukkan_api_key_anda
```

5. Siapkan dokumen sumber dan bangun basis data:

```bash
python ingest.py
```

6. Jalankan aplikasi:

```bash
python -m streamlit run app.py
```

## Konfigurasi Streamlit Cloud

Tambahkan API key melalui menu **Settings → Secrets** pada aplikasi Streamlit Cloud:

```toml
GEMINI_API_KEY = "masukkan_api_key_anda"
```

Pastikan basis data ChromaDB tersedia dan dapat diakses oleh aplikasi sebelum deployment.

## Evaluasi Sistem

Evaluasi dilakukan melalui pengujian retrieval, generator, dan grounding jawaban.

Hasil pengujian internal:

- Retrieval: 22 pertanyaan uji.
- Precision@3: 33,33%.
- Recall@3: 100%.
- Mean Reciprocal Rank (MRR): 1,0.
- Pengujian generator: 5 kasus uji dengan pemeriksaan sumber dan sitasi.
- Pengujian grounding: 22 dari 25 pemeriksaan memenuhi kriteria leksikal (88%).

Hasil tersebut merupakan metrik pengujian internal, bukan bukti bahwa seluruh jawaban telah benar secara hukum fikih. Validitas substansi tetap memerlukan pemeriksaan ahli.

## Prinsip dan Batasan

FikihAI dikembangkan sebagai alat bantu pencarian dan pemahaman referensi fikih, bukan sebagai mufti independen.

Prinsip pengembangan:

- **Hifz al-Din:** membantu pengguna menemukan rujukan keislaman yang relevan.
- **Hifz al-Aql:** mendukung pemahaman kritis dengan menyertakan sumber.
- **Human-in-the-loop:** hasil AI perlu diperiksa oleh orang yang memiliki kompetensi keilmuan.
- **Grounded generation:** jawaban dibatasi oleh referensi yang tersedia. Sistem dapat menolak menjawab jika referensi tidak mencukupi.

Keterbatasan saat ini:

- Cakupan pengetahuan masih terbatas pada dokumen yang telah diproses.
- Sistem belum menggantikan konsultasi dengan ulama atau ahli fikih.
- Hasil retrieval dan generasi masih perlu dievaluasi secara berkala.
- Ketersediaan dokumen sumber bergantung pada izin penggunaan dan distribusinya.

## Sumber Referensi

Dokumen fatwa diperoleh dari arsip informasi fatwa Majelis Ulama Indonesia:

https://mui.or.id/info-fatwa

Pencantuman sumber tidak berarti proyek ini berafiliasi atau memperoleh pengesahan dari MUI.

## Dokumentasi

Dokumentasi tambahan tersedia pada direktori `docs/`:

- `dokumentasi_sistem.md`
- `metodologi.md`
- `hasil_evaluasi.md`

## Status Proyek

FikihAI merupakan prototipe akademik untuk penelitian dan pengembangan asisten AI fikih terbimbing. Pengembangan lanjutan mencakup perluasan korpus referensi, peningkatan kualitas retrieval, dan evaluasi bersama ahli fikih.

## Lisensi

Lisensi proyek belum ditetapkan. Penggunaan dan distribusi dokumen sumber mengikuti ketentuan pemilik masing-masing dokumen.




