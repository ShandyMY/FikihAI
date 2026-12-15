# Data dan Dokumen Sumber

Direktori ini digunakan untuk menyimpan dokumen referensi fikih yang diproses oleh FikihAI.

## Struktur Direktori

```text
data/
└── fikih/
    ├── fatwa_zakat_fitrah.pdf
    ├── himpunan_fatwa_mui.pdf
    ├── panduan_ibadah_ramadhan.pdf
    ├── pemanfaatan_harta_zakat.pdf
    ├── penanganan_mushaf.pdf
    ├── shalat_jumat.pdf
    └── zakat_investasi.pdf
```

## Sumber Dokumen

Dokumen referensi diperoleh dari arsip informasi fatwa Majelis Ulama Indonesia:

https://mui.or.id/info-fatwa

Pengguna bertanggung jawab memastikan dokumen diperoleh dan digunakan sesuai ketentuan pemilik sumber.

## Persiapan Data

1. Siapkan dokumen PDF yang relevan dan diperoleh secara sah.
2. Simpan dokumen pada direktori `data/fikih/`.
3. Jalankan proses ingestion dari direktori utama proyek:

```bash
python ingest.py
```

4. Proses tersebut akan membangun basis data vektor ChromaDB.

## Catatan

- Tidak semua PDF dapat diproses dengan baik apabila teks hasil ekstraksinya tidak terbaca.
- Dokumen yang digunakan harus diperiksa kualitas teksnya.
- Jangan mengunggah dokumen sumber ke repository publik sebelum izin distribusinya dipastikan.
- Direktori basis data vektor dihasilkan melalui proses ingestion dan tidak disertakan dalam repository publik selama izin distribusi kontennya belum dipastikan.
