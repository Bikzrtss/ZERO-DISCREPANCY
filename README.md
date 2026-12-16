# SIRKUIT RESISTANSI • VSI-01 (Synthetic Simulation Prototype)

> **Catatan Kepatuhan Kompetisi (Privat):** Repositori ini hanya menyimpan kode simulasi komputasional *in silico* (data sintetis, *Zero PHI*) dan purwarupa antarmuka uji `SIRKUIT RESISTANSI • VSI-01`. Berkas naskah esai lengkap (`output/`) sengaja dikecualikan melalui `.gitignore` dan `.vercelignore` untuk menjaga kepatuhan ketentuan publikasi elektronik (Persyaratan Umum Nomor 13 JTLM National Competition 2027). Disarankan menjaga visibilitas repositori tetap **Private** selama masa penilaian.

## Ringkasan Teknis Purwarupa
- **Mesin Simulasi (`experiments/simulasi_sirkuit.py`)**: Pengujian 10 skenario (S0–S8, S10) + antrean S9 (`300` benih acak berpasangan × `4` bangsal × `52` minggu uji = `62.400` minggu-bangsal/skenario, *zero PHI*).
- **Audit Independen (`experiments/audit_independen.py`)**: Verifikasi tanpa impor simulator atas `12/12` uji batas domain, `0/4.800` pelanggaran subset fisik S4, kecocokan `52` baris CSV–JSON, nilai eksak Bode (`-13,9794 dB`; `-36,8699°`), dan integritas SHA-256 (`MANIFEST_SHA256.json`).
- **Antarmuka Uji (`index.html`, `assets/app.js`)**:
  - Paritas `11/11` vektor fungsi matematika Python–JavaScript (`0,000000` simpangan; preset pekan ke-2 tepat menghasilkan `4,24`).
  - Mesin status tiket berurutan ketat (`NEW → ACKNOWLEDGED → INVESTIGATING → RESOLVED`) dengan alasan tertulis manual wajib (minimal 10 karakter) dan revisi laporan LIS `v2` tanpa penutupan otomatis.
  - Simulasi pelimpahan tugas pada **menit ke-45 sejak tugas dibuat** (75 menit sebelum tenggat penerimaan 2 jam) serta pemisahan minggu-bangsal bertanda mutu dari episode mutu unik.

## Reproduksibilitas Lokal (Python 3.14)
```bash
# 1. Jalankan simulasi komputasional dan sinkronkan benchmark_data.js
python experiments/simulasi_sirkuit.py

# 2. Jalankan auditor independen SHA-256
python experiments/audit_independen.py

# 3. Bangkitkan ulang grafik 300 DPI & diagram flowchart/UML 2.5 monokrom
python figures/generate_figures.py

# 4. Uji E2E purwarupa web, FSM ketat, dan paritas 11/11 vektor matematika
python tools/verify_and_capture_web.py
```

## Menjalankan Purwarupa Secara Luring (Disarankan Selama Lomba)
```bash
python -m http.server 8080
# Buka http://localhost:8080 di peramban lokal
```

> **Batas Klaim & Etika:** Seluruh angka dan tampilan berasal dari **data sintetis (Zero PHI)**. Purwarupa ini adalah perangkat lunak simulasi pendukung proses, bukan alat medis diagnostik, dan tidak terhubung ke sistem informasi rumah sakit mana pun.
