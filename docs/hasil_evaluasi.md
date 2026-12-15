# Hasil Evaluasi Sistem FikihAI

## 1. Tujuan Evaluasi

Evaluasi dilakukan untuk mengetahui kemampuan prototipe FikihAI dalam:

1. Menemukan referensi fikih yang relevan.
2. Menghasilkan jawaban berdasarkan konteks dokumen.
3. Menyertakan informasi sumber pada jawaban.
4. Menghindari jawaban ketika referensi tidak mencukupi.

Pengujian dilakukan secara internal menggunakan dataset pertanyaan dan dokumen yang tersedia dalam proyek.

## 2. Evaluasi Retrieval

Pengujian retrieval dilakukan menggunakan 22 pertanyaan untuk mengukur kemampuan sistem menemukan referensi yang sesuai.

Hasil pengujian:

| Metrik | Hasil |
|---|---:|
| Jumlah pertanyaan uji | 22 |
| Precision@3 | 33,33% |
| Precision aktual | 97,06% |
| Recall@3 | 100% |
| Mean Reciprocal Rank (MRR) | 1,00 |
| Abstention | 100% |

### Interpretasi

- **Precision@3** menunjukkan proporsi referensi relevan dalam tiga kandidat teratas berdasarkan label pengujian.
- **Precision aktual** merupakan hasil pengukuran precision pada konfigurasi evaluasi internal yang digunakan.
- **Recall@3** menunjukkan bahwa seluruh target referensi dalam dataset pengujian berhasil ditemukan pada tiga kandidat teratas.
- **MRR** menunjukkan posisi kemunculan pertama referensi relevan dalam hasil pencarian.
- **Abstention** menunjukkan hasil pengujian kemampuan sistem menolak pertanyaan ketika kondisi referensi tidak memenuhi kriteria pengujian.

Nilai-nilai tersebut bergantung pada label referensi dan metode evaluasi internal, sehingga tidak dapat langsung digeneralisasikan ke seluruh pertanyaan fikih.

## 3. Evaluasi Generator

Generator diuji menggunakan lima kasus pertanyaan untuk memeriksa pembentukan jawaban, penggunaan referensi, dan pencantuman informasi sumber.

Hasil pemeriksaan:

- Jumlah kasus pengujian: 5.
- Pemeriksaan sumber dan sitasi: 5 kasus memenuhi pemeriksaan yang diterapkan.

Pengujian ini merupakan pemeriksaan konsistensi teknis, bukan penilaian menyeluruh terhadap kebenaran hukum fikih atau kualitas argumentasi keagamaan.

## 4. Evaluasi Grounding

Evaluasi grounding dilakukan untuk memeriksa kesesuaian teks jawaban dengan referensi yang diberikan kepada model.

Hasil pengujian:

| Keterangan | Hasil |
|---|---:|
| Total pemeriksaan | 25 |
| Memenuhi kriteria leksikal | 22 |
| Pemeriksaan manual | 3 |
| Persentase pemeriksaan yang memenuhi kriteria | 88% |
| Sitasi tidak valid yang ditemukan | 0 |

Pemeriksaan ini menggunakan indikator keterkaitan leksikal antara jawaban dan referensi. Oleh karena itu, nilai 88% tidak dapat dianggap sebagai tingkat akurasi hukum fikih.

Tidak ditemukannya sitasi tidak valid dalam pengujian juga tidak menjamin seluruh informasi sumber selalu benar pada penggunaan berikutnya.

## 5. Contoh Pengujian Fungsional

### 5.1 Pertanyaan dengan Referensi Tersedia

Pertanyaan:

"Bagaimana ketentuan pembayaran zakat fitrah menggunakan uang atau qimah?"

Hasil:

Sistem dapat mengambil referensi dari dokumen Fatwa MUI Nomor 65 Tahun 2022 tentang Hukum Masalah-Masalah Terkait Zakat Fitrah.

Jawaban disusun menggunakan konteks referensi dan dilengkapi informasi sumber.

### 5.2 Pertanyaan dengan Referensi Tidak Mencukupi

Pertanyaan:

"Bagaimana ketentuan pelaksanaan shalat tahajud?"

Hasil:

Sistem memberikan respons bahwa referensi yang tersedia belum mencukupi untuk menjawab pertanyaan tersebut.

Perilaku ini menunjukkan penerapan mekanisme abstention, yaitu sistem tidak memaksakan jawaban ketika tidak menemukan dukungan referensi yang memadai.

## 6. Analisis Hasil

Berdasarkan pengujian internal, beberapa hal yang dapat diamati adalah:

1. Sistem telah mengintegrasikan pencarian referensi dan pembentukan jawaban.
2. Metadata sumber dapat digunakan untuk menampilkan identitas dokumen dan halaman.
3. Query expansion membantu pencarian istilah yang berkaitan dengan istilah dalam dokumen.
4. Penyaringan kandidat membantu membatasi referensi yang diteruskan kepada model generatif.
5. Mekanisme abstention membantu mengurangi jawaban yang tidak didukung referensi.

Namun, hasil evaluasi juga menunjukkan bahwa masih diperlukan pengujian lebih luas, khususnya pada variasi pertanyaan, kualitas retrieval, dan validitas substansi jawaban.

## 7. Keterbatasan Evaluasi

Evaluasi ini memiliki beberapa keterbatasan:

- Dataset pengujian masih terbatas.
- Label relevansi referensi disusun untuk kebutuhan pengujian internal.
- Pengujian belum melibatkan penilaian ahli fikih secara sistematis.
- Pengukuran grounding berbasis leksikal tidak sepenuhnya mengukur kebenaran makna.
- Hasil pengujian tidak membuktikan bahwa sistem bebas dari halusinasi.
- Kinerja sistem dapat berubah ketika dokumen, konfigurasi retrieval, atau model generatif diperbarui.

## 8. Kesimpulan

Hasil pengujian menunjukkan bahwa prototipe FikihAI telah menjalankan fungsi dasar RAG, yaitu mengambil referensi dari basis pengetahuan, menyusun konteks, dan menghasilkan jawaban yang dilengkapi informasi sumber.

Mekanisme abstention juga telah diuji untuk pertanyaan yang tidak memiliki dukungan referensi memadai.

FikihAI masih memerlukan pengembangan korpus, evaluasi bersama ahli fikih, serta pengujian lebih luas sebelum dapat digunakan sebagai sistem pendukung pemahaman fikih dalam skala yang lebih besar.

