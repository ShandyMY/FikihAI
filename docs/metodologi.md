# Metodologi Pengembangan FikihAI

## 1. Pendekatan Penelitian

FikihAI dikembangkan menggunakan pendekatan Retrieval-Augmented Generation (RAG), yaitu pendekatan yang menggabungkan pencarian informasi dari basis pengetahuan dengan model bahasa generatif.

Pendekatan ini digunakan agar jawaban yang dihasilkan model memiliki konteks referensi dari dokumen fikih yang telah diproses.

AI ditempatkan sebagai alat bantu untuk menemukan dan memahami referensi, bukan sebagai otoritas penetapan hukum Islam.

## 2. Pengumpulan dan Seleksi Dokumen

Dokumen dikumpulkan dari sumber referensi fatwa, kemudian diseleksi berdasarkan keterbacaan teks dan relevansinya dengan topik fikih.

Pada implementasi saat ini, terdapat lima dokumen yang telah dikonfigurasi dalam `src/document_loader.py`, yaitu:

1. Fatwa MUI Nomor 65 Tahun 2022 tentang Hukum Masalah-Masalah Terkait Zakat Fitrah.
2. Himpunan Fatwa MUI tentang Intensifikasi Pelaksanaan Zakat.
3. Fatwa MUI Nomor 66 Tahun 2022 tentang Pemanfaatan Harta Zakat untuk Penanggulangan Bencana dan Dampaknya.
4. Fatwa MUI Nomor 28 Tahun 2021 tentang Hukum Penyelenggaraan Shalat Jum'at Secara Virtual.
5. Fatwa MUI Nomor 4 Tahun 2003 tentang Penggunaan Dana Zakat untuk Istitsmar (Investasi).

Kelima dokumen tersebut merupakan dokumen yang dikonfigurasi untuk diproses oleh sistem. Dokumen PDF lain yang belum memiliki metadata tidak otomatis dimasukkan ke dalam basis pengetahuan.

## 3. Prapemrosesan Dokumen

Prapemrosesan dilakukan menggunakan `PyPDFLoader` dari LangChain Community.

Tahapan pemrosesan meliputi:

1. Membaca dokumen PDF.
2. Mengekstrak teks berdasarkan halaman.
3. Melewati halaman yang tidak memiliki teks.
4. Menambahkan metadata dokumen.
5. Memeriksa keterbacaan teks.
6. Memecah teks menjadi beberapa bagian atau chunk.

Metadata yang disimpan meliputi:

- Nama file sumber.
- Judul dokumen.
- Kategori dokumen.
- Jenis dokumen.
- Nomor halaman PDF.
- Nomor halaman cetak apabila tersedia.

Untuk dokumen `himpunan_fatwa_mui.pdf`, sistem menggunakan penyesuaian nomor halaman cetak berdasarkan konfigurasi khusus dalam kode.

## 4. Chunking

Dokumen yang telah dibaca dibagi menjadi potongan teks menggunakan `RecursiveCharacterTextSplitter`.

Konfigurasi chunking:

| Parameter | Nilai |
|---|---:|
| Chunk size | 800 karakter |
| Chunk overlap | 150 karakter |

Overlap digunakan agar konteks antarpotongan dokumen tidak terputus sepenuhnya.

Pemisahan teks menggunakan beberapa prioritas separator, yaitu paragraf, baris baru, tanda akhir kalimat, spasi, dan karakter.

## 5. Penyaringan Keterbacaan Teks

Sistem menerapkan penyaringan untuk mengurangi potongan teks yang hasil ekstraksi PDF-nya tidak terbaca dengan baik.

Konfigurasi penyaringan:

- Minimal karakter Latin: 80 karakter.
- Rasio karakter Latin: minimal 0,65.
- Karakter Arab turut dihitung dalam perbandingan karakter.

Potongan teks yang tidak memenuhi ketentuan tersebut tidak dimasukkan ke basis pengetahuan.

Penyaringan ini merupakan pendekatan teknis untuk korpus yang dominan menggunakan bahasa Indonesia. Metode tersebut bukan penilaian terhadap validitas isi hukum dan dapat mengabaikan bagian dokumen yang didominasi teks Arab.

## 6. Pembuatan Embedding

Setiap chunk yang lolos penyaringan diubah menjadi representasi vektor menggunakan model:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

Model dijalankan menggunakan CPU dengan konfigurasi normalisasi embedding.

Representasi vektor memungkinkan sistem mencari potongan dokumen berdasarkan kemiripan semantik dengan pertanyaan pengguna.

## 7. Penyimpanan pada ChromaDB

Embedding dan metadata disimpan menggunakan ChromaDB.

Konfigurasi basis data:

| Parameter | Nilai |
|---|---|
| Vector database | ChromaDB |
| Lokasi penyimpanan | `./vector_db_expanded` |
| Nama collection | `fikih_mui_expanded` |
| Model embedding | `paraphrase-multilingual-MiniLM-L12-v2` |

Setiap chunk memperoleh ID deterministik menggunakan algoritma SHA-256 berdasarkan nama sumber, nomor halaman, dan isi chunk.

Proses penyimpanan menggunakan operasi upsert agar data dengan ID yang sama dapat diperbarui tanpa membuat entri duplikat baru.

## 8. Retrieval dan Pemeringkatan Referensi

Ketika pengguna mengajukan pertanyaan, sistem menjalankan proses pencarian referensi melalui `src/rag_pipeline.py`.

Tahapan retrieval meliputi:

1. Memuat model embedding dan koneksi ChromaDB.
2. Mengambil kandidat dokumen berdasarkan pencarian semantik.
3. Mengidentifikasi kata kunci dari pertanyaan.
4. Memperluas kata kunci menggunakan daftar sinonim yang telah dikonfigurasi.
5. Menghitung kecocokan kata kunci antara pertanyaan dan isi dokumen.
6. Menyaring kandidat berdasarkan kecocokan kata kunci.
7. Memprioritaskan bagian keputusan hukum apabila tersedia.
8. Menggabungkan referensi yang relevan.
9. Mengambil maksimal tiga referensi untuk konteks model generatif.

Konfigurasi retrieval menggunakan hingga 90 kandidat awal dan maksimal tiga referensi akhir.

Kandidat harus memiliki minimal dua kecocokan kata kunci. Sistem juga menerapkan ambang skor relatif sebesar 80% dari skor kandidat terbaik.

Skor kecocokan kata kunci memberikan bobot lebih tinggi kepada kata yang muncul secara langsung dalam pertanyaan dibandingkan kata hasil perluasan sinonim.

## 9. Penanganan Khusus Pertanyaan

Sistem memiliki penanganan khusus untuk pertanyaan mengenai pembayaran zakat fitrah menggunakan uang atau qimah.

Untuk pola pertanyaan tersebut, sistem mengambil seluruh chunk dari dokumen `fatwa_zakat_fitrah.pdf` pada halaman PDF 6, kemudian menyusunnya sebagai referensi khusus.

Penanganan ini dibuat untuk mempertahankan konteks ketentuan fatwa yang diperlukan dalam pembentukan jawaban.

Aturan khusus tersebut merupakan bagian dari implementasi saat ini dan belum dapat dianggap sebagai mekanisme umum untuk seluruh topik fikih.

## 10. Pembentukan Jawaban dengan Gemini

Referensi yang diperoleh disusun menjadi konteks yang memuat:

- Judul dokumen.
- Nama file sumber.
- Nomor halaman PDF.
- Nomor halaman cetak.
- Kutipan pendukung.

Konteks tersebut diteruskan kepada Google Gemini melalui modul `src/fikih_generator.py`.

Model generatif bertugas menyusun jawaban berdasarkan pertanyaan pengguna dan referensi yang diberikan.

Sistem juga dirancang untuk tidak memberikan jawaban substantif ketika referensi yang tersedia tidak mencukupi.

## 11. Evaluasi

Evaluasi dilakukan melalui tiga aspek:

1. **Retrieval:** mengukur kemampuan sistem menemukan referensi yang sesuai dengan pertanyaan.
2. **Generator:** menguji pembentukan jawaban dan pencantuman sumber.
3. **Grounding:** memeriksa keterkaitan jawaban dengan referensi yang diperoleh.

Hasil pengujian dan keterbatasan metrik dijelaskan lebih lanjut dalam `hasil_evaluasi.md`.

## 12. Prinsip Etis dan Human-in-the-Loop

FikihAI menerapkan prinsip bahwa AI merupakan wasilah atau sarana bantu dalam memperoleh pengetahuan.

Pengguna tetap perlu memeriksa sumber dan berkonsultasi dengan ahli fikih untuk persoalan yang memerlukan penetapan hukum.

Pendekatan ini mendukung:

- **Hifz al-Din:** menjaga pemahaman agama dengan mengutamakan referensi.
- **Hifz al-Aql:** mendorong pemahaman kritis dan tidak menerima jawaban AI secara mutlak.
- **Human-in-the-loop:** menempatkan manusia yang kompeten sebagai pihak yang memeriksa dan menilai hasil sistem.

