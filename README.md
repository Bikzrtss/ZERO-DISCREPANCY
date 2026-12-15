# SIRKUIT RESISTANSI • VSI-01 (Verified Signal Instrument)

> **Dari hasil yang sah, menuju respons yang tercatat.** (*From verified microbiology results to accountable closed-loop action.*)  
> Karya Inovasi Digital Laboratorium Medis — **JTLM National Competition 2027 (Subtema B)**  
> **Penulis:** Bimo Satrio (Universitas Brawijaya)

[![Status](https://img.shields.io/badge/Status-Prototipe%20Data%20Sintetis%20(Zero%20PHI)-0D9488)]()
[![Parity](https://img.shields.io/badge/Python--JS%20Parity-11%2F11%20PASS%20(0.000000%20drift)-14B8A6)]()
[![Unit Tests](https://img.shields.io/badge/Domain%20Unit%20Tests-12%2F12%20PASS-0F2942)]()

## Ringkasan Eksekutif
**SIRKUIT RESISTANSI** adalah arsitektur perangkat lunak surveilans mikrobiologi adaptif berprinsip *read-only* yang menghubungkan hasil kultur darah dan uji kepekaan antimikroba (*Antimicrobial Susceptibility Testing* / AST) terverifikasi—dengan fokus studi awal *Escherichia coli* resistan sefalosporin generasi ketiga (SDG 3.d.2)—menuju respons investigasi yang dapat ditelusuri dan diaudit.

Tiga pilar rekayasa utama yang diuji komputasional (300 benih berpasangan × 4 bangsal × 104 minggu = **62.400 minggu-bangsal uji** per skenario):
1. **Kontrak Keputusan Ortogonal Dua Jalur & Non-Masking Sentinel Bypass**: Memisahkan skor Binomial LLR-CUSUM berpenyebut (`Jalur I`) dari Gerbang Kepercayaan 4-Dimensi (`Jalur II`: $n_t \ge 20$, $q_t \ge 90\%$, $c_t \ge 95\%$, $\tau_{90} \le 24\text{ jam}$ + rasio volume kultur). Pada lonjakan bertahap S2 (anggaran alarm palsu setara ambang jumlah A), recall naik **+17,25 pp** ($p = 1{,}34 \times 10^{-39}$); saat blackout kiriman S8, **0/1.200 sentinel luput** (vs 100% luput pada filter mutu naif).
2. **Eskalasi Pra-SLA Proaktif 0,75 Jam & Mesin Status Tertutup**: Memicu petugas cadangan 45 menit sebelum batas SLA terima 2 jam memangkas keterlambatan penerimaan dari **60,50% → 1,32%** (**−97,8%**) dengan *trade-off* jujur 5,04% ping dini. Koreksi versi LIS (`v2`) menautkan jejak tetapi **tidak pernah** menutup tiket otomatis.
3. **Invarian Telemetri Domain Frekuensi (Diagram Bode) & Kejujuran Mode Gagal MNAR**: Membuktikan analitik bahwa pemulusan beban kerja $\alpha = 0{,}25$ meredam siklus 4 mingguan sebesar **−13,98 dB (sisa amplitudo 20,0%)** dengan jeda fase **−36,87°**; serta melaporkan secara transparan kenaikan alarm palsu pada hilang selektif MNAR (S7) yang ditandai oleh `DATA_REVIEW`.

## Identitas Visual Platform (`SIRKUIT RESISTANSI • VSI-01`)
Antarmuka *award-grade interactive engineering showcase* memadukan bahasa desain hibrida **Dark Retro-Digital Oscilloscope × Dark Frutiger Aero Glassmorphism × Avant-Garde 3D Holographic Typography** di atas koreografi gulir editorial:
1. **Tipografi Hibrida & Efek 3D Hologram Ghost Echo:** Mengontraskan judul utama masif `Syne` (Weight 800, `clamp(2.75rem, 6.8vw, 6.2rem)`) beraksen kaligrafi swash editorial (`Cormorant Garamond Italic` & `Cinzel Decorative` pada inisial kunci **B**iomedis dan **T**ertutup) dengan label mikro-telemetri `JetBrains Mono` 11 px (`tabular-nums`) serta teks tubuh `Space Grotesk` yang jernih dan mengalir manusiawi tanpa satu pun simbol `//`. Judul utama dilengkapi ekstrusi 3D kromatik (`#041E22`, `#00F5D4`, `#A855F7`) serta jejak fosfor *Ghost Echo* (`::after`, pergeseran `6px / -5px` dengan *parallax micro-tracking*).
2. **Bioluminescent Obsidian & Clinical Drafting Glass (Dark/Light + Dwibahasa ID/EN):** Mode gelap bawaan (`#05070A`) menampilkan aura cahaya sian (`#00F5D4`) dan zamrud (`#10B981`) terblur `140px`, kisi osiloskop `48px`, *scanline* CRT halus, dan kartu `.aero-glass` (`backdrop-filter: blur(20px)` + pantulan tepi atas `rgba(255,255,255,0.16)`), sedangkan mode terang (`#EDF3F8`) menghadirkan kaca gambar teknis klinis beraksen biru medis `#0284C7`. Tersedia pemilih tema dan bahasa **Indonesia / Inggris** instan berbasis `localStorage`.
3. **Gelombang Osiloskop Hidup, 3D Explode Enam Modul & Monitor CRT VHS 100vh:** Dilengkapi kanvas gelombang denyut telemetri hidup pada panel beranda dan kartu modul, panggung *scroll-scrubbed 3D Explode* enam modul perangkat lunak (`01–06`), monitor tabung CRT lengkung 100vh dengan karosel 3D lima kaset VHS bukti rekayasa, simulator dua jalur CUSUM, osiloskop Bode domain-*z* (`−13,98 dB`), serta *sandbox* audit tertutup SHA-256.

## Reproduksibilitas Penuh (Python 3.14)
```bash
# 1. Jalankan benchmark 300 benih berpasangan (S0–S10 + S9 antrean + Bode + 12 unit test)
python experiments/simulasi_sirkuit.py

# 2. Jalankan auditor independen tanpa impor simulator (verifikasi SHA-256 & 0 selisih)
python experiments/audit_independen.py

# 3. Bangkitkan ulang seluruh 7 gambar publikasi 300 DPI & diagram UML 2.5
python figures/generate_figures.py

# 4. Uji E2E website & paritas Python-JS di Chromium headless
python tools/verify_and_capture_web.py
```

## Menjalankan Website Lokal & Deploy ke Vercel
- **Lokal (tanpa build step):** buka langsung `index.html` atau jalankan `python -m http.server 8080` lalu kunjungi `http://localhost:8080`.
- **Deploy ke Vercel:** Impor repositori ini di [vercel.com/new](https://vercel.com/new) → Framework Preset: **Other** → Build Command: *(kosongkan)* → Output Directory: `.` → klik **Deploy**. Konfigurasi header keamanan sudah tersedia di `vercel.json`.

> **Peringatan Etika & Batas Klaim:** Seluruh angka simulasi dan demo dasbor berasal dari **data sintetis (Zero PHI)**. Sistem ini adalah prototipe perangkat lunak pendukung keputusan proses, bukan perangkat medis diagnostik dan tidak terhubung ke sistem rumah sakit nyata.
