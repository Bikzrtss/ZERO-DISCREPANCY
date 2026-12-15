# SIRKUIT RESISTANSI: SURVEILANS LABORATORIUM ADAPTIF BERBASIS MUTU DATA DAN TINDAK LANJUT TERTUTUP UNTUK MEMPERCEPAT RESPONS TERHADAP DUGAAN KLASTER BAKTERI RESISTAN ANTIBIOTIK DI RUMAH SAKIT

**Penulis:** Bimo Satrio — Universitas Brawijaya  
**Kompetisi:** JTLM National Competition 2027 — Poltekkes Kemenkes Denpasar (Subtema B: *Transformasi Digital dalam Pelayanan Laboratorium Medis untuk Mewujudkan Pemeriksaan yang Lebih Cepat, Tepat, dan Akurat*)  
**Nama Platform Web Pendamping:** `SIRKUIT RESISTANSI • VSI-01` (*Verified Signal Instrument*)  
**Repositori GitHub:** `https://github.com/Bikzrtss/ZERO-DISCREPANCY`  
**Status Bukti:** Simulasi komputasional *in silico* 300 benih berpasangan (62.400 minggu-bangsal uji per skenario, *Zero PHI*, 12/12 uji batas domain lulus, audit independen SHA-256 **0 selisih**, paritas Python–JS **11/11**).

---

## PENDAHULUAN

Enam isolat *Escherichia coli* yang resistan terhadap antibiotik muncul dari satu bangsal rumah sakit dalam sepekan—jumlah yang sama persis dengan pekan sebelumnya. Bagi aturan berbasis jumlah kasus semata, tidak tampak lonjakan yang perlu diselidiki. Padahal, pekan lalu tercatat 60 episode kultur darah yang dapat dinilai (10%), sedangkan pekan ini hanya 30 episode sehingga proporsinya berlipat ganda menjadi 20%. Persoalan kian pelik bila separuh laporan sistem informasi laboratorium (*Laboratory Information System*, LIS) ternyata belum terkirim akibat gangguan jaringan: hasil uji kepekaan antimikroba (*antimicrobial susceptibility testing*, AST) sudah sah secara analitik, tetapi kehilangan daya guna klinis bila kelayakan datanya tidak terverifikasi dan tidak ada pemilik tindak lanjut sebelum pergantian giliran kerja.

Urgensi persoalan ini nyata di Indonesia. Rilis Organisasi Kesehatan Dunia (*World Health Organization*, WHO) Indonesia pada November 2026 berdasarkan pemodelan beban penyakit global tahun 2021 menaksir sekitar 36.500 kematian diatribusikan langsung pada resistansi antimikroba (*antimicrobial resistance*, AMR) bakteri dan 147.000 kematian berkaitan dengannya—dua kategori kontrafaktual terpisah yang tidak boleh dijumlahkan, dengan catatan bahwa resistansi adalah kemampuan biologis bakteri bertahan terhadap antibiotik, bukan tubuh pasien yang kebal obat (Arista, 2026; GBD 2021 Antimicrobial Resistance Collaborators, 2024). Penguatan nasional melalui survei infeksi aliran darah (*bloodstream infection*, BSI) di 80 rumah sakit (Arista, 2025), pelatihan respons klaster di tujuh rumah sakit rujukan (Arista, 2026), serta Keputusan Direktur Jenderal Kesehatan Lanjutan Nomor HK.02.02/D/1476/2026 yang mencatat 70,8% isolat *E. coli* darah tahun 2024 resistan seftriakson (Kementerian Kesehatan Republik Indonesia, 2026, hlm. 4) menuntut transformasi digital laboratorium pascaverifikasi.

Esai ini menggagas **SIRKUIT RESISTANSI**, arsitektur perangkat lunak surveilans laboratorium adaptif berprinsip baca-saja (*read-only*) tanpa tambahan alat medis fisik. Pertanyaan inti yang diuji adalah apakah pemisahan ortogonal antara sinyal statistik berpenyebut dan kelayakan data empat dimensi, jalur pintas *sentinel* tak-terhambat, serta eskalasi pra-batas layanan (*pre-SLA*) mampu meningkatkan sensitivitas deteksi, kestabilan alarm palsu, dan keterlacakan respons pada aliran data laboratorium yang tidak sempurna—tanpa mengklaim pencegahan penularan klinis sebelum uji prospektif dilaksanakan.

## PEMBAHASAN

### 1. Kesenjangan antara Peringatan Otomatis dan Tindakan Nyata di Bangsal

Kemiripan profil resistansi beberapa isolat di satu bangsal belum membuktikan penularan nosokomial, melainkan pemicu investigasi lapangan dan pengetikan molekuler. Pada himpunan data rumah sakit yang sama, tiga sistem deteksi otomatis—WHONET-SaTScan, CLAR, dan P75—menghasilkan 9, 319, dan 472 peringatan, membuktikan tingginya risiko kelelahan alarm (*alert fatigue*) bila beban peringatan tidak dikendalikan (Sim et al., 2024). Lebih jauh, uji acak berkelompok di 82 rumah sakit menunjukkan bahwa peringatan klaster otomatis semata tidak menurunkan ukuran wabah secara bermakna (rasio laju 0,78; interval kepercayaan 95%: 0,40–1,52) (Baker et al., 2024). Kontra-bukti tersebut menegaskan bahwa inovasi digital laboratorium wajib lebih dulu membuktikan perbaikan indikator proses: ketepatan membaca gangguan kiriman data, kecepatan penerimaan tugas, dan kepastian disposisi tertutup (Mitra & Sharma, 2026), sebagaimana dipetakan pada **Tabel 1**.

**Tabel 1.** Pemetaan posisi kebaruan SIRKUIT RESISTANSI terhadap pendekatan surveilans dan komunikasi laboratorium terdahulu.

| Pendekatan | Kekuatan Utama | Batas Bukti / Celah | Kontribusi Teruji SIRKUIT |
| --- | --- | --- | --- |
| WHONET-SaTScan (Sim et al., 2024) | Manajemen data AST & deteksi ruang-waktu teruji luas | Belum memadukan cakupan kiriman LIS & siklus disposisi lokal | Menautkan skor sinyal ke mutu *feed* & tiket berpemilik |
| CLAR & P75 (Sim et al., 2024) | Peringatan berbasis aturan & statistik otomatis | Jumlah alarm bervariasi tajam (9–472); risiko kelelahan alarm | Kalibrasi anggaran alarm setara & pembandingan kurva Pareto |
| Pemantau *Drop-Off* ELR (Greene et al., 2020) | Mengenali penurunan pelaporan elektronik secara dini | Belum dikaitkan dengan gerbang abstensi & bypass *sentinel* | Gerbang Kepercayaan 4D paralel + monitor bias volume |
| Komunikasi Hasil Kritis & SOP PPI | Menetapkan wewenang klinis dan jalur eskalasi manusia | Berfokus kasus individual; beban rekap bangsal sering tertinggal | Eskalasi pra-SLA 0,75 jam & audit *append-only* tanpa tutup otomatis |
| **SIRKUIT RESISTANSI (Usulan)** | **Kontrak ortogonal dua jalur + kontrol antrean & Bode** | **Data sintetis; rentan bias MNAR bila tidak diaudit petugas** | **0% *sentinel* luput; −97,8% telat terima; uji *pilot* terukur** |

*Sumber: Olahan sintesis literatur dari Sim et al. (2024), Greene et al. (2020), Baker et al. (2024), serta Mitra dan Sharma (2026).*

### 2. Arsitektur Perangkat Lunak Enam Modul dan Peran Sentral ATLM

Pedoman nasional membagi peran surveilans antara laboratorium mikrobiologi, tim Pencegahan dan Pengendalian Infeksi (PPI), serta Program Pengendalian Resistansi Antimikroba (PPRA) (Kementerian Kesehatan Republik Indonesia, 2026, hlm. 34–36; World Health Organization Regional Office for the Western Pacific, 2022). SIRKUIT RESISTANSI menerjemahkannya ke dalam enam modul perangkat lunak *read-only* (**Gambar 1**; cetak biru UML pada **Lampiran 3**). Modul 01 menarik salinan hasil AST sah berformat *DiagnosticReport* *Fast Healthcare Interoperability Resources* (FHIR) R4 atau CSV dengan pseudonimisasi lokal sesuai aturan rekam medis dan pelindungan data pribadi (Health Level Seven International, 2019; Kementerian Kesehatan Republik Indonesia, 2022; Republik Indonesia, 2022). Di Modul 02 (*Quality Gate*), Ahli Teknologi Laboratorium Medik (ATLM) memvalidasi 17 bidang data, memisahkan standar CLSI dari EUCAST beserta versinya, menautkan revisi laporan (v2 menggantikan v1 tanpa menghapus jejak), serta mendeduplikasi episode 14 hari sebelum aliran data bercabang ortogonal ke Modul 03–06 tanpa mengubah terapi maupun menggantikan SOP telepon nilai kritis.

![Gambar 1 UML Swimlane](../figures/fig1_uml_swimlane_sirkuit.png)

**Gambar 1.** Diagram aktivitas *Unified Modeling Language* (UML) versi 2.5 empat lajur (*swimlane*) yang memisahkan Jalur I (Radar Resistansi dan jalur pintas *sentinel*) secara ortogonal dari Jalur II (Gerbang Kepercayaan 4D), bermuara pada tindak lanjut tertutup ATLM, mikrobiolog klinik, PPI, dan PPRA. Sumber: Rancangan arsitektur penulis (cetak biru lengkap PlantUML pada **Lampiran 3**).

### 3. Formulasi Matematis Radar Resistansi dan Gerbang Kepercayaan 4D

Agar validasi awal terfokus dan terukur, sasaran dibatasi pada satu indikator prioritas: isolat darah *Escherichia coli* yang resistan terhadap sefalosporin generasi ketiga, selaras dengan indikator Tujuan Pembangunan Berkelanjutan (*Sustainable Development Goals*, SDGs) 3.d.2 (World Health Organization, 2025). Untuk satu bangsal pada minggu ke-*t*, definisikan $n_t$ sebagai banyaknya episode pasien unik dengan isolat target yang memiliki hasil AST dapat dinilai (*evaluable*) menggunakan jendela deduplikasi operasional 14 hari (sensitivitas 7 dan 30 hari diuji pada **Lampiran 4**), dan $x_t$ sebagai bagian episode yang resistan ($0 \le x_t \le n_t$). Kultur darah negatif tidak dimasukkan ke dalam penyebut $n_t$ agar proporsi resistansi tidak bias, melainkan dipantau terpisah sebagai indikator volume pemeriksaan. Bila $n_t = 0$, proporsi $p_t$ dinyatakan tidak tersedia—bukan 0%—dan skor sebelumnya dipertahankan.

Untuk menangkap lonjakan kecil yang menumpuk lintas pekan, Modul 03 menerapkan bagan jumlah kumulatif (*cumulative sum*, CUSUM) rasio *likelihood* binomial satu sisi (Gan, 1993). Proporsi acuan lokal $p_0$ dihitung dari 26 minggu *baseline* bersih dengan pemulusan ringan $p_0 = (X_{\text{awal}} + 0{,}5)/(N_{\text{awal}} + 1)$ dan dibekukan selama evaluasi, lalu dibandingkan terhadap peluang alternatif $p_1 > p_0$ melalui persamaan (1) dan (2):

$$L_t = x_t \ln\left(\frac{p_1}{p_0}\right) + (n_t - x_t)\ln\left(\frac{1-p_1}{1-p_0}\right) \tag{1}$$

$$S_t = \max(0;\; S_{t-1} + L_t) \tag{2}$$

Persamaan ini langsung memecahkan paradoks enam kasus pada pendahuluan. Dengan parameter ilustratif $p_0 = 0{,}10$, $p_1 = 0{,}25$, ambang $h = 4{,}00$, dan skor awal $S_{t-1} = 2{,}00$, temuan 6/60 menghasilkan bobot $L_t = -4{,}35$ sehingga $S_t$ turun ke 0,00 (tidak ada bukti lonjakan). Sebaliknya, temuan 6/30 menghasilkan $L_t = +1{,}12$ sehingga $S_t$ naik ke 3,12; ketika pola 6/30 berulang pada pekan berikutnya, skor menembus ambang menjadi $S_t = 4{,}24 \ge 4{,}00$ dan memicu peninjauan prioritas sebelum diatur ulang dengan riwayat tetap tersimpan. Namun, sinyal statistik saja belum memadai apabila kiriman data pincang: Greene et al. (2020) mengonfirmasi 39 dari 62 sinyal penurunan pelaporan laboratorium elektronik selama 42 minggu di New York yang kerap tersembunyi meski berkas yang masuk tampak utuh. Karena itu, Modul 04 mengevaluasi empat dimensi mutu sekaligus—kelengkapan skema $q_t$, cakupan pengiriman *batch* terjadwal $c_t$, persentil ke-90 jeda penerimaan $\tau_{90,t}$, serta rasio volume kultur $r_{V,t} = V_t / V_{\text{awal}}$—melalui persamaan (3)–(5):

$$q_t = \frac{\text{rekaman lengkap}}{\text{rekaman diterima}}, \quad c_t = \frac{\text{batch diterima}}{\text{batch terjadwal}} \tag{3}$$

$$G_t = (n_t \ge n_{\min}) \land (q_t \ge q_{\min}) \land (c_t \ge c_{\min}) \land (\tau_{90,t} \le l_{\max}) \tag{4}$$

$$D_t = \begin{cases} \text{REVIEW\_PRIORITAS} & \text{jika } \text{sentinel} \lor S_t \ge h \\ \text{BUKTI\_TERBATAS} & \text{jika } \neg G_t \\ \text{TIDAK\_ADA\_SINYAL} & \text{lainnya} \end{cases} \tag{5}$$

Nilai ambang rancangan awal pada simulasi ditetapkan $n_{\min} = 20$, $q_{\min} = 90\%$, $c_{\min} = 95\%$, dan $l_{\max} = 24$ jam (seluruhnya wajib dikalibrasi setempat). Kebaruan inti terletak pada sifat ortogonal persamaan (5): kegagalan $G_t$ atau penyimpangan rasio volume $r_{V,t} \notin [0{,}65;\; 1{,}65]$ membuka tiket paralel `DATA_REVIEW` bagi ATLM dan petugas teknologi informasi (TI), tetapi **tidak pernah** menahan sinyal statistik maupun *sentinel* SOP menuju `REVIEW_PRIORITAS`. Dengan demikian, status `BUKTI_TERBATAS` secara eksplisit membedakan ketiadaan data dari rasa aman semu.

### 4. Pembuktian Komputasional, Ablasi, dan Pengungkapan Jujur Mode Gagal

Pengujian dilakukan secara pra-registrasi menggunakan data sintetis (*zero patient data*) pada Python 3.14.0 dengan 300 benih acak berpasangan lintas empat bangsal selama 104 minggu (26 minggu *baseline*, 26 minggu kalibrasi terpisah, dan 52 minggu pengujian terpisah = 62.400 minggu-bangsal uji per skenario; rincian 12/12 uji batas domain dan audit SHA-256 tanpa selisih pada **Lampiran 4**). Lima varian dibandingkan secara adil pada aliran data deduplikasi identik: Metode A (ambang jumlah kasus tetap, $k_A = 9$), Metode B (CUSUM standar tanpa gerbang mutu), Ablasi C−Bypass (penyaring mutu naif yang menahan alarm saat $G_t$ salah), C-Ketat ($h = 4{,}2$ yang dikalibrasi menyamai anggaran alarm palsu A $\le 0{,}40/100$ minggu-bangsal), dan Model C penuh ($h = 3{,}0$ pada anggaran $\le 1{,}00/100$ minggu-bangsal). Alarm berulang dari satu episode digabung dalam jendela enam minggu.

Pada skenario lonjakan bertahap S2 (peluang naik 10% → 25% selama enam minggu, 1.200 klaster sintetis), **Gambar 2a** membuktikan keunggulan struktural yang tidak bergantung pada kelonggaran ambang. Pada anggaran alarm palsu yang **lebih rendah** daripada A (0,343 vs 0,345 per 100 minggu-bangsal; 181 vs 182 alarm palsu), C-Ketat mendeteksi 957 dari 1.200 kejadian (79,75%) dibanding 750 kejadian pada A (62,50%)—selisih +17,25 poin persentase (interval kepercayaan bootstrap 95%: +14,58 hingga +19,83 pp; uji McNemar $\chi^2 = 154{,}31$; $p = 1{,}34 \times 10^{-39}$). Pada anggaran standar 1,00/100, Model C penuh menangkap 1.045 kejadian (87,08%; +24,58 pp; $p = 1{,}42 \times 10^{-73}$) dengan 484 alarm palsu (0,917/100) serta mempercepat median jeda deteksi kejadian tertangkap dari empat menjadi tiga minggu (155 kejadian tetap terlewat dan dilaporkan terpisah tanpa menyamarkan penyensoran). Pengujian ulang pada rezim endemik tinggi Indonesia S10 ($p_0 = 70\% \to 85\%$, mendekati proporsi 70,8% pada Kemenkes 2026) mengonfirmasi pola serupa: C menangkap 72,58% (871/1.200) dibanding 25,17% (302/1.200) pada A (+47,42 pp; $p = 5{,}33 \times 10^{-133}$).

![Gambar 2 Benchmark Pareto dan Ablasi](../figures/fig2_benchmark_pareto_ablation.png)

**Gambar 2.** (a) Kurva Pareto *recall* terhadap alarm palsu pada lonjakan bertahap S2 (10%→25%) dan rezim endemik S10 (70%→85%) dengan interval kepercayaan bootstrap 95% (2.000 sampel ulang); (b) uji ketahanan, ablasi jalur pintas *sentinel* (S4, S8), lonjakan volume 2× (S5), serta pengungkapan kegagalan MNAR (S7). Sumber: Simulasi komputasional penulis (data sintetis, 300 benih berpasangan).

**Tabel 2.** Ringkasan hasil uji ketahanan, ablasi arsitektur, dan pengungkapan mode gagal (62.400 minggu-bangsal uji per skenario).

| Skenario & Ukuran Utama | A (Jumlah) | C−Bypass (Naif) | C-Ketat (Setara FA) | C (SIRKUIT Penuh) | Tiket Mutu |
| --- | ---: | ---: | ---: | ---: | ---: |
| S2: Lonjakan bertahap (*Recall* %) | 62,5% (750) | 86,8% (1.041) | **79,8% (957)** | **87,1% (1.045)** | 1.321 |
| S3: Duplikasi +45% (FA / 100 wb)* | 0,37 (5,40*) | 0,90 | 0,32 | 0,91 (8,06*) | 1.375 |
| S4: *Blackout* 2 mgg + 50% (*Recall*) | 19,3% (231) | **4,3% (52)** | 81,9% (983) | **89,9% (1.079)** | 8.409 |
| S5: Volume kultur 2× (FA / 100 wb) | **8,84 (5.514)** | 0,62 (388) | **0,28 (175)** | **0,62 (388)** | 57.089 |
| S6: Bangsal kecil *n* ≈ 8 (*Recall*) | 0,3% (3) | 0,1% (1) | 85,4% (1.025) | **92,0% (1.104)** | 62.389 |
| **S7: MNAR 60% gagal (FA / 100)** | **0,34 (211)** | 0,84 (524) | 1,11 (691) | **2,68 (1.674)**† | **10.781** |
| S8: *Sentinel* saat *blackout* (*Recall*) | 0,0% (0) | **0,0% (0)** | **100% (1.200)** | **100% (1.200)** | 4.881 |
| S10: Endemik 70%→85% (*Recall*) | 25,2% (302) | 71,8% (862) | 66,3% (795) | **72,6% (871)** | 1.378 |

*Sumber: Simulasi penulis (Python 3.14.0, 300 benih). \*Nilai kurung pada S3 adalah FA/100 bila deduplikasi dimatikan (ablasi pipeline). †Pengungkapan jujur kegagalan MNAR: C memicu 7,9× FA lebih tinggi dari A, tetapi membuka 10.781 bendera `DATA_REVIEW`.*

Uji ablasi pada **Tabel 2** dan **Gambar 2b** menyingkap empat temuan kritis. Pertama, pada gangguan kiriman S4 (putus total dua pekan lalu cakupan 50% dan jeda 30 jam), penyaring mutu naif (`C−Bypass`) meruntuhkan deteksi ke 4,3% (52/1.200) dan kehilangan **seluruh 1.200 kejadian *sentinel*** (0,0%) pada S8; sebaliknya, kontrak ortogonal Model C mempertahankan deteksi 89,9% pada S4 dan **100,0% (0 luput)** pada S8 sambil menandai 8.409 dan 4.881 minggu-bangsal untuk perbaikan data paralel. Kedua, ketika volume kultur darah berlipat ganda tanpa kenaikan risiko sejati (S5), ambang jumlah A meledakkan 5.514 alarm palsu (8,84/100), sedangkan Model C menekannya sebesar 93,0% menjadi 388 alarm palsu (0,62/100), dan deduplikasi episode pada S3 memangkas alarm palsu duplikasi sebesar 88,7% (dari 8,06 ke 0,91/100). Ketiga, pada skenario kegagalan jujur S7 (*missing not at random*, MNAR: 60% rekaman nonresistan hilang selektif), proporsi teramati melonjak artifisial sehingga C memicu 1.674 alarm palsu (2,68/100)—hampir delapan kali lipat A (211). Perangkat lunak tidak dapat merekonstruksi data yang hilang; namun, 10.781 bendera `DATA_REVIEW` yang dipicu oleh penurunan kelengkapan dan rasio volume memberi peringatan dini agar ATLM mencocokkan daftar kiriman ke sumber LIS sebelum menafsirkan tren.

### 5. Teori Kendali Tampilan Beban Kerja dan Eskalasi Pra-SLA Proaktif

Menangkap sinyal dengan tepat belum cukup apabila tugas terhenti di meja penerima. Dua perangkap operasional kerap luput dari rancangan dasbor biasa: distorsi visual akibat pemulusan grafik beban kerja dan keterlambatan eskalasi petugas. Misalkan $u_t$ menyatakan jumlah tugas investigasi mentah per minggu dan $y_t$ menyatakan beban yang ditampilkan dasbor setelah pemulusan eksponensial (*exponentially weighted moving average*, EWMA) orde satu:

$$y_t = \alpha u_t + (1 - \alpha) y_{t-1} \implies H(e^{j2\pi f}) = \frac{\alpha}{1 - (1 - \alpha)e^{-j2\pi f}} \tag{6}$$

Analisis respons frekuensi (Diagram Bode) pada **Gambar 3a** membuktikan secara analitik bahwa penapis halus dengan $\alpha = 0{,}25$ bekerja sebagai penapis lolos-rendah (*low-pass filter*) dengan frekuensi potong −3 dB pada 0,046 siklus/minggu (periode $\approx 21{,}7$ minggu). Ketika lonjakan klaster berosilasi pada siklus empat mingguan ($f = 0{,}25$ siklus/minggu), amplitudo yang tampak merosot menjadi $|H| = 0{,}200$ (**−13,98 dB**, menyisakan hanya 20,0% tinggi lonjakan sejati) disertai keterlambatan fase **−36,87°** ($\approx 0{,}41$ minggu). Karena itu, SIRKUIT menetapkan invarian antarmuka wajib: jumlah antrean mentah ($u_t$) dan usia tugas tertua harus selalu ditampilkan tanpa penapisan. Perlu dicatat bahwa analisis linier domain-*z* ini hanya berlaku bagi penapis tampilan, sedangkan mesin CUSUM bersifat nonlinier karena batas bawah nol dan aturan pengaturan ulang.

Pada sisi antrean manusia (S9, $N = 1.666$ tugas dengan peluang petugas utama tidak tersedia 60% dan target penerimaan percontohan dua jam serta triase empat jam), simulasi berpasangan pada **Gambar 3b** mengungkap cacat kebijakan eskalasi konvensional. Menghubungi petugas cadangan tepat pada batas SLA dua jam (K2) menurunkan tugas belum tertangani >4 jam dari 1.026 (61,58%) ke 527 (31,63%), tetapi tetap menyisakan **1.008 tugas (60,50%) terlambat diterima >2 jam**—identik dengan skema reaktif delapan jam (K1)—sebab eskalasi tepat di ambang batas sudah terlambat secara kausal. Sebaliknya, kebijakan **eskalasi pra-SLA proaktif pada 0,75 jam (45 menit, K3)** memangkas pelanggaran penerimaan >2 jam dari 1.008 menjadi hanya **22 tugas (1,32%; turun 97,8%)**, menekan tugas >4 jam ke 142 (8,52%), dan mempercepat median penerimaan dari 8,39 jam ke 1,15 jam. Biaya operasionalnya juga dilaporkan terbuka: 84 tugas (5,04%) menghasilkan panggilan cadangan dini ketika petugas utama sebenarnya masih merespons pada rentang 0,75–2,0 jam. Seluruh angka waktu ini merupakan target percontohan nonklinis; kondisi kritis individual tetap tunduk pada SOP telepon cepat rumah sakit.

![Gambar 3 Bode dan Antrean SLA](../figures/fig3_bode_and_queue_sla.png)

**Gambar 3.** (a) Diagram Bode magnitudo dan fase penapis tampilan beban kerja $H(z)$ yang membuktikan redaman −13,98 dB (sisa 20,0%) dan jeda fase −36,87° pada siklus empat mingguan ($\alpha = 0{,}25$); (b) perbandingan tiga kebijakan eskalasi antrean S9 ($N = 1.666$ tugas) menunjukkan penurunan 97,8% pelanggaran penerimaan pada pemicu pra-SLA 0,75 jam. Sumber: Perhitungan analitik dan simulasi penulis.

### 6. Uji Percontohan 12 Bulan, Tata Kelola Risiko, dan Kelayakan Ekonomi

Karena simulasi sengaja mengikuti model binomial yang menguntungkan CUSUM serta belum mewakili variabilitas nyata rumah sakit, penerapan wajib ditempuh melalui uji percontohan bertahap 12 bulan yang dapat dibatalkan kapan saja di satu laboratorium mikrobiologi rumah sakit. Fase 0–1 (bulan 1–2) menyepakati definisi episode, versi CLSI/EUCAST, perizinan etik-data, dan pengujian skema *read-only* pseudonim. Fase 2 (bulan 3–4) melakukan validasi retrospektif tersamar pada data historis berizin untuk mengkalibrasi ulang $p_0$, $p_1$, $h$, dan $n_{\min}$ (terutama pada bangsal kecil atau endemik tinggi). Fase 3 (bulan 5–6) menjalankan mode bayangan (*silent-mode*) tanpa memengaruhi keputusan klinis guna mengukur beban kerja riil ATLM, sebab pada skenario stabil S0 pun 2.820 dari 62.400 minggu-bangsal (4,52%) memicu pemeriksaan mutu. Untuk mencegah pencatatan ganda, nomor laporan LIS lama dipakai ulang dan kanal telepon cadangan tetap aktif bila sistem luring. Uji wajib dihentikan seketika (*stop rule*) apabila ada sinyal *sentinel* tertahan, akses menyimpang dari hak peran, atau beban review melampaui kapasitas tim. Perluasan ke Fase 4 (bulan 7–12) hanya disetujui pimpinan rumah sakit bila indikator proses terbukti membaik secara prospektif.

**Tabel 3.** Asumsi biaya awal uji percontohan satu rumah sakit, sensitivitas nilai waktu operasional, dan batas pengendalian risiko.

| Komponen / Dimensi | Dasar Perhitungan / Mekanisme Kontrol | Estimasi / Ambang Henti |
| --- | --- | --- |
| Pengembangan & pemetaan LIS | 120 jam rekayasa × Rp100.000/jam (asumsi lokal) | Rp12,0 juta |
| Validasi retrospektif & uji aman | 60 jam validasi (Rp6,0 jt) + keamanan/cadangan (Rp3,0 jt) | Rp9,0 juta |
| Pelatihan SOP & peladen lokal | Pelatihan tim (Rp3,0 jt) + peladen lokal opsional (Rp5,0 jt) | Rp8,0 juta (Rp3,0 jt*) |
| **Total CAPEX (+10% cadangan)** | **Dengan peladen lokal / *bila peladen RS sudah tersedia*** | **Rp31,9 jt (Rp26,4 jt*)** |
| OPEX & titik impas nilai waktu | OPEX Rp1,2 jt/bln; tarif Rp100 rb/jam → butuh >12 jam/bln | ≈17,7 bln (pada 30 jam/bln) |
| Risiko *alert fatigue* & MNAR | Anggaran FA, deduplikasi 14 hari, monitor rasio volume | Jeda otomatis bila melebihi kuota PPI |
| Risiko privasi & *sentinel* luput | Pseudonim lokal, RBAC, TLS, *bypass* tak-terhambat | Hentikan segera bila 1 *sentinel* tertahan |

*Sumber: Perhitungan asumsi rancangan penulis (bukan penawaran vendor; sensitivitas tarif Rp75–125 ribu/jam pada **Lampiran 4**). \*Pengurangan Rp5,0 juta sebelum kontingensi bila peladen rumah sakit telah tersedia.*

Model ekonomi pada **Tabel 3** disusun konservatif berdasarkan nilai kapasitas waktu kerja yang dialihkan (*nilai waktu = jam bersih dihemat × tarif/jam*), tanpa mengklaim penghematan biaya infeksi rumah sakit yang belum terbukti secara klinis. Dengan biaya operasi Rp1,2 juta/bulan dan tarif asumsi Rp100 ribu/jam, diperlukan penghematan bersih melebihi 12 jam/bulan agar manfaat operasional positif; pada 30 jam/bulan, sisa nilai waktu Rp1,8 juta/bulan setara investasi awal Rp31,9 juta dalam sekitar 17,7 bulan (atau 14,7 bulan tanpa peladen baru), sehingga masa uji satu tahun memang belum membuktikan pengembalian tunai. Secara keberlanjutan, gagasan ini menopang **SDG 3.d.2** melalui penguatan surveilans isolat darah *E. coli* resistan sefalosporin generasi ketiga di tingkat fasilitas (tanpa mengklaim pengukuran indikator nasional secara langsung), **SDG 9** lewat infrastruktur digital laboratorium yang tangguh dan hemat biaya, serta **SDG 17** melalui kemitraan lintas profesi ATLM, dokter mikrobiologi klinik, PPI, PPRA, dan rekayasa perangkat lunak. Sebagai demonstrasi transparansi terbuka, seluruh persamaan dan simulasi telah diwujudkan dalam purwarupa web interaktif luring **SIRKUIT RESISTANSI // VSI-01** dengan paritas matematis Python–JavaScript 11/11 tanpa selisih (**Lampiran 5**).

## PENUTUP

Enam hasil kultur darah resistan yang tampak sama pada dua pekan berturut-turut dapat menuntut dua pekerjaan berbeda secara serentak: pemeriksaan integritas aliran data laboratorium dan investigasi dugaan klaster di bangsal. Melalui simulasi komputasional berpasangan pada 62.400 minggu-bangsal uji, **SIRKUIT RESISTANSI** menunjukkan bahwa kontrak keputusan ortogonal dua jalur mampu melampaui ambang jumlah kasus pada anggaran alarm palsu setara (+17,25 pp pada lonjakan bertahap), mencegah kejatuhan deteksi akibat penyaring mutu naif (89,9% vs 4,3% saat gangguan kiriman; 100% vs 0% pada *sentinel*), menjaga kejujuran tampilan melalui analisis Bode (−13,98 dB pada $\alpha = 0{,}25$), serta memangkas pelanggaran penerimaan tugas hingga 97,8% lewat eskalasi pra-SLA 0,75 jam—seraya mengakui secara terbuka kerentanan terhadap hilang selektif MNAR.

SIRKUIT RESISTANSI tidak menjanjikan setiap klaster pasti terdeteksi atau setiap infeksi nosokomial otomatis tercegah tanpa pembuktian prospektif. Gagasan ini menawarkan fondasi transformasi digital laboratorium yang realistis, hemat biaya, dan dapat diaudit untuk diuji pertama kali secara terbatas melalui kolaborasi ATLM, dokter spesialis mikrobiologi klinik, tim PPI, PPRA, serta pengelola TI rumah sakit dengan kriteria lanjut-atau-henti (*go/no-go*) yang terukur. Pada setiap pergantian giliran kerja, kecepatan baru sungguh bermakna ketika petugas berikutnya dapat melihat tiga jawaban secara tercatat: apa yang berubah, seberapa layak data yang mendasarinya, dan siapa yang bertanggung jawab menuntaskan tindak lanjutnya.

---

## DAFTAR PUSTAKA

- Arista, N. (2025, February 13). *Indonesia launches groundbreaking national AMR survey on bloodstream infections*. World Health Organization. https://www.who.int/indonesia/news/detail/13-02-2025-indonesia-launches-groundbreaking-national-amr-survey-on-bloodstream-infections

- Arista, N. N. (2026, November 9). *From guidance to action: Indonesia strengthens hospital preparedness and response to AMR outbreaks*. World Health Organization. https://www.who.int/indonesia/news/detail/09-11-2026-from-guidance-to-action--indonesia-strengthens-hospital-preparedness-and-response-to-amr-outbreaks

- Baker, M. A., Septimus, E., Kleinman, K., Moody, J., Sands, K. E., Varma, N., Isaacs, A., McLean, L. E., Coady, M. H., Blanchard, E. J., Poland, R. E., Yokoe, D. S., Stelling, J., Haffenreffer, K., Clark, A., Avery, T. R., Sljivo, S., Weinstein, R. A., Smith, K. N., . . . Huang, S. S. (2024). A trial of automated outbreak detection to reduce hospital pathogen spread. *NEJM Evidence*, *3*(5), Article EVIDoa2300342. https://doi.org/10.1056/EVIDoa2300342

- Gan, F. F. (1993). An optimal design of CUSUM control charts for binomial counts. *Journal of Applied Statistics*, *20*(4), 445–460. https://doi.org/10.1080/02664769300000045

- GBD 2021 Antimicrobial Resistance Collaborators. (2024). Global burden of bacterial antimicrobial resistance 1990–2021: A systematic analysis with forecasts to 2050. *The Lancet*, *404*(10459), 1199–1226. https://doi.org/10.1016/S0140-6736(24)01867-1

- Greene, S. K., Andrews, E. M., Evans Lloyd, P., Baumgartner, J., & Peterson, E. R. (2020). Detecting drop-offs in electronic laboratory reporting for communicable diseases in New York City. *Journal of Public Health Management and Practice*, *26*(6), 570–580. https://doi.org/10.1097/PHH.0000000000000969

- Health Level Seven International. (2019). *DiagnosticReport* (FHIR Release 4, Version 4.0.1). https://hl7.org/fhir/R4/diagnosticreport.html

- Kementerian Kesehatan Republik Indonesia. (2022). *Peraturan Menteri Kesehatan Republik Indonesia Nomor 24 Tahun 2022 tentang Rekam Medis*. https://peraturan.bpk.go.id/Details/245544/permenkes-no-24-tahun-2022

- Kementerian Kesehatan Republik Indonesia. (2026). *Keputusan Direktur Jenderal Kesehatan Lanjutan Nomor HK.02.02/D/1476/2026 tentang Pedoman Surveilans Resistansi Antimikroba di Rumah Sakit*. https://jdih.kemkes.go.id/documents/keputusan-direktorat-jenderal-kesehatan-lanjutan-nomor-hk0202d14762026

- Mitra, P., & Sharma, P. (2026). From notification to clinical disposition: Closing the loop for critical laboratory results [Editorial]. *Indian Journal of Clinical Biochemistry*, *41*(5), 645–647. https://doi.org/10.1007/s12291-026-01453-1

- Republik Indonesia. (2022). *Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022

- Sim, J. X. Y., Pinto, S., & van Mourik, M. S. M. (2024). Comparing automated surveillance systems for detection of pathogen-related clusters in healthcare settings. *Antimicrobial Resistance & Infection Control*, *13*(1), Article 69. https://doi.org/10.1186/s13756-024-01413-5

- World Health Organization. (2025, March 28). *SDG indicator metadata: Indicator 3.d.2, percentage of bloodstream infections due to selected antimicrobial-resistant organisms*. United Nations Statistics Division. https://unstats.un.org/sdgs/metadata/files/Metadata-03-0d-02.pdf

- World Health Organization Regional Office for the Western Pacific. (2022). *Responding to outbreaks of antimicrobial-resistant pathogens in health-care facilities: Guidance for the Western Pacific region*. https://www.who.int/publications/i/item/9789290619970

---

## LAMPIRAN

### Lampiran 1. Surat Pernyataan Orisinalitas Karya
Lembar Surat Pernyataan Orisinalitas Karya resmi (tautan panitia: https://bit.ly/LembarOrisinalitasKaryaJTLMNationalCompetition) wajib diisi, ditandatangani di atas materai sesuai ketentuan panitia oleh penulis (**Bimo Satrio, Universitas Brawijaya**), lalu disisipkan pada halaman ini sebelum ekspor PDF pengumpulan akhir.

### Lampiran 2. Hasil Pemeriksaan Similaritas Turnitin
Laporan lengkap pemeriksaan similaritas Turnitin (*Similarity Report*) wajib dilampirkan utuh pada bagian ini setelah pemeriksaan naskah final oleh penulis (batas maksimum kemiripan sesuai buku panduan JTLM National Competition 2027: **≤ 20%**).

### Lampiran 3. Cetak Biru Arsitektur Enam Modul, Kontrak Data 17 Bidang, dan Spesifikasi PlantUML / UML 2.5

| Kode | Modul Logis | Standar & Antarmuka | Fungsi Operasional & Invarian Penanganan Gagal |
| --- | --- | --- | --- |
| 01 | Adapter LIS/SIMRS | FHIR R4 / CSV *Read-Only* | Tarik salinan AST sah dengan pseudonimisasi lokal; idempoten tanpa ubah sumber. |
| 02 | *Quality Gate* | Skema 17 Bidang & Dedup | Tautkan koreksi v1→v2; kunci versi CLSI/EUCAST; deduplikasi 14 hari; pisah kultur negatif. |
| 03 | *Resistance Radar* | Binomial LLR-CUSUM | Hitung $L_t$ dan $S_t$ pada penyebut $n_t$; jika $n_t=0$ tahan $S_t$ dan tandai $p_t$ tak tersedia. |
| 04 | *Confidence Gate* | Vektor 4D + Volume | Cek $n_t\ge 20$, $q_t\ge 90\%$, $c_t\ge 95\%$, $\tau_{90}\le 24$j & rasio volume; buka `DATA_REVIEW` paralel. |
| 05 | *Closed-Loop* | Pra-SLA 0,75j & Bypass | Salurkan *sentinel* tanpa hambatan (0% luput); panggil cadangan 45 mnt sebelum SLA 2j. |
| 06 | *Audit Store* | Ledger *Append-Only* & RBAC | Catat pemilik, waktu, alasan disposisi, hash; tanpa tutup otomatis; ubah parameter butuh komite. |

![Gambar L3.1 UML Sequence Parallel](../figures/figL3_1_uml_sequence_parallel.png)

![Gambar L3.2 UML Component & State Machine](../figures/figL3_2_uml_component_state.png)

#### `fig1_activity_swimlane.puml`

```plantuml
@startuml SirkuitResistansi_Activity_Swimlane
!theme plain
skinparam backgroundColor #FFFFFF
skinparam defaultFontName "Times New Roman"
skinparam ActivityBorderColor #1B365D
skinparam ActivityBackgroundColor #F4F7FA
skinparam SwimlaneBorderColor #334155

title Diagram Aktivitas UML 2.5 — Kontrak Keputusan Ortogonal Dua Jalur SIRKUIT RESISTANSI

|LIS / SIMRS (Read-Only)|
start
:Hasil Kultur Darah & AST Terverifikasi\n(FHIR DiagnosticReport / CSV Pseudonim);

|Quality Gate & Deduplikasi|
:Validasi Skema, Versi Koreksi,\nStandar Breakpoint (CLSI/EUCAST),\ndan Deduplikasi Episode (14 Hari);
:Hitung Penyebut Evaluable (n_t),\nKasus Resistan (x_t), dan Vektor Mutu\n(q_t, coverage c_t, lag tau_90, rasio volume);

|Mesin Keputusan Ortogonal|
fork
  :Jalur I — Radar Resistansi\nHitung LLR Binomial L_t & CUSUM S_t;
  if (Flag Sentinel SOP Aktif\nATAU S_t >= h?) then (Ya)
    :Emit Tiket REVIEW_PRIORITAS\n(Tak Pernah Ditahan oleh Gate);
  else (Tidak)
    if (Gerbang Kepercayaan G_t = TRUE?) then (Ya)
      :Status: TIDAK_ADA_SINYAL\n(Pada Model Statistik);
    else (Tidak)
      :Status: BUKTI_TERBATAS\n(Abstensi — Bukan Aman);
    endif
  endif
fork again
  :Jalur II — Gerbang Kepercayaan (4D)\nCek n_t>=20, q_t>=90%, c_t>=95%, lag<=24j\n+ Monitor Rasio Volume Kultur;
  if (G_t = FALSE ATAU Anomali Volume?) then (Ya)
    :Buka Tiket Paralel DATA_REVIEW\n(Tidak Menutup Jalur I);
  else (Tidak)
    :Status Mutu: MUTU_MEMADAI;
  endif
end fork

|ATLM, Mikrobiolog, PPI & PPRA|
if (Tiket REVIEW_PRIORITAS Terbuka?) then (Ya)
  :Pra-SLA Eskalasi Proaktif (0,75 jam)\nKonfirmasi Penerimaan (ACKNOWLEDGED);
  :Investigasi Mikrobiologi & Epidemiologi\n(INVESTIGATING -> PPI / PPRA);
  :Catat Disposisi Beralasan\n(RESOLVED / DISMISSED_WITH_REASON);
endif
if (Tiket DATA_REVIEW Terbuka?) then (Ya)
  :Audit ATLM + TI Rumah Sakit\n(Cek Feed, Kelengkapan, Bias Seleksi);
endif
:Rekam ke Audit Ledger Append-Only\n(Tautan Versi, Owner, Timestamp, Hash);
stop
@enduml
```

#### `figL3_1_sequence.puml`

```plantuml
@startuml SirkuitResistansi_Sequence_Parallel
!theme plain
title Diagram Sekuens UML 2.5 — Penanganan Sinyal Klaster & Gangguan Kiriman Secara Paralel

participant "LIS / SIMRS\n(Read-Only)" as LIS
participant "Quality Gate &\nDeduplikasi" as QG
participant "Radar CUSUM +\nConfidence Gate" as ENG
participant "Closed-Loop\nRouter & Audit" as CL
actor "ATLM &\nTI RS" as ATLM
actor "Mikrobiolog,\nPPI & PPRA" as PPI

LIS -> QG : Batch AST terverifikasi (episode_id_pseudo, versi v1)
QG -> QG : Deduplikasi 14 hari + cek versi breakpoint CLSI/EUCAST
QG -> ENG : Kirim (n_t, x_t, q_t, cov_t=0.50, lag_t=30j, sentinel)

par Jalur I: Sinyal Epidemiologis & Non-Masking Sentinel Bypass
  ENG -> CL : Trigger REVIEW_PRIORITAS (S_t >= h ATAU sentinel=TRUE)
  CL -> PPI : Notifikasi Tiket #ALT (status=NEW, SLA ack <= 2 jam)
  alt Primer tidak merespons <= 0,75 jam (Pra-SLA Proaktif)
    CL -> PPI : Eskalasi ke Petugas Cadangan + Overlay OVERDUE jika > 2 jam
  end
  PPI -> CL : Konfirmasi (ACKNOWLEDGED) -> Investigasi (INVESTIGATING)
  PPI -> CL : Tutup dengan alasan wajib (RESOLVED / DISMISSED_WITH_REASON)
else Jalur II: Antrean Perbaikan Mutu Data Paralel
  ENG -> CL : Trigger DATA_REVIEW (cov_t < 0,95 & lag_t > 24 jam)
  CL -> ATLM : Buka Tiket #DQ (status=DATA_REVIEW, paralel)
  ATLM -> LIS : Audit batch tertunda / hilang & koreksi feed
  LIS -> QG : Kirim ulang batch / versi koreksi (v2)
  QG -> CL : Tautkan versi v2 ke tiket terdahulu (TIDAK menutup #ALT otomatis)
end
@enduml
```

#### `figL3_2_state_machine.puml`

```plantuml
@startuml SirkuitResistansi_State_Machine
!theme plain
title Mesin Status (State Machine) UML 2.5 — Siklus Tindak Lanjut Tertutup SIRKUIT RESISTANSI

[*] --> NEW : S_t >= h ATAU Sentinel SOP

state "Jalur Tindak Lanjut Klinis-Epidemiologis" as MainTrack {
  NEW --> ACKNOWLEDGED : Petugas berwenang terima\n(Eskalasi Pra-SLA pada t = 0,75 jam)
  ACKNOWLEDGED --> INVESTIGATING : Verifikasi ATLM/Mikrobiolog\n& mulai telaah PPI/PPRA
  INVESTIGATING --> RESOLVED : Aksi SOP selesai +\nringkasan temuan dicatat
  INVESTIGATING --> DISMISSED_WITH_REASON : Artefak / bukan klaster +\nalasan wajib & identitas petugas
}

state "Overlay Non-Terminal (Paralel)" as Overlay {
  [*] --> ON_TIME
  ON_TIME --> OVERDUE : t_ack > 2 jam ATAU t_triage > 4 jam
  OVERDUE --> ON_TIME : Disposisi / eskalasi terselesaikan
}

state "Jalur Mutu Data Paralel" as QualityTrack {
  [*] --> MUTU_MEMADAI
  MUTU_MEMADAI --> DATA_REVIEW : G_t = FALSE ATAU Anomali Volume
  DATA_REVIEW --> MUTU_MEMADAI : Audit ATLM/TI selesai &\nfeed kembali normal
}

note bottom of MainTrack
  Invarian Keselamatan:
  1. Pembaruan/koreksi data LIS menautkan versi baru,
     TIDAK PERNAH menutup tiket aktif secara otomatis.
  2. Setiap transisi menulis entri append-only ke Audit Ledger.
end note
@enduml
```

### Lampiran 4. Audit Komputasional Monte Carlo, Sensitivitas, dan Manifes SHA-256

| Berkas Artefak (`experiments/`) | Ukuran (Bita) | SHA-256 Terverifikasi (`audit_independen.py`) |
| --- | ---: | --- |
| `simulasi_sirkuit.py` | 48.075 | `881f22b1b30b7a2a480dfa2e096bb3a76ae691561aaa385746fbdf94c9d72f01` |
| `results.json` | 95.106 | `b9201ff53e2a527d800cd01b934187602869543e0ff884acc5545fc0c81b4508` |
| `parity_vectors.json` | 8.904 | `db891678e39a29d56eba4cea77b6050abeeb0d789844fd00348255d79010284b` |
| `benchmark_summary.csv` | 3.816 | `4130283452ef41a665c6ed6ee0d5690b54841be14e295d2c8c602038f066712c` |

![Gambar L4.1 Lintasan Waktu S2, S4, S7](../figures/figL4_1_timeline_dropout_mnar.png)

![Gambar L4.2 Sensitivitas Deduplikasi & Ekonomi](../figures/figL4_2_sensitivity_economics.png)

### Lampiran 5. Dokumentasi Platform Web Interaktif 3D (`SIRKUIT RESISTANSI • VSI-01`)

| Bab Antarmuka Web | Kapabilitas Visual, *Scroll*, dan Rekayasa Interaktif | Hasil Uji Verifikasi Chromium |
| --- | --- | --- |
| 01 • Beranda Hologram 100svh | Tipografi 3D *Hologram Ghost Echo* (`Syne` + *swash* kaligrafi `B`/`T`), panel `.aero-glass` denyut sinyal hidup, 3D miring & sakelar ID/EN + Gelap/Terang | Lulus (0 galat; 0 simbol `//`; 0 *overflow* 390 px) |
| 02 • *Aero Glass 3D Explode* | Panggung *sticky* dengan **3D Explode tersinkronisasi gulir (0–100%)**, gelombang modul hidup, & inspektor detail `01–06` (`tabular-nums`) | **11/11 Paritas Python–JS (0,000000)** |
| 03a • Monitor CRT & Rak VHS 3D | Tabung CRT lengkung 100vh, lencana 5 garis spektrum, 5 kaset VHS 3D miring dengan pita fisik, kode waktu & sakelar monokrom | Lulus (transisi karosel & pemuatan kaset) |
| 03b • Osiloskop *In-CRT* & Audit | Simulator Dua Jalur CUSUM (*Bypass* vs Saring Naif), Osiloskop Bode domain-*z*, & *Sandbox* Audit SHA-256 Pra-SLA 0,75j | Bode −13,98 dB & revisi v2 anti-tutup LULUS |
| 04–05 • Arsip 2027 & Ruang Bukti | Angka raksasa di balik karosel kartu 3D `.aero-glass` bergelombang hidup, batas organik *bioluminescent*, & tabel Monte Carlo | Lulus (seluruh data sintetis, *zero PHI*) |

![Gambar L5.1 Hero Editorial 100svh](../figures/figL5_1_web_hero_crt.png)

![Gambar L5.2 Scroll-Scrubbed 3D Explode & Component Inspector](../figures/figL5_2_web_3d_anatomy.png)

![Gambar L5.3 Curved CRT Monitor & 3D Tilted VHS Deck](../figures/figL5_3_web_decision_lab.png)

![Gambar L5.4 In-CRT Bode Oscilloscope](../figures/figL5_4_web_bode_scope.png)

![Gambar L5.5 Giant Numerals Curved Showcase & Organic Burn Seam](../figures/figL5_5_web_audit_sandbox.png)

---

## PANDUAN PUSH GITHUB (`@Bikzrtss`) & DEPLOY KE VERCEL

1. Buat repositori kosong bernama `sirkuit-resistansi` melalui antarmuka web GitHub: https://github.com/new (jangan centang *Add a README* / *.gitignore* karena seluruh *commit* lokal sudah siap).
2. Jalankan perintah berikut pada terminal PowerShell:
   ```powershell
   cd C:\Users\ASUS\.gemini\antigravity\scratch\sirkuit-resistansi
   git push -u origin main
   ```
3. Buka https://vercel.com/new → pilih **Import Git Repository** → pilih `Bikzrtss/ZERO-DISCREPANCY`.
4. Pastikan pengaturan *Project*: **Framework Preset:** `Other`, **Root Directory:** `./`, **Build Command:** *(kosongkan)*, **Output Directory:** `.` → klik **Deploy** (header keamanan HTTP sudah terkonfigurasi otomatis melalui `vercel.json`).
5. *Catatan kepatuhan lomba:* Sebelum mempublikasikan URL publik di luar penjurian, konfirmasikan kepada panitia JTLM NC 2027 bahwa purwarupa web pendamping tidak dianggap sebagai publikasi awal naskah esai.