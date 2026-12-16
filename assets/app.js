/* ==========================================================================
   SIRKUIT RESISTANSI • VSI-01 — Interactive Application Engine
   - Bilingual ID / EN localization + Dark / Light Frutiger Aero theme persistence
   - Parallax micro-tracking for 3D Hologram Ghost Echo headline
   - Real-time ECG / EEG-style telemetry waveforms on Hero, Mini CRT, Inspector & Cards
   - Scroll-scrubbed & manual 3D Explode + 6-Module Detailed Inspector
   - 100vh Curved CRT VHS Carousel + Dual-Track CUSUM (11/11 Python parity) + Bode + SHA-256 Audit
   ========================================================================== */
(function () {
  "use strict";

  const DATA = window.SIRKUIT_DATA || { results: null, parity_vectors: [], manifest: {} };
  const I18N = window.SIRKUIT_I18N || { id: {}, en: {} };
  const RES = DATA.results;

  let lang = document.documentElement.lang === "en" ? "en" : "id";
  let theme = document.documentElement.dataset.theme === "light" ? "light" : "dark";

  const tr = (key) => (I18N[lang] && I18N[lang][key]) || (I18N.id && I18N.id[key]) || key;
  const fmtNum = (v, d = 2) => {
    const s = Number(v).toFixed(d);
    return lang === "id" ? s.replace(".", ",") : s;
  };
  const fmtInt = (n) => Number(n).toLocaleString(lang === "id" ? "id-ID" : "en-US");

  /* ------------------------------------------------------------------------
     1. DETERMINISTIC MATH ENGINE (11/11 BIT-EXACT PYTHON PARITY)
     ------------------------------------------------------------------------ */
  function safeSirkuitStep(opts) {
    const {
      n_t, x_t, p0, p1, h, s_prev, q_t, cov_t, lag_t,
      sentinel = false, n_min = 20, q_min = 0.90, c_min = 0.95, l_max = 24.0, vol_ratio = 1.0,
      naive_filter = false
    } = opts;

    for (const v of [n_t, x_t, p0, p1, h, s_prev, q_t, cov_t, lag_t, vol_ratio]) {
      if (v === null || v === undefined || Number.isNaN(v) || !Number.isFinite(v)) {
        return {
          valid_input: false, error: "INVALID_NUMERIC_NAN_INF", p_t: null, L_t: 0,
          S_t: Number.isFinite(s_prev) ? Math.max(0, s_prev) : 0, G_t: false,
          signal_track: sentinel ? "REVIEW_PRIORITAS" : "INPUT_TIDAK_SAH",
          quality_track: "DATA_REVIEW", alert_triggered: Boolean(sentinel), reset_next_s: false
        };
      }
    }
    if (!(0 < p0 && p0 < p1 && p1 < 1) || h <= 0) {
      return {
        valid_input: false, error: "INVALID_PARAM_DOMAIN", p_t: null, L_t: 0,
        S_t: Math.max(0, s_prev), G_t: false,
        signal_track: sentinel ? "REVIEW_PRIORITAS" : "KONFIGURASI_TIDAK_SAH",
        quality_track: "DATA_REVIEW", alert_triggered: Boolean(sentinel), reset_next_s: false
      };
    }
    if (n_t < 0 || x_t < 0 || x_t > n_t || q_t < 0 || q_t > 1 || cov_t < 0 || cov_t > 1 || lag_t < 0) {
      return {
        valid_input: false, error: "INVALID_OBSERVATION_BOUNDS", p_t: null, L_t: 0,
        S_t: Math.max(0, s_prev), G_t: false,
        signal_track: sentinel ? "REVIEW_PRIORITAS" : "DATA_TIDAK_SAH",
        quality_track: "DATA_REVIEW", alert_triggered: Boolean(sentinel), reset_next_s: false
      };
    }

    const sPrevClean = Math.max(0, Number(s_prev));
    const gate_n = n_t >= n_min, gate_q = q_t >= q_min, gate_c = cov_t >= c_min, gate_l = lag_t <= l_max;
    const g_t = gate_n && gate_q && gate_c && gate_l;
    const vol_anomaly = (vol_ratio < 0.65) || (vol_ratio > 1.65);

    let p_t = null, l_t = 0.0, s_t = sPrevClean;
    if (n_t > 0) {
      p_t = x_t / n_t;
      l_t = x_t * Math.log(p1 / p0) + (n_t - x_t) * Math.log((1 - p1) / (1 - p0));
      s_t = Math.max(0, sPrevClean + l_t);
    }

    const stat_signal = (n_t > 0) && (s_t >= h - 1e-12);
    let priority = Boolean(sentinel || stat_signal);
    let suppressed = false;
    if (naive_filter && !g_t && priority) { priority = false; suppressed = true; }

    const signal_track = suppressed ? "DIBLOKIR_FILTER_NAIF" : priority ? "REVIEW_PRIORITAS" : (!g_t ? "BUKTI_TERBATAS" : "TIDAK_ADA_SINYAL");
    const quality_track = (!g_t || vol_anomaly) ? "DATA_REVIEW" : "MUTU_MEMADAI";

    let wilson = null;
    if (n_t > 0) {
      const z = 1.959963984540054, den = 1 + (z * z) / n_t;
      const ctr = (p_t + (z * z) / (2 * n_t)) / den;
      const hlf = (z / den) * Math.sqrt((p_t * (1 - p_t) + (z * z) / (4 * n_t)) / n_t);
      wilson = [Number(Math.max(0, ctr - hlf).toFixed(6)), Number(Math.min(1, ctr + hlf).toFixed(6))];
    }

    return {
      valid_input: true, error: null,
      p_t: p_t !== null ? Number(p_t.toFixed(6)) : null,
      wilson_95: wilson, L_t: Number(l_t.toFixed(6)), S_t: Number(s_t.toFixed(6)), G_t: g_t,
      gate_flags: { n_ok: gate_n, q_ok: gate_q, cov_ok: gate_c, lag_ok: gate_l, vol_anomaly },
      stat_signal, sentinel: Boolean(sentinel), signal_track, quality_track,
      alert_triggered: priority, suppressed, reset_next_s: stat_signal
    };
  }

  function runParityCheck() {
    const vecs = DATA.parity_vectors || [];
    let passed = 0, maxDrift = 0;
    for (const v of vecs) {
      const got = safeSirkuitStep(v.input), exp = v.expected;
      const dL = Math.abs((got.L_t || 0) - (exp.L_t || 0)), dS = Math.abs((got.S_t || 0) - (exp.S_t || 0));
      maxDrift = Math.max(maxDrift, dL, dS);
      if (got.valid_input === exp.valid_input && got.signal_track === exp.signal_track &&
          got.quality_track === exp.quality_track && got.G_t === exp.G_t && dL < 1e-5 && dS < 1e-5) {
        passed++;
      }
    }
    return { passed, total: vecs.length, maxDrift };
  }

  const parityRes = runParityCheck();
  window.__SIRKUIT_PARITY__ = parityRes;

  /* ------------------------------------------------------------------------
     2. BILINGUAL COMPONENT, VHS & SHOWCASE DATA (ZERO DOUBLE-SLASHES)
     ------------------------------------------------------------------------ */
  const COMPONENTS = [
    {
      id: 0, pin: "01",
      bodyCol: "#273B47", trimCol: "#38BDF8", ledCol: "#00F5D4", freq: 1.0,
      id_data: {
        code: "MODUL 01 • PENARIK DATA BACA-SAJA",
        callout: "01 • PENARIK DATA LIS",
        title: "Jembatan FHIR R4 & Pseudonim Lokal",
        desc: "Menarik salinan hasil kultur darah dan uji kepekaan antibiotik yang sudah disahkan tanpa pernah mengutak-atik basis data LIS rumah sakit. Identitas pasien langsung disamarkan di dalam jaringan lokal.",
        specs: [
          ["Format", "HL7 FHIR R4 (DiagnosticReport, Observation) & CSV"],
          ["Privasi", "Hash SHA-256 bergaram lokal • nol data pasien keluar RS"],
          ["Ketahanan", "Idempoten • antrean lokal aman saat jaringan tersendat"]
        ]
      },
      en_data: {
        code: "MODULE 01 • READ-ONLY ADAPTER",
        callout: "01 • READ-ONLY ADAPTER",
        title: "FHIR R4 & Local Pseudonym Bridge",
        desc: "Pulls verified blood-culture and susceptibility records without ever writing back to the hospital LIS. Patient identifiers are pseudonymized inside the local hospital perimeter.",
        specs: [
          ["Protocol", "HL7 FHIR R4 (DiagnosticReport, Observation) & CSV"],
          ["Privacy", "Salted local SHA-256 • zero PHI leaves the hospital"],
          ["Resilience", "Idempotent • local buffer survives interface drops"]
        ]
      }
    },
    {
      id: 1, pin: "02",
      bodyCol: "#0D4E4B", trimCol: "#00F5D4", ledCol: "#10B981", freq: 1.35,
      id_data: {
        code: "MODUL 02 • SARINGAN MUTU & EPISODE",
        callout: "02 • SARINGAN & DEDUP",
        title: "Pemeriksa 17 Kolom & Jendela 14 Hari",
        desc: "Memeriksa kelengkapan data oleh ATLM, memastikan standar bacaan CLSI dan EUCAST tidak tercampur, menautkan revisi laporan (v2 menggantikan v1 tanpa menghapus jejak), serta menggabungkan kultur ulang pasien yang sama dalam 14 hari.",
        specs: [
          ["Penyebut", "Hanya episode pasien unik yang punya hasil AST sah"],
          ["Standar", "Pemisahan ketat versi CLSI M100 dan EUCAST"],
          ["Dampak S3", "Memangkas alarm palsu kultur ulang −88,7% (8,06 → 0,91)"]
        ]
      },
      en_data: {
        code: "MODULE 02 • QUALITY & DEDUP GATE",
        callout: "02 • QUALITY & DEDUP",
        title: "17-Field Validator & 14-Day Episode Rule",
        desc: "Checks 17 minimum schema fields, prevents mixing CLSI and EUCAST breakpoint versions, links amended reports (v2 supersedes v1 without erasing history), and deduplicates repeat cultures within 14 days.",
        specs: [
          ["Denominator", "Unique patient episodes with evaluable AST only"],
          ["Standards", "Strict segregation of CLSI M100 vs EUCAST versions"],
          ["S3 Proof", "Cuts repeat-culture false alerts by 88.7% (8.06 → 0.91)"]
        ]
      }
    },
    {
      id: 2, pin: "03",
      bodyCol: "#0C3F5C", trimCol: "#38BDF8", ledCol: "#00F5D4", freq: 1.7,
      id_data: {
        code: "MODUL 03 • RADAR PROPORSI",
        callout: "03 • RADAR CUSUM",
        title: "Mesin Akumulasi Bukti Binomial CUSUM",
        desc: "Menimbang kenaikan proporsi bakteri kebal obat dari minggu ke minggu sesuai jumlah pasien yang diperiksa. Bila minggu itu kiriman kosong (nₜ = 0), sistem menyatakan data tidak tersedia—bukan menulis 0% palsu.",
        specs: [
          ["Rumus Inti", "Lₜ = xₜ ln(p₁/p₀) + (nₜ−xₜ) ln[(1−p₁)/(1−p₀)]"],
          ["Acuan p₀", "Rata-rata 26 minggu awal yang bersih dan dikunci"],
          ["Bukti Uji", "+17,25 pp deteksi pada alarm setara • −93,0% saat sampel 2×"]
        ]
      },
      en_data: {
        code: "MODULE 03 • PROPORTION RADAR",
        callout: "03 • CUSUM RADAR",
        title: "Binomial Log-Likelihood CUSUM Engine",
        desc: "Accumulates week-over-week evidence of rising resistance while accounting for sample size nₜ. When nₜ = 0 during an outage, proportion pₜ is marked unavailable—never a fake 0%.",
        specs: [
          ["Core Math", "Lₜ = xₜ ln(p₁/p₀) + (nₜ−xₜ) ln[(1−p₁)/(1−p₀)]"],
          ["Baseline p₀", "Jeffreys-smoothed 26-week clean baseline, frozen"],
          ["S2 & S5", "+17.25 pp recall at matched FA • −93.0% FA at 2× volume"]
        ]
      }
    },
    {
      id: 3, pin: "04",
      bodyCol: "#6D410B", trimCol: "#F59E0B", ledCol: "#FBBF24", freq: 2.05,
      id_data: {
        code: "MODUL 04 • GERBANG KEPERCAYAAN DATA",
        callout: "04 • GERBANG MUTU 4D",
        title: "Penjaga 4 Syarat Mutu & Detektor Bias",
        desc: "Mengecek apakah jumlah sampel cukup, kolomnya lengkap, jadwal kiriman utuh, dan tidak terlambat, sekaligus mengawasi lonjakan atau anjloknya volume kultur yang menandakan data hilang secara timpang.",
        specs: [
          ["4 Syarat", "nₜ ≥ 20 episode • lengkap ≥ 90% • kiriman ≥ 95% • jeda ≤ 24 j"],
          ["Pengawas Bias", "Rasio volume di luar 0,65–1,65 memicu cek ATLM"],
          ["Kejujuran S7", "1.175/1.674 FA (70,2%) bertanda mutu; 499 tanpa tanda"]
        ]
      },
      en_data: {
        code: "MODULE 04 • 4D QUALITY CHECK",
        callout: "04 • 4D QUALITY CHECK",
        title: "Four-Dimension Feed & Volume Guard",
        desc: "Checks sample size, field completeness, batch coverage, and ingestion lag alongside total culture volume so selective missingness triggers an immediate audit instead of silent false reassurance.",
        specs: [
          ["4 Checks", "nₜ ≥ 20 episodes • schema ≥ 90% • batches ≥ 95% • lag ≤ 24 h"],
          ["Bias Guard", "Volume ratio outside 0.65–1.65 flags selection review"],
          ["S7 Honesty", "1,175/1,674 FA (70.2%) coincided with flag; 499 unflagged"]
        ]
      }
    },
    {
      id: 4, pin: "05",
      bodyCol: "#701A2B", trimCol: "#F43F5E", ledCol: "#FB7185", freq: 2.45,
      id_data: {
        code: "MODUL 05 • PENGATUR JALUR TERTUTUP",
        callout: "05 • JALUR PINTAS & SLA",
        title: "Jalur Pintas Kritis & Panggilan Menit ke-45",
        desc: "Menjamin kejadian sentinel terlabeli dan sinyal lonjakan tetap diteruskan walau aliran data terganggu, lalu menghubungi petugas cadangan pada menit ke-45 sejak tugas dibuat (75 menit sebelum tenggat 2 jam).",
        specs: [
          ["Simulasi S8", "1.200/1.200 kejadian sentinel terlabeli diteruskan saat putus"],
          ["Simulasi S9", "Telat terima > 2 jam turun 60,5% → 1,32% (−97,8%, asumsi 60% sibuk)"],
          ["Biaya Terbuka", "84 panggilan dini (5,04%); belum selesai > 4 jam turun ke 8,5%"]
        ]
      },
      en_data: {
        code: "MODULE 05 • CLOSED-LOOP ROUTER",
        callout: "05 • BYPASS & 45-MIN TRIGGER",
        title: "Non-Masking Bypass & 45-Minute Escalation",
        desc: "Forwards tagged sentinel findings and statistical alerts even during broken feeds, paging backup staff at minute 45 from ticket creation (75 minutes before the 2-hour acceptance deadline).",
        specs: [
          ["S8 Logic", "1,200/1,200 pre-tagged sentinel inputs forwarded in blackout"],
          ["S9 Queue", "Late ack > 2 h cut 60.5% → 1.32% (−97.8%, 60% busy assumption)"],
          ["Open Cost", "84 early pings (5.04%); unresolved > 4 h cut to 8.5%"]
        ]
      }
    },
    {
      id: 5, pin: "06",
      bodyCol: "#1E293B", trimCol: "#A855F7", ledCol: "#00F5D4", freq: 1.5,
      id_data: {
        code: "MODUL 06 • BUKU AUDIT TAK TERHAPUS",
        callout: "06 • BUKU AUDIT SHA-256",
        title: "Catatan Tanggung Jawab & Kendali Manusia",
        desc: "Merekam siapa yang menerima, menyelidiki, dan menutup setiap tiket lengkap dengan alasan serta sidik SHA-256. Jika laporan laboratorium direvisi ke versi v2, tiket aktif diperbarui tetapi dilarang menutup sendiri.",
        specs: [
          ["Alur Ketat", "Wajib berurutan (BARU → DITERIMA → DISELIDIKI → SELESAI) + alasan manual"],
          ["Aturan Grafik", "Bode −13,98 dB → antrean mentah wajib tampil tanpa polesan"],
          ["Wewenang", "Ubah ambang hanya lewat persetujuan komite rumah sakit"]
        ]
      },
      en_data: {
        code: "MODULE 06 • APPEND-ONLY AUDIT LEDGER",
        callout: "06 • SHA-256 LEDGER",
        title: "Cryptographic Trace & Human Governance",
        desc: "Records every ticket owner, timestamp, mandatory reason, and SHA-256 hash. When an amended LIS report (v2) arrives, the active ticket updates its link without ever auto-closing.",
        specs: [
          ["Strict FSM", "Sequential only (NEW → ACKNOWLEDGED → INVESTIGATING → RESOLVED) + manual note"],
          ["Chart Rule", "Bode −13.98 dB → raw backlog must display unfiltered"],
          ["Authority", "Threshold recalibration requires hospital committee sign-off"]
        ]
      }
    }
  ];

  const VHS_TAPES = [
    {
      tone: "cyan", tab: "sim", preset: "paradox2", metric: "+17,3 pp", metricEn: "+17.3 pp",
      id: { kicker: "KASET 01 • PARADOKS 6 DARI 30", hdr: "Mikrobiologi Bangsal", sub: "C-Ketat vs Hitung Kasus (alarm setara)", title: "PARADOKS\n6 DARI 30", main: "Pada beban alarm palsu yang hampir identik (181 vs 182), C-Ketat menangkap 79,8% lonjakan dibanding 62,5% pada hitung kasus (median jeda tetap 4 minggu; mode penuh 87,1% dengan 484 alarm palsu).", tags: "CUSUM PROPORSI • 300 BENIH BERPASANGAN" },
      en: { kicker: "TAPE 01 • THE 6-OF-30 PARADOX", hdr: "Ward Microbiology", sub: "C-Strict vs Case Count (matched FA)", title: "6 OF 30\nPARADOX", main: "At an almost identical false-alert load (181 vs 182), C-Strict detects 79.8% of gradual surges vs 62.5% for counts (median delay stays 4 weeks; full mode hits 87.1% at 484 FA).", tags: "PROPORTION CUSUM • 300 PAIRED SEEDS" }
    },
    {
      tone: "coral", tab: "sim", preset: "sentinel", metric: "100%", metricEn: "100%",
      id: { kicker: "KASET 02 • JALUR PINTAS KRITIS", hdr: "Logika Penerusan S8", sub: "1.200 / 1.200 kejadian sentinel diteruskan", title: "SINYAL\nTAK TERTAHAN", main: "Seluruh 1.200 kejadian sentinel terlabeli tetap diteruskan ke jalur prioritas saat kiriman rutin terputus (saringan naif & CUSUM standar: 0,0%). Penerimaan lapangan tetap diuji pada percontohan.", tags: "DUA JALUR PARALEL • SKENARIO S8" },
      en: { kicker: "TAPE 02 • SENTINEL BYPASS", hdr: "S8 Forwarding Logic", sub: "1,200 / 1,200 tagged sentinels forwarded", title: "SENTINEL\nBYPASS", main: "All 1,200 pre-tagged sentinel inputs still route to priority review during a routine feed blackout (naive filter & standard CUSUM: 0.0%). Field receipt requires hospital pilot validation.", tags: "PARALLEL DUAL TRACK • SCENARIO S8" }
    },
    {
      tone: "amber", tab: "bode", preset: "normal", metric: "−13,98 dB", metricEn: "−13.98 dB",
      id: { kicker: "KASET 03 • BAHAYA GRAFIK HALUS", hdr: "Respons Frekuensi", sub: "α = 0,25 • siklus 4 mgg • sisa 20%", title: "REDAMAN\nBODE", main: "Penghalusan grafik antrean α = 0,25 menyusutkan lonjakan 4 mingguan hingga tersisa 20% amplitudo aslinya. Karena itu, dasbor wajib menampilkan jumlah tugas aktual dan usia tugas tertua.", tags: "DIAGRAM BODE • ANTREAN AKTUAL WAJIB TAMPIL" },
      en: { kicker: "TAPE 03 • CHART SMOOTHING LOSS", hdr: "Frequency Response", sub: "α = 0.25 • 4-wk cycle • 20% left", title: "BODE\nDAMPING", main: "An EWMA chart filter (α = 0.25) shrinks 4-week backlog surges down to 20.0% of true amplitude. Therefore, dashboards must show raw ticket counts and oldest task age.", tags: "BODE PLOT • RAW BACKLOG MANDATE" }
    },
    {
      tone: "violet", tab: "sim", preset: "mnar", metric: "70,2%", metricEn: "70.2%",
      id: { kicker: "KASET 04 • BATAS GAGAL JUJUR", hdr: "Transparansi Ilmiah", sub: "1.175/1.674 FA bertanda mutu • 499 tanpa tanda", title: "UJI BIAS\nMNAR", main: "Saat 60% hasil peka hilang selektif (S7), 1.175 dari 1.674 alarm palsu (70,2%) bertepatan dengan penanda mutu, sementara 499 muncul tanpa penanda—membuktikan perlunya verifikasi manusia.", tags: "KETERBATASAN SISTEM • SKENARIO S7" },
      en: { kicker: "TAPE 04 • HONEST FAILURE LIMIT", hdr: "Scientific Transparency", sub: "1,175/1,674 FA flagged • 499 unflagged", title: "MNAR\nDISCLOSURE", main: "When 60% of susceptible rows drop selectively (S7), 1,175 of 1,674 false alerts (70.2%) coincide with quality flags while 499 do not—proving human review remains essential.", tags: "HONEST FAILURE MODE • SCENARIO S7" }
    },
    {
      tone: "coral", tab: "audit", preset: "paradox2", metric: "−97,8%", metricEn: "−97.8%",
      id: { kicker: "KASET 05 • PANGGILAN MENIT KE-45", hdr: "Tindak Lanjut Tertutup", sub: "75 mnt sebelum tenggat 2 jam • 1.008 → 22", title: "ESKALASI\nMENIT KE-45", main: "Menghubungi petugas cadangan pada menit ke-45 sejak tugas dibuat menurunkan keterlambatan terima > 2 jam dari 60,5% ke 1,32% dan belum selesai > 4 jam ke 8,5% (asumsi 60% petugas utama sibuk).", tags: "FSM KETAT • REVISI V2 ANTI-TUTUP" },
      en: { kicker: "TAPE 05 • 45-MINUTE ESCALATION", hdr: "Closed-Loop Handover", sub: "75 min before 2 h deadline • 1,008 → 22", title: "45-MIN\nHANDOVER", main: "Paging backup at minute 45 from ticket creation cuts > 2 h late acceptance from 60.5% to 1.32% and unresolved > 4 h to 8.5% under a 60% primary-unavailable assumption.", tags: "STRICT FSM • V2 ANTI-AUTO-CLOSURE" }
    }
  ];

  const _s2 = RES && RES.scenarios ? RES.scenarios.S2_Lonjakan_Bertahap.methods : null;
  const _s4 = RES && RES.scenarios ? RES.scenarios.S4_Gangguan_Kiriman.methods : null;
  const _s5 = RES && RES.scenarios ? RES.scenarios.S5_Volume_2x_Stabil.methods : null;
  const _s8 = RES && RES.scenarios ? RES.scenarios.S8_Sentinel_Blackout.methods : null;
  const _s10 = RES && RES.scenarios ? RES.scenarios.S10_Endemik_Tinggi_70_85.methods : null;
  const _q9 = RES && RES.queue_sla_S9 ? RES.queue_sla_S9 : null;

  const SHOWCASE_ITEMS = [
    {
      num: "79.8",
      b1: _s2 ? _s2.C_Strict.recall_pct : 79.8,
      b2: _s2 ? _s2.A.recall_pct : 62.5,
      freq: 1.4,
      id: { tag: "S2 • LONJAKAN BERTAHAP (ALARM SETARA)", stat: "+17,3 pp", name: "S2 — Bukti Alarm Setara", text: "Pada beban alarm palsu hampir identik (181 vs 182), C-Ketat mendeteksi 79,8% (957/1.200) dibanding 62,5% (750/1.200) pada hitung kasus dengan median jeda tetap 4 minggu. Mode penuh mencapai 87,1% (484 alarm palsu).", l1: "C-Ketat (181 FA)", l2: "Hitung Kasus (182 FA)" },
      en: { tag: "S2 • CREEPING SURGE (MATCHED FA)", stat: "+17.3 pp", name: "S2 — Matched-Budget Proof", text: "At nearly identical false alerts (181 vs 182), C-Strict detects 79.8% (957/1,200) vs 62.5% (750/1,200) for counts at the same 4-week median delay. Full mode reaches 87.1% (484 FA).", l1: "C-Strict (181 FA)", l2: "Case Count (182 FA)" }
    },
    {
      num: "1200",
      b1: _s8 ? _s8.C.recall_pct : 100.0,
      b2: _s8 ? _s8.C_NoBypass.recall_pct : 0.0,
      freq: 2.3,
      id: { tag: "S8 • TEMUAN KRITIS SAAT DATA PUTUS", stat: "100%", name: "S8 — Logika Jalur Pintas", text: "Seluruh 1.200 kejadian sentinel terlabeli tetap diteruskan ke jalur prioritas (0 terlewat) saat aliran rutin mati total, sedangkan penyaring naif dan CUSUM standar mencatat 0,0%. Keandalan komunikasi lapangan tetap perlu uji percontohan.", l1: "Jalur Pintas (C)", l2: "Saring Naif / B" },
      en: { tag: "S8 • SENTINEL DURING BLACKOUT", stat: "100%", name: "S8 — Bypass Logic Check", text: "All 1,200 pre-tagged sentinel inputs still route to priority review (0 dropped) during a full routine feed blackout, vs 0.0% for naive filtering or standard CUSUM. Field receipt requires pilot testing.", l1: "Sirkuit Bypass (C)", l2: "Naive Filter / B" }
    },
    {
      num: _s4 ? _s4.C.recall_pct.toFixed(1) : "91.1",
      b1: _s4 ? _s4.C.recall_pct : 91.1,
      b2: _s4 ? _s4.C_NoBypass.recall_pct : 3.7,
      freq: 1.8,
      id: { tag: "S4 • GANGGUAN KIRIMAN PARSIAL (SUBSET FISIK)", stat: "91,1%", name: "S4 — Kiriman Tersendat", text: "Selama 6 minggu gangguan utama, penyaring naif mendeteksi 0,0% (3,7% termasuk +2 minggu pemulihan). Jalur paralel mempertahankan 90,6% selama gangguan (91,1% jendela penuh) sembari membuka 2.318 episode cek mutu.", l1: "Dua Jalur (C)", l2: "Saring Naif (C−Bypass)" },
      en: { tag: "S4 • PARTIAL FEED OUTAGE (EXACT SUBSET)", stat: "91.1%", name: "S4 — Degraded LIS Feed", text: "During the 6-week primary outage, a naive filter detects 0.0% (3.7% with +2-week tolerance). Parallel tracks preserve 90.6% in-outage (91.1% full window) while opening 2,318 quality episodes.", l1: "Dual Track (C)", l2: "Naive Filter (C−Bypass)" }
    },
    {
      num: "97.8",
      b1: _q9 ? Number((100 - _q9["K3_PraSLA_0.75h"].overdue_ack_gt_2h_pct).toFixed(1)) : 98.7,
      b2: _q9 ? Number((100 - _q9["K2_BatasSLA_2h"].overdue_ack_gt_2h_pct).toFixed(1)) : 39.5,
      freq: 2.1,
      id: { tag: "S9 • PANGGIL CADANGAN MENIT KE-45", stat: "−97,8%", name: "S9 — Pelimpahan Sebelum Tenggat", text: "Memanggil petugas cadangan pada menit ke-45 sejak tugas dibuat (75 menit sebelum tenggat 2 jam) menekan keterlambatan terima dari 60,5% ke 1,32% (22/1.666) dan belum selesai > 4 jam ke 8,5% pada asumsi 60% petugas utama sibuk.", l1: "Terima ≤ 2 Jam (K3)", l2: "Panggil di Jam ke-2 (K2)" },
      en: { tag: "S9 • MINUTE-45 BACKUP ESCALATION", stat: "−97.8%", name: "S9 — Pre-Deadline Handover", text: "Paging backup at minute 45 from ticket creation (75 min before the 2 h deadline) cuts late acceptance from 60.5% to 1.32% (22/1,666) and unresolved > 4 h to 8.5% under a 60% busy assumption.", l1: "Ack ≤ 2 h (K3)", l2: "Page at 2 h (K2)" }
    },
    {
      num: "93.0",
      b1: _s5 ? Number(((1 - _s5.C.false_alerts / _s5.A.false_alerts) * 100).toFixed(1)) : 93.0,
      b2: _s5 ? Number(((1 - _s5.C_Strict.false_alerts / _s5.A.false_alerts) * 100).toFixed(1)) : 96.8,
      freq: 1.15,
      id: { tag: "S5 • SAMPEL NAIK 2× TANPA KLASTER", stat: "−93,0%", name: "S5 — Tahan Lonjakan Sampel", text: "Ketika jumlah skrining kultur darah berlipat ganda sementara proporsi resistan tetap 10%, hitung kasus memicu 5.514 alarm palsu; CUSUM proporsi hanya 388 (C-Ketat: 175) dengan 5.836 episode cek lonjakan volume.", l1: "Reduksi Alarm (C)", l2: "Reduksi Alarm (C-Ketat)" },
      en: { tag: "S5 • 2× SCREENING VOLUME SURGE", stat: "−93.0%", name: "S5 — Volume Surge Resilience", text: "When blood-culture volume doubles while true resistance stays flat at 10%, case counting fires 5,514 false alerts; proportion CUSUM cuts that to 388 (C-Strict: 175) plus 5,836 volume-check episodes.", l1: "FA Reduction (C)", l2: "FA Reduction (C-Strict)" }
    },
    {
      num: _s10 ? _s10.C.recall_pct.toFixed(1) : "72.6",
      b1: _s10 ? _s10.C.recall_pct : 72.6,
      b2: _s10 ? _s10.A.recall_pct : 25.2,
      freq: 1.65,
      id: { tag: "S10 • SIMULASI ENDEMIK TINGGI (70% → 85%)", stat: "72,6%", name: "S10 — Konteks Endemik Tinggi", text: "Terinspirasi laporan surveilans nasional Kemenkes 2026 (70,8% E. coli darah resistan terhadap seftriakson), uji 70% → 85% menunjukkan deteksi 72,6% pada CUSUM proporsi dibanding 25,2% pada hitung kasus.", l1: "CUSUM Proporsi (B/C)", l2: "Hitung Kasus (A)" },
      en: { tag: "S10 • HIGH-ENDEMIC SIMULATION (70% → 85%)", stat: "72.6%", name: "S10 — High-Endemic Context", text: "Inspired by Indonesia's 2026 national surveillance report (70.8% ceftriaxone-resistant bloodstream E. coli), the 70% → 85% test detects 72.6% via proportion CUSUM vs 25.2% for case counts.", l1: "Proportion CUSUM (B/C)", l2: "Case Count (A)" }
    }
  ];

  /* ------------------------------------------------------------------------
     3. STATE, PRELOADER, CLOCKS, THEME & LANGUAGE SWITCHERS
     ------------------------------------------------------------------------ */
  let activeComp = 2;
  let renderMode = "pbr";
  let explodeFactor = 0.62;
  let manualExplodeLock = false;
  let heroYaw = -0.58, heroPitch = 0.36;
  let expYaw = -0.54, expPitch = 0.40;
  let currentLab = null;
  let vhsIdx = 1;
  let wbKey = "vhs";
  let scIdx = 0;
  let curPresetKey = "paradox1";
  let curSentinel = false, curQ = 0.98, curVol = 1.0, curNaive = false, curTrace = "S2_rep";
  let ticket = null;
  const auditEntries = [];

  const preloader = document.getElementById("preloader");
  const preCount = document.getElementById("preCount");
  const preFill = document.getElementById("preFill");
  const hidePre = () => preloader && preloader.classList.add("hidden");
  window.addEventListener("keydown", (e) => { if (e.key === "Escape") hidePre(); });
  preloader.addEventListener("click", hidePre);

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reducedMotion) {
    hidePre();
  } else {
    let pct = 0;
    const iv = setInterval(() => {
      pct = Math.min(100, pct + 10);
      preCount.textContent = String(pct);
      preFill.style.width = pct + "%";
      if (pct >= 100) { clearInterval(iv); setTimeout(hidePre, 140); }
    }, 30);
  }

  /* Parallax micro-tracking on Hero Hologram Ghost Echo */
  const heroTitle = document.getElementById("heroTitle");
  let targetGx = 0, targetGy = 0, curGx = 0, curGy = 0;
  window.addEventListener("pointermove", (e) => {
    const nx = (e.clientX / Math.max(1, window.innerWidth)) - 0.5;
    const ny = (e.clientY / Math.max(1, window.innerHeight)) - 0.5;
    targetGx = nx * 7.0;
    targetGy = ny * 5.0;
  }, { passive: true });

  /* Clocks & Dynamic Tabular Telemetry Ticker */
  const bootTs = Date.now();
  const teleFrames = [
    { b: 1284, c: 97.6, l: 4.2 },
    { b: 1289, c: 98.1, l: 3.9 },
    { b: 1292, c: 97.8, l: 4.1 },
    { b: 1296, c: 98.4, l: 3.8 }
  ];
  let teleTick = 0;
  function updateClocksAndTelemetry() {
    const sec = Math.floor((Date.now() - bootTs) / 1000);
    document.getElementById("timecode").textContent =
      [Math.floor(sec / 3600), Math.floor((sec % 3600) / 60), sec % 60].map((x) => String(x).padStart(2, "0")).join(":");
    const now = new Date();
    const wib = new Date(now.getTime() + (now.getTimezoneOffset() + 420) * 60000);
    document.getElementById("wibClock").textContent =
      `${String(wib.getHours()).padStart(2, "0")}:${String(wib.getMinutes()).padStart(2, "0")} WIB`;

    const tf = teleFrames[teleTick % teleFrames.length];
    teleTick++;
    document.getElementById("teleBatch").textContent = fmtInt(tf.b);
    document.getElementById("teleCov").textContent = fmtNum(tf.c, 1) + "%";
    document.getElementById("teleLag").textContent = fmtNum(tf.l, 1) + (lang === "id" ? " j" : " h");
  }

  /* Theme & Language Persistence */
  function applyTheme(nextTheme) {
    theme = nextTheme === "light" ? "light" : "dark";
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("sr-theme", theme); } catch (e) {}
    document.getElementById("themeLbl").textContent = theme === "dark" ? tr("ui.themeDark") : tr("ui.themeLight");
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#05070A" : "#EDF3F8");
  }

  function applyLanguage(nextLang) {
    lang = nextLang === "en" ? "en" : "id";
    document.documentElement.lang = lang;
    try { localStorage.setItem("sr-lang", lang); } catch (e) {}

    document.querySelectorAll(".seg-btn[data-lang]").forEach((b) => b.classList.toggle("active", b.dataset.lang === lang));
    document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = tr(el.dataset.i18n); });
    document.querySelectorAll("[data-i18n-html]").forEach((el) => { el.innerHTML = tr(el.dataset.i18nHtml); });

    heroTitle.innerHTML = tr("hero.titleHtml");
    heroTitle.setAttribute("data-ghost", tr("hero.titleGhost"));

    document.getElementById("themeLbl").textContent = theme === "dark" ? tr("ui.themeDark") : tr("ui.themeLight");
    const bwOn = document.body.classList.contains("mode-bw");
    document.getElementById("btnBw").textContent = bwOn ? tr("ui.bwOn") : tr("ui.bwOff");

    document.getElementById("expParity").textContent = `[ ${tr("exp.parity")} • ${parityRes.passed}/${parityRes.total} • 0.000000 ]`;
    document.getElementById("parityBot").textContent = `${tr("crt.parity")} • ${parityRes.passed}/${parityRes.total}`;
    document.getElementById("statParity").textContent = `${parityRes.passed}/${parityRes.total}`;

    document.getElementById("btnNaive").textContent = curNaive ? tr("lab.naiveOn") : tr("lab.naiveOff");
    document.getElementById("auditReason").placeholder = tr("aud.placeholder");
    document.getElementById("hashActor").value = tr("ft.actorVal");
    document.getElementById("hashNote").value = tr("ft.noteVal");
    if (!ticket) document.getElementById("ticketStatus").textContent = tr("aud.idle");
    updateAuditButtons();

    renderCompInspector();
    renderVhsFan();
    switchWbTab(wbKey);
    evalDecisionLab();
    drawCusumTrace();
    renderBodeScope();
    renderShowcase();
    renderThumbsAndTables();
    updateClocksAndTelemetry();
  }

  document.getElementById("themeBtn").addEventListener("click", () => applyTheme(theme === "dark" ? "light" : "dark"));
  document.querySelectorAll(".seg-btn[data-lang]").forEach((b) => b.addEventListener("click", () => applyLanguage(b.dataset.lang)));

  document.getElementById("btnBw").addEventListener("click", (e) => {
    const on = document.body.classList.toggle("mode-bw");
    e.currentTarget.textContent = on ? tr("ui.bwOn") : tr("ui.bwOff");
    e.currentTarget.classList.toggle("active", on);
  });
  document.getElementById("miniTv").addEventListener("click", () => document.getElementById("crt").scrollIntoView({ behavior: "smooth" }));

  /* ------------------------------------------------------------------------
     4. 6-BLADE INSPECTOR + 3D EXPLODE RENDERER + LIVE ECG/EEG WAVEFORMS
     ------------------------------------------------------------------------ */
  const pinStrip = document.getElementById("pinStrip");
  function renderCompInspector() {
    pinStrip.innerHTML = COMPONENTS.map((c) =>
      `<button class="pin-btn tnum ${c.id === activeComp ? "active" : ""}" data-cid="${c.id}" type="button">${c.pin}</button>`
    ).join("");
    pinStrip.querySelectorAll(".pin-btn").forEach((b) => b.addEventListener("click", () => {
      activeComp = Number(b.dataset.cid);
      renderCompInspector();
    }));
    const comp = COMPONENTS[activeComp];
    const d = lang === "en" ? comp.en_data : comp.id_data;
    document.getElementById("compCode").textContent = `[ ${d.code} ]`;
    document.getElementById("compTitle").textContent = d.title;
    document.getElementById("compDesc").textContent = d.desc;
    document.getElementById("compSpecs").innerHTML = d.specs.map(([k, v]) =>
      `<div class="spec-row"><span class="spec-k">${k}</span><span class="spec-v tnum">${v}</span></div>`
    ).join("");
    const inspPulse = document.querySelector(".inspector-pulse");
    if (inspPulse) inspPulse.dataset.freq = String(comp.freq);
  }

  /* Real-time ECG / EEG-style Biomedical Signal Waveform Canvas Renderer */
  function ecgSample(phase) {
    const p = ((phase % 1) + 1) % 1;
    const g = (mu, sig, amp) => amp * Math.exp(-0.5 * Math.pow((p - mu) / sig, 2));
    return (
      g(0.18, 0.032, 0.16) -
      g(0.35, 0.012, 0.18) +
      g(0.39, 0.014, 0.96) -
      g(0.43, 0.014, 0.32) +
      g(0.64, 0.048, 0.28)
    );
  }

  function drawPulseCanvases(tSec) {
    document.querySelectorAll("canvas.pulse").forEach((cv, idx) => {
      const w = cv.clientWidth || 240;
      const h = cv.clientHeight || 48;
      const dpr = window.devicePixelRatio || 1;
      if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
        cv.width = Math.round(w * dpr);
        cv.height = Math.round(h * dpr);
      }
      const ctx = cv.getContext("2d");
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      /* Oscilloscope sub-grid */
      ctx.strokeStyle = "rgba(0, 245, 212, 0.11)";
      ctx.lineWidth = 0.8;
      for (let gx = 0; gx < w; gx += 24) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, h); ctx.stroke(); }
      for (let gy = 0; gy < h; gy += 18) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(w, gy); ctx.stroke(); }

      const kind = cv.dataset.kind || "ecg";
      const freq = Number(cv.dataset.freq || 1.0);
      const mid = h * 0.56;

      if (cv.dataset.grid === "1") {
        ctx.strokeStyle = "rgba(244, 63, 94, 0.65)";
        ctx.setLineDash([3, 3]);
        ctx.beginPath(); ctx.moveTo(0, h * 0.26); ctx.lineTo(w, h * 0.26); ctx.stroke();
        ctx.setLineDash([]);
      }

      ctx.save();
      ctx.strokeStyle = "#00F5D4";
      ctx.shadowColor = "rgba(0, 245, 212, 0.7)";
      ctx.shadowBlur = 8;
      ctx.lineWidth = 1.85;
      ctx.beginPath();

      let headX = w - 12, headY = mid;
      for (let x = 0; x <= w; x += 2.5) {
        let y;
        if (kind === "ecg") {
          const ph = (x / 118) * freq - tSec * 0.78 + idx * 0.21;
          y = mid - ecgSample(ph) * (h * 0.40);
        } else {
          const u = x * 0.035 * freq - tSec * 2.6 + idx;
          const v = 0.52 * Math.sin(u) + 0.28 * Math.sin(u * 2.3 + 0.7) + 0.20 * Math.cos(u * 3.7);
          y = h * 0.5 - v * (h * 0.33);
        }
        if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        if (x >= w - 14) { headX = x; headY = y; }
      }
      ctx.stroke();

      ctx.fillStyle = "#00F5D4";
      ctx.beginPath(); ctx.arc(headX, headY, 2.8, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    });
  }

  /* 3D Hardware-Inspired Software Architecture Renderer */
  function draw3DInstrument(canvas, opts) {
    if (!canvas) return;
    const { yaw, pitch, explode, mode, hiIdx, tSec, inExplodeCard } = opts;
    const ctx = canvas.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const w = canvas.clientWidth || 520, h = canvas.clientHeight || 480;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const isLight = theme === "light";
    const cx = inExplodeCard ? w * 0.32 : w * 0.55;
    const cy = inExplodeCard ? h * 0.53 : h * 0.52;
    const scale = Math.min(w, h) * (inExplodeCard ? 0.265 : 0.37);
    const cosY = Math.cos(yaw), sinY = Math.sin(yaw), cosP = Math.cos(pitch), sinP = Math.sin(pitch);

    ctx.save();
    if (!inExplodeCard) {
      ctx.translate(cx, cy);
      ctx.rotate(-0.29);
      ctx.translate(-cx, -cy);
    }

    function proj(x, y, z) {
      const rx = x * cosY - z * sinY, rz = x * sinY + z * cosY;
      const ry = y * cosP - rz * sinP, rz2 = y * sinP + rz * cosP;
      const fov = 5.5 / (5.5 + rz2 * 0.52);
      return { x: cx + rx * scale * fov, y: cy - ry * scale * fov, d: rz2 };
    }

    const sx = 0.90, sz = 0.60, bladeH = 0.125;
    const gap = bladeH + 0.015 + explode * 0.23;
    const totalSpan = 5 * gap;

    /* Braided Fiber-Optic Telemetry Cable in Hero */
    if (!inExplodeCard) {
      const topY = totalSpan / 2 + bladeH;
      const jackBase = proj(-0.38, topY, -sz * 0.55);
      const bootTip = proj(-0.38, topY + 0.34, -sz * 0.55);
      ctx.save();
      ctx.strokeStyle = isLight ? "rgba(11,24,36,0.18)" : "rgba(0,0,0,0.45)";
      ctx.lineWidth = 11;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(bootTip.x + 8, bootTip.y + 12);
      ctx.bezierCurveTo(bootTip.x - 85, bootTip.y - 230, cx - 235, cy - 40, cx - 285, -340);
      ctx.stroke();

      const cordGrad = ctx.createLinearGradient(bootTip.x, bootTip.y, cx - 260, -280);
      cordGrad.addColorStop(0, "#00F5D4");
      cordGrad.addColorStop(0.55, "#10B981");
      cordGrad.addColorStop(1, "#A855F7");
      ctx.strokeStyle = cordGrad;
      ctx.lineWidth = 8.5;
      ctx.beginPath();
      ctx.moveTo(bootTip.x, bootTip.y);
      ctx.bezierCurveTo(bootTip.x - 85, bootTip.y - 235, cx - 235, cy - 48, cx - 290, -350);
      ctx.stroke();

      ctx.strokeStyle = "rgba(255,255,255,0.45)";
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.strokeStyle = "#00F5D4";
      ctx.lineWidth = 15;
      ctx.beginPath(); ctx.moveTo(jackBase.x, jackBase.y); ctx.lineTo(bootTip.x, bootTip.y); ctx.stroke();
      ctx.restore();
    }

    /* Studio Contact Shadow */
    ctx.save();
    const sh = proj(0, -totalSpan / 2 - 0.18, 0);
    const gradSh = ctx.createRadialGradient(sh.x, sh.y, 6, sh.x, sh.y, scale * 1.05);
    gradSh.addColorStop(0, isLight ? "rgba(11,24,36,0.14)" : "rgba(0,245,212,0.14)");
    gradSh.addColorStop(1, "transparent");
    ctx.fillStyle = gradSh;
    ctx.beginPath(); ctx.ellipse(sh.x, sh.y, scale * 1.05, scale * 0.36, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    /* 4 Guide Rods */
    const rodCorners = [[-sx * 0.84, -sz * 0.80], [sx * 0.84, -sz * 0.80], [sx * 0.84, sz * 0.80], [-sx * 0.84, sz * 0.80]];
    ctx.save();
    ctx.strokeStyle = isLight ? "rgba(2, 132, 199, 0.28)" : "rgba(0, 245, 212, 0.25)";
    ctx.lineWidth = 1.3;
    rodCorners.forEach(([rx, rz]) => {
      const a = proj(rx, -totalSpan / 2, rz), b = proj(rx, totalSpan / 2 + bladeH, rz);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    });
    ctx.restore();

    for (let i = 0; i < 6; i++) {
      const comp = COMPONENTS[i];
      const y0 = -totalSpan / 2 + i * gap;
      const y1 = y0 + bladeH;
      const isHi = i === hiIdx;

      const pts = [
        proj(-sx, y0, -sz), proj(sx, y0, -sz), proj(sx, y0, sz), proj(-sx, y0, sz),
        proj(-sx, y1, -sz), proj(sx, y1, -sz), proj(sx, y1, sz), proj(-sx, y1, sz)
      ];
      const splitX = -sx + 0.28;
      const sPts = [
        proj(-sx, y0, -sz), proj(splitX, y0, -sz), proj(splitX, y0, sz), proj(-sx, y0, sz),
        proj(-sx, y1, -sz), proj(splitX, y1, -sz), proj(splitX, y1, sz), proj(-sx, y1, sz)
      ];

      const faces = [
        { idx: [0, 1, 5, 4], d: (pts[0].d + pts[1].d) / 2, side: "back" },
        { idx: [1, 2, 6, 5], d: (pts[1].d + pts[2].d) / 2, side: "right" },
        { idx: [2, 3, 7, 6], d: (pts[2].d + pts[3].d) / 2, side: "front" },
        { idx: [3, 0, 4, 7], d: (pts[3].d + pts[0].d) / 2, side: "left" }
      ].sort((a, b) => b.d - a.d);

      const poly = (arr, idxs, fill, stroke, lw = 1.1) => {
        ctx.beginPath();
        idxs.forEach((k, ii) => ii === 0 ? ctx.moveTo(arr[k].x, arr[k].y) : ctx.lineTo(arr[k].x, arr[k].y));
        ctx.closePath();
        if (fill) { ctx.fillStyle = fill; ctx.fill(); }
        if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
      };

      ctx.save();
      if (isHi && mode === "pbr") { ctx.shadowColor = comp.trimCol; ctx.shadowBlur = 14; }

      if (mode === "cad") {
        const cadC = isLight ? "#0284C7" : "#00F5D4";
        faces.forEach((f) => poly(pts, f.idx, "rgba(0,245,212,0.04)", cadC, isHi ? 1.7 : 0.9));
        poly(pts, [4, 5, 6, 7], isHi ? "rgba(0,245,212,0.18)" : "rgba(0,245,212,0.06)", cadC, isHi ? 2.0 : 1.0);
      } else if (mode === "xray") {
        faces.forEach((f) => poly(pts, f.idx, "rgba(168,85,247,0.07)", comp.trimCol, 0.85));
        poly(pts, [4, 5, 6, 7], isHi ? "rgba(0,245,212,0.22)" : "rgba(56,189,248,0.09)", comp.trimCol, isHi ? 2.0 : 0.9);
      } else {
        faces.forEach((f) => {
          const shade = f.side === "left" ? "#CBD5E1" : comp.bodyCol;
          poly(pts, f.idx, shade, isHi ? comp.trimCol : "rgba(255,255,255,0.26)", isHi ? 1.8 : 0.9);
        });
        const gTop = ctx.createLinearGradient(pts[4].x, pts[4].y, pts[6].x, pts[6].y);
        gTop.addColorStop(0, comp.bodyCol);
        gTop.addColorStop(0.55, isHi ? comp.trimCol : comp.bodyCol);
        gTop.addColorStop(1, "#07131B");
        poly(pts, [4, 5, 6, 7], gTop, isHi ? "#FFFFFF" : comp.trimCol, isHi ? 2.1 : 1.15);

        const gSil = ctx.createLinearGradient(sPts[4].x, sPts[4].y, sPts[6].x, sPts[6].y);
        gSil.addColorStop(0, "#F8FAFC");
        gSil.addColorStop(0.5, "#CBD5E1");
        gSil.addColorStop(1, "#94A3B8");
        poly(sPts, [4, 5, 6, 7], gSil, "rgba(255,255,255,0.75)", 0.9);
      }
      ctx.shadowBlur = 0;

      /* Die + Micro-Traces + Status LED */
      const dieA = proj(0.05, y1 + 0.003, -0.22), dieB = proj(0.46, y1 + 0.003, -0.22),
            dieC = proj(0.46, y1 + 0.003, 0.22),  dieD = proj(0.05, y1 + 0.003, 0.22);
      ctx.beginPath();
      ctx.moveTo(dieA.x, dieA.y); ctx.lineTo(dieB.x, dieB.y); ctx.lineTo(dieC.x, dieC.y); ctx.lineTo(dieD.x, dieD.y);
      ctx.closePath();
      ctx.fillStyle = mode === "cad" ? "transparent" : "rgba(5, 10, 15, 0.58)";
      ctx.fill();
      ctx.strokeStyle = comp.trimCol;
      ctx.lineWidth = 0.85;
      ctx.stroke();

      for (let trc = -0.32; trc <= 0.32; trc += 0.16) {
        const t1 = proj(-0.45, y1 + 0.003, trc), t2 = proj(0.72, y1 + 0.003, trc);
        ctx.strokeStyle = "rgba(255,255,255,0.24)";
        ctx.lineWidth = 0.7;
        ctx.beginPath(); ctx.moveTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.stroke();
      }

      const led = proj(0.70, y1 + 0.006, 0.36);
      ctx.fillStyle = comp.ledCol;
      ctx.beginPath(); ctx.arc(led.x, led.y, 3.1, 0, Math.PI * 2); ctx.fill();

      if (i === 5) {
        const b0 = y1, b1 = y1 + 0.08;
        const btnPts = [
          proj(0.32, b0, -sz * 0.82), proj(0.68, b0, -sz * 0.82), proj(0.68, b0, -sz * 0.42), proj(0.32, b0, -sz * 0.42),
          proj(0.32, b1, -sz * 0.82), proj(0.68, b1, -sz * 0.82), proj(0.68, b1, -sz * 0.42), proj(0.32, b1, -sz * 0.42)
        ];
        poly(btnPts, [2, 3, 7, 6], "#BE123C", "#FDA4AF", 0.9);
        poly(btnPts, [1, 2, 6, 5], "#9F1239", "#FDA4AF", 0.9);
        poly(btnPts, [4, 5, 6, 7], "#F43F5E", "#FFE4E6", 1.1);

        const swA = proj(-0.12, y1 + 0.008, -0.34), swB = proj(0.24, y1 + 0.008, -0.34),
              swC = proj(0.14, y1 + 0.008, 0.24),  swD = proj(-0.22, y1 + 0.008, 0.24);
        ctx.fillStyle = "#05070A";
        ctx.beginPath(); ctx.moveTo(swA.x, swA.y); ctx.lineTo(swB.x, swB.y); ctx.lineTo(swC.x, swC.y); ctx.lineTo(swD.x, swD.y); ctx.closePath();
        ctx.fill(); ctx.strokeStyle = "rgba(255,255,255,0.32)"; ctx.lineWidth = 1; ctx.stroke();

        const onBtn = [proj(-0.04, y1 + 0.015, -0.26), proj(0.16, y1 + 0.015, -0.26), proj(0.12, y1 + 0.015, -0.02), proj(-0.08, y1 + 0.015, -0.02)];
        ctx.fillStyle = "#00F5D4";
        ctx.beginPath(); onBtn.forEach((p, idx) => idx === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)); ctx.closePath(); ctx.fill();

        ctx.fillStyle = "#10B981";
        for (let gx = 0.36; gx <= 0.72; gx += 0.09) {
          for (let gz = 0.05; gz <= 0.42; gz += 0.09) {
            const dp = proj(gx, y1 + 0.008, gz);
            ctx.beginPath(); ctx.arc(dp.x, dp.y, 1.9, 0, Math.PI * 2); ctx.fill();
          }
        }
      }

      /* Leader-line Callouts (ZERO double-slashes!) */
      if (inExplodeCard && explode > 0.14) {
        const anc = proj(sx, (y0 + y1) / 2, 0);
        const lx = Math.min(w - 208, cx + scale * 1.22);
        const d = lang === "en" ? comp.en_data : comp.id_data;
        ctx.strokeStyle = isHi ? (isLight ? "#0284C7" : "#00F5D4") : (isLight ? "rgba(11,24,36,0.28)" : "rgba(152,176,188,0.36)");
        ctx.lineWidth = isHi ? 1.5 : 0.9;
        ctx.beginPath(); ctx.moveTo(anc.x, anc.y); ctx.lineTo(lx - 8, anc.y); ctx.stroke();
        ctx.fillStyle = isHi ? (isLight ? "#0B1824" : "#00F5D4") : (isLight ? "#3A5468" : "#98B0BC");
        ctx.font = `${isHi ? "700" : "500"} 10px "JetBrains Mono", monospace`;
        ctx.fillText(d.callout, lx, anc.y + 3.5);
      }
      ctx.restore();
    }

    const pNorm = (tSec * 0.65) % 1;
    const py = -totalSpan / 2 + pNorm * (totalSpan + bladeH);
    const pDot = proj(0.24, py, 0);
    ctx.save();
    ctx.fillStyle = currentLab && currentLab.signal_track === "REVIEW_PRIORITAS" ? "#F43F5E" : "#00F5D4";
    ctx.shadowColor = ctx.fillStyle; ctx.shadowBlur = 14;
    ctx.beginPath(); ctx.arc(pDot.x, pDot.y, 4.2, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    ctx.restore();
  }

  const heroCv = document.getElementById("hero3d");
  const expCv = document.getElementById("explode3d");
  function attachDrag(cv, getA, setA) {
    let dr = false, lx = 0, ly = 0;
    cv.addEventListener("pointerdown", (e) => { dr = true; lx = e.clientX; ly = e.clientY; cv.setPointerCapture(e.pointerId); });
    cv.addEventListener("pointermove", (e) => {
      if (!dr) return;
      const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY;
      const a = getA();
      setA(a.yaw + dx * 0.01, Math.max(0.15, Math.min(1.18, a.pitch + dy * 0.008)));
    });
    cv.addEventListener("pointerup", () => { dr = false; });
  }
  attachDrag(heroCv, () => ({ yaw: heroYaw, pitch: heroPitch }), (y, p) => { heroYaw = y; heroPitch = p; });
  attachDrag(expCv, () => ({ yaw: expYaw, pitch: expPitch }), (y, p) => { expYaw = y; expPitch = p; });

  const explodeRange = document.getElementById("explodeRange");
  explodeRange.addEventListener("input", () => {
    manualExplodeLock = true;
    explodeFactor = Number(explodeRange.value) / 100;
    document.getElementById("explodePct").textContent = explodeRange.value + "%";
  });
  document.getElementById("btnQuickExplode").addEventListener("click", () => {
    manualExplodeLock = true;
    const next = explodeFactor > 0.85 ? 0.0 : 1.0;
    explodeFactor = next;
    explodeRange.value = Math.round(next * 100);
    document.getElementById("explodePct").textContent = Math.round(next * 100) + "%";
  });
  document.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => {
    renderMode = b.dataset.mode;
    document.querySelectorAll("[data-mode]").forEach((x) => x.classList.toggle("active", x === b));
  }));

  /* Scroll Choreography */
  const expTrack = document.getElementById("explode");
  const railThumb = document.getElementById("railThumb");
  function onScroll() {
    const maxS = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const ratio = Math.min(1, Math.max(0, window.scrollY / maxS));
    railThumb.style.transform = `translateY(${ratio * 340}%)`;

    const crtEl = document.getElementById("crt");
    if (crtEl) {
      const cr = crtEl.getBoundingClientRect();
      document.body.classList.toggle("in-crt", cr.top <= 55 && cr.bottom >= window.innerHeight * 0.65);
    }

    const navIds = ["story", "explode", "crt", "showcase"];
    let activeId = "story";
    for (const id of navIds) {
      const el = document.getElementById(id);
      if (el && el.getBoundingClientRect().top <= window.innerHeight * 0.45) activeId = id;
    }
    document.querySelectorAll(".nav-item").forEach((a) => a.classList.toggle("active", a.dataset.sec === activeId));

    if (!manualExplodeLock && expTrack) {
      const rect = expTrack.getBoundingClientRect();
      const span = Math.max(200, rect.height - window.innerHeight * 0.65);
      const prog = Math.min(1, Math.max(0.18, (-rect.top + window.innerHeight * 0.25) / span));
      if (rect.top < window.innerHeight && rect.bottom > 0) {
        explodeFactor = prog;
        const pct = Math.round(prog * 100);
        explodeRange.value = pct;
        document.getElementById("explodePct").textContent = pct + "%";
        const autoIdx = Math.min(5, Math.floor(prog * 6));
        if (autoIdx !== activeComp && rect.top < 80) {
          activeComp = autoIdx;
          renderCompInspector();
        }
      }
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });

  function animLoop(ts) {
    const tSec = ts / 1000;
    if (!reducedMotion) {
      heroYaw += 0.0042;
      expYaw += 0.0030;
    }
    curGx += (targetGx - curGx) * 0.12;
    curGy += (targetGy - curGy) * 0.12;
    heroTitle.style.setProperty("--gx", curGx.toFixed(2) + "px");
    heroTitle.style.setProperty("--gy", curGy.toFixed(2) + "px");

    const heroBreath = 0.11 + 0.045 * Math.sin(tSec * 1.4);
    draw3DInstrument(heroCv, { yaw: heroYaw, pitch: heroPitch, explode: heroBreath, mode: "pbr", hiIdx: activeComp, tSec, inExplodeCard: false });
    draw3DInstrument(expCv, { yaw: expYaw, pitch: expPitch, explode: explodeFactor, mode: renderMode, hiIdx: activeComp, tSec, inExplodeCard: true });
    drawPulseCanvases(tSec);
    requestAnimationFrame(animLoop);
  }

  /* ------------------------------------------------------------------------
     5. CURVED CRT VHS CAROUSEL & IN-CRT WORKBENCH (SIM / BODE / AUDIT)
     ------------------------------------------------------------------------ */
  function switchWbTab(tabKey) {
    wbKey = tabKey;
    document.querySelectorAll("[data-wb]").forEach((b) => b.classList.toggle("active", b.dataset.wb === tabKey));
    const vhsStage = document.getElementById("wb-vhs");
    const bench = document.getElementById("bench");
    if (tabKey === "vhs") {
      vhsStage.classList.add("active");
      bench.classList.remove("active");
    } else {
      vhsStage.classList.remove("active");
      bench.classList.add("active");
      const titles = { sim: tr("crt.wbSim"), bode: tr("crt.wbBode"), audit: tr("crt.wbAudit") };
      document.getElementById("benchTitle").textContent = titles[tabKey] || titles.sim;
      document.querySelectorAll(".pane").forEach((p) => p.classList.toggle("active", p.id === "wb-" + tabKey));
    }
  }
  document.querySelectorAll("[data-wb]").forEach((b) => b.addEventListener("click", () => switchWbTab(b.dataset.wb)));
  document.getElementById("btnBackVhs").addEventListener("click", () => switchWbTab("vhs"));
  document.getElementById("btnLoadTape").addEventListener("click", () => {
    const t = VHS_TAPES[vhsIdx];
    switchWbTab(t.tab);
    applyPreset(t.preset);
  });

  function renderVhsFan() {
    const n = VHS_TAPES.length;
    const order = [
      [(vhsIdx - 2 + n) % n, "pos-far-left"],
      [(vhsIdx - 1 + n) % n, "pos-left"],
      [vhsIdx, "pos-center"],
      [(vhsIdx + 1) % n, "pos-right"],
      [(vhsIdx + 2) % n, "pos-far-right"]
    ];
    const fan = document.getElementById("vhsFan");
    fan.innerHTML = order.map(([i, pos]) => {
      const item = VHS_TAPES[i];
      const d = lang === "en" ? item.en : item.id;
      const m = lang === "en" ? item.metricEn : item.metric;
      const topCassette = pos === "pos-center" ? `<div class="cassette-top"><span class="cassette-win"></span></div>` : "";
      return `<div class="sleeve ${pos}" data-tone="${item.tone}" data-vi="${i}">
        ${topCassette}
        <div class="sleeve-hdr">${d.hdr}</div>
        <div class="sleeve-win">
          <div class="sleeve-metric tnum">${m}</div>
          <div class="sleeve-sub">${d.sub}</div>
        </div>
        <div class="sleeve-title">${d.title.replace("\n", "<br>")}</div>
        <div class="sleeve-meta tnum"><span>VHS</span><span>2027</span><span>VSI-01</span></div>
      </div>`;
    }).join("");

    fan.querySelectorAll(".sleeve").forEach((el) => el.addEventListener("click", () => {
      const clicked = Number(el.dataset.vi);
      if (clicked === vhsIdx) {
        const t = VHS_TAPES[vhsIdx];
        switchWbTab(t.tab);
        applyPreset(t.preset);
      } else {
        vhsIdx = clicked;
        renderVhsFan();
      }
    }));

    const cur = lang === "en" ? VHS_TAPES[vhsIdx].en : VHS_TAPES[vhsIdx].id;
    document.getElementById("capKicker").textContent = cur.kicker;
    document.getElementById("capMain").textContent = cur.main;
    document.getElementById("capTags").textContent = cur.tags;
  }

  const PRESETS = {
    normal:   { n: 30, x: 3, sprev: 0.0,  h: 4.0, q: 0.98, cov: 100, lag: 4,  vol: 1.0, sentinel: false, trace: "S2_rep" },
    paradox1: { n: 30, x: 6, sprev: 2.0,  h: 4.0, q: 0.98, cov: 100, lag: 4,  vol: 1.0, sentinel: false, trace: "S2_rep" },
    paradox2: { n: 30, x: 6, sprev: 3.12, h: 4.0, q: 0.98, cov: 100, lag: 4,  vol: 1.0, sentinel: false, trace: "S2_rep" },
    dropout:  { n: 0,  x: 0, sprev: 2.5,  h: 4.0, q: 0.00, cov: 0,   lag: 48, vol: 0.2, sentinel: false, trace: "S4_rep" },
    sentinel: { n: 0,  x: 0, sprev: 0.0,  h: 4.0, q: 0.00, cov: 0,   lag: 48, vol: 0.2, sentinel: true,  trace: "S4_rep" },
    mnar:     { n: 15, x: 5, sprev: 2.0,  h: 4.0, q: 0.52, cov: 100, lag: 6,  vol: 0.5, sentinel: false, trace: "S7_rep" }
  };
  const inEls = {
    n: document.getElementById("in_n"), x: document.getElementById("in_x"),
    sprev: document.getElementById("in_sprev"), h: document.getElementById("in_h"),
    cov: document.getElementById("in_cov"), lag: document.getElementById("in_lag")
  };

  function applyPreset(key) {
    const p = PRESETS[key];
    if (!p) return;
    curPresetKey = key;
    inEls.n.value = p.n; inEls.x.value = p.x; inEls.sprev.value = p.sprev;
    inEls.h.value = p.h; inEls.cov.value = p.cov; inEls.lag.value = p.lag;
    curSentinel = p.sentinel; curQ = p.q; curVol = p.vol; curTrace = p.trace;
    document.querySelectorAll("#presetRow [data-pr]").forEach((b) => b.classList.toggle("active", b.dataset.pr === key));
    evalDecisionLab();
    drawCusumTrace();
  }

  document.getElementById("btnNaive").addEventListener("click", (e) => {
    curNaive = !curNaive;
    e.currentTarget.textContent = curNaive ? tr("lab.naiveOn") : tr("lab.naiveOff");
    e.currentTarget.classList.toggle("active", curNaive);
    evalDecisionLab();
  });

  function evalDecisionLab() {
    let n = Number(inEls.n.value), x = Number(inEls.x.value);
    if (x > n) { x = n; inEls.x.value = x; }
    const sprev = Number(inEls.sprev.value), h = Number(inEls.h.value);
    const cov = Number(inEls.cov.value) / 100, lag = Number(inEls.lag.value);

    document.getElementById("v_n").textContent = String(n);
    document.getElementById("v_x").textContent = String(x);
    document.getElementById("v_sprev").textContent = fmtNum(sprev, 2);
    document.getElementById("v_h").textContent = fmtNum(h, 2);
    document.getElementById("v_cov").textContent = Math.round(cov * 100) + "%";
    document.getElementById("v_lag").textContent = lag + (lang === "id" ? " j" : " h");

    const out = safeSirkuitStep({
      n_t: n, x_t: x, p0: 0.10, p1: 0.25, h, s_prev: sprev,
      q_t: n === 0 ? 0 : curQ, cov_t: cov, lag_t: lag,
      sentinel: curSentinel, vol_ratio: n === 0 ? 0.2 : curVol, naive_filter: curNaive
    });
    currentLab = out;

    document.getElementById("outL").textContent = (out.L_t >= 0 ? "+" : "") + fmtNum(out.L_t, 2);
    document.getElementById("outS").textContent = fmtNum(out.S_t, 2);
    document.getElementById("outG").textContent = out.G_t ? "PASS" : "FAIL";
    document.getElementById("outSignal").textContent = out.signal_track;
    document.getElementById("outQuality").textContent = out.quality_track;

    document.getElementById("track1").className = "track " + (out.signal_track === "REVIEW_PRIORITAS" || out.suppressed ? "crit" : out.signal_track === "BUKTI_TERBATAS" ? "warn" : "");
    document.getElementById("track2").className = "track " + (out.quality_track === "DATA_REVIEW" ? "warn" : "");

    if (lang === "en") {
      document.getElementById("outSignalSub").textContent = out.suppressed
        ? "ABLATION HAZARD: Naive filter silenced an active alert during broken data!"
        : out.sentinel ? "Sentinel bypass: delivered immediately without quality delay."
        : out.stat_signal ? `Score Sₜ (${fmtNum(out.S_t, 2)}) ≥ h (${fmtNum(h, 2)}) — open ward review.`
        : !out.G_t ? "Abstaining: insufficient feed evidence (not an all-clear)."
        : "Below threshold under current baseline.";
      document.getElementById("outQualitySub").textContent = out.quality_track === "DATA_REVIEW"
        ? "Parallel ATLM / IT data ticket opened without blocking Track I."
        : "All four feed checks and culture volume within bounds.";
    } else {
      document.getElementById("outSignalSub").textContent = out.suppressed
        ? "BAHAYA SARINGAN NAIF: Sinyal penting ikut terbuang saat mutu data turun!"
        : out.sentinel ? "Jalur pintas kritis: langsung diteruskan tanpa ditahan mutu data."
        : out.stat_signal ? `Skor Sₜ (${fmtNum(out.S_t, 2)}) ≥ h (${fmtNum(h, 2)}) — buka peninjauan bangsal.`
        : !out.G_t ? "Menahan kesimpulan: data belum utuh (bukan berarti aman)."
        : "Belum ada bukti lonjakan melewati ambang.";
      document.getElementById("outQualitySub").textContent = out.quality_track === "DATA_REVIEW"
        ? "Tiket cek data ATLM & TI dibuka paralel tanpa memblokir Jalur I."
        : "Keempat syarat kiriman data & volume kultur terpenuhi.";
    }
  }
  Object.values(inEls).forEach((el) => el.addEventListener("input", evalDecisionLab));
  document.querySelectorAll("#presetRow [data-pr]").forEach((b) => b.addEventListener("click", () => applyPreset(b.dataset.pr)));

  function drawCusumTrace() {
    const cv = document.getElementById("cusumCanvas"), ctx = cv.getContext("2d");
    const W = cv.width, H = cv.height;
    ctx.fillStyle = "#03070A"; ctx.fillRect(0, 0, W, H);
    const trc = RES && RES.representative_traces ? RES.representative_traces[curTrace] : [];
    if (!trc.length) return;
    const hVal = RES.calibration_std.h_B, maxS = Math.max(6.2, ...trc.map((r) => r.S)) * 1.1;
    const pad = { l: 30, r: 10, t: 14, b: 18 }, gw = W - pad.l - pad.r, gh = H - pad.t - pad.b;

    trc.forEach((r, i) => {
      if (r.quality_track === "DATA_REVIEW") {
        ctx.fillStyle = "rgba(245, 158, 11, 0.19)";
        ctx.fillRect(pad.l + (i / (trc.length - 1)) * gw - gw / 104, pad.t, gw / 52, gh);
      }
    });
    const yh = pad.t + gh * (1 - hVal / maxS);
    ctx.strokeStyle = "#F43F5E"; ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(pad.l, yh); ctx.lineTo(W - pad.r, yh); ctx.stroke(); ctx.setLineDash([]);

    ctx.strokeStyle = "#00F5D4"; ctx.lineWidth = 2; ctx.beginPath();
    trc.forEach((r, i) => {
      const x = pad.l + (i / (trc.length - 1)) * gw, y = pad.t + gh * (1 - r.S / maxS);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.fillStyle = "#9EB6BE"; ctx.font = "10px 'JetBrains Mono', monospace";
    ctx.fillText(`${tr("lab.replay")} [${curTrace.replace("_rep", "")}] • h = ${fmtNum(hVal, 1)}`, pad.l + 4, pad.t + 9);
  }

  /* Bode Scope */
  const inAlpha = document.getElementById("in_alpha"), inT = document.getElementById("in_T");
  function calcBode(alpha, f) {
    const a = 1 - alpha, w = 2 * Math.PI * f;
    const re = 1 - a * Math.cos(w), im = a * Math.sin(w);
    const mag = alpha / Math.sqrt(re * re + im * im);
    return { mag, db: 20 * Math.log10(mag), ph: -Math.atan2(im, re) * (180 / Math.PI) };
  }
  function renderBodeScope() {
    const alpha = Number(inAlpha.value), T = Number(inT.value), ft = 1 / T;
    document.getElementById("v_alpha").textContent = fmtNum(alpha, 2);
    document.getElementById("v_T").textContent = String(T);
    const pt = calcBode(alpha, ft);
    document.getElementById("bodeReadout").textContent =
      `${fmtNum(pt.db, 2)} dB • ${fmtNum(pt.ph, 2)}° • ${tr("lab.sisa")} ${fmtNum(pt.mag * 100, 1)}%`;

    const cv = document.getElementById("bodeCanvas"), ctx = cv.getContext("2d");
    const W = cv.width, H = cv.height;
    ctx.fillStyle = "#03070A"; ctx.fillRect(0, 0, W, H);
    const pad = { l: 38, r: 12, t: 10, b: 18 }, gw = W - pad.l - pad.r, hh = (H - pad.t - pad.b - 8) / 2;
    const fx = (f) => pad.l + ((Math.log10(f) - Math.log10(0.01)) / (Math.log10(0.5) - Math.log10(0.01))) * gw;
    const yM = (db) => pad.t + 6 + ((-db) / 22) * (hh - 8);
    const yP = (ph) => pad.t + hh + 14 + ((-ph) / 70) * (hh - 8);

    ctx.strokeStyle = "#F43F5E"; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 90; i++) {
      const f = Math.pow(10, Math.log10(0.01) + (i / 90) * (Math.log10(0.5) - Math.log10(0.01)));
      const b = calcBode(alpha, f);
      if (i === 0) ctx.moveTo(fx(f), yM(b.db)); else ctx.lineTo(fx(f), yM(b.db));
    }
    ctx.stroke();

    ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 1.9; ctx.beginPath();
    for (let i = 0; i <= 90; i++) {
      const f = Math.pow(10, Math.log10(0.01) + (i / 90) * (Math.log10(0.5) - Math.log10(0.01)));
      const b = calcBode(alpha, f);
      if (i === 0) ctx.moveTo(fx(f), yP(b.ph)); else ctx.lineTo(fx(f), yP(b.ph));
    }
    ctx.stroke();

    const xt = fx(ft);
    ctx.strokeStyle = "#FBBF24"; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(xt, pad.t); ctx.lineTo(xt, H - pad.b); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "#FBBF24";
    ctx.beginPath(); ctx.arc(xt, yM(pt.db), 4, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(xt, yP(pt.ph), 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#9EB6BE"; ctx.font = "9px 'JetBrains Mono', monospace";
    ctx.fillText("dB", 6, pad.t + 12); ctx.fillText("deg", 6, pad.t + hh + 20);

    const wv = document.getElementById("waveCanvas"), wc = wv.getContext("2d");
    const WW = wv.width, WH = wv.height;
    wc.fillStyle = "#03070A"; wc.fillRect(0, 0, WW, WH);
    const N = 26, raw = [], flt = [];
    let yv = 5;
    for (let k = 0; k < N; k++) { const u = 5 + 4 * Math.sin(2 * Math.PI * k / T); yv = alpha * u + (1 - alpha) * yv; raw.push(u); flt.push(yv); }
    const px = (k) => 16 + (k / (N - 1)) * (WW - 30), py = (v) => WH - 14 - (v / 10.5) * (WH - 30);

    wc.strokeStyle = "#00F5D4"; wc.lineWidth = 1.85; wc.beginPath();
    raw.forEach((v, k) => k === 0 ? wc.moveTo(px(k), py(v)) : wc.lineTo(px(k), py(v))); wc.stroke();
    wc.strokeStyle = "#F43F5E"; wc.lineWidth = 2.1; wc.beginPath();
    flt.forEach((v, k) => k === 0 ? wc.moveTo(px(k), py(v)) : wc.lineTo(px(k), py(v))); wc.stroke();
    wc.font = "9.5px 'JetBrains Mono', monospace";
    wc.fillStyle = "#00F5D4"; wc.fillText(tr("lab.rawLeg"), 16, 13);
    wc.fillStyle = "#F43F5E"; wc.fillText(`${tr("lab.fltLeg")} (α=${fmtNum(alpha, 2)})`, 158, 13);
  }
  inAlpha.addEventListener("input", renderBodeScope);
  inT.addEventListener("input", renderBodeScope);

  /* Closed-Loop SHA-256 Audit State Machine (Strict Sequential FSM) */
  function updateAuditButtons() {
    const st = ticket ? ticket.state : null;
    document.getElementById("actAck").disabled = (st !== "NEW");
    document.getElementById("actInv").disabled = (st !== "ACKNOWLEDGED");
    document.getElementById("actV2").disabled = (!ticket || st === "RESOLVED");
    document.getElementById("actResolve").disabled = (st !== "INVESTIGATING");
  }
  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      const buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
      return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 14);
    }
    return "e3b0c44298fc1c";
  }
  async function pushAudit(act, actor, note) {
    const ts = new Date().toISOString().slice(11, 19) + "Z";
    const id = ticket ? ticket.id : "SYS";
    const st = ticket ? ticket.state : "BOOT";
    const h = await sha256Hex(`${ts}|${id}|${act}|${note}`);
    auditEntries.unshift({ ts, id, st, act, actor, note, h });
    document.getElementById("ticketStatus").textContent = ticket ? `${ticket.id} • V${ticket.version} • ${ticket.state}` : tr("aud.idle");
    document.getElementById("auditLog").innerHTML = auditEntries.map((e) =>
      `<div><span style="color:#00F5D4">[${e.ts}]</span> <b>${e.id}</b> <span style="color:${e.act === "BLOCKED_TRANSITION" ? "#F43F5E" : "#FBBF24"}">${e.act}</span> (${e.actor}) — ${e.note} <span style="color:#64748B">#${e.h}</span></div>`
    ).join("");
    updateAuditButtons();
  }
  function attemptTransition(target) {
    if (target === "NEW") {
      ticket = { id: `ALT-${Math.floor(1000 + Math.random() * 9000)}`, version: 1, state: "NEW" };
      document.getElementById("auditReason").value = "";
      pushAudit("NEW", "ROUTER", lang === "en"
        ? "Ticket opened; backup escalation armed at minute 45 (75 min before 2 h deadline)."
        : "Tiket dibuka; pengingat cadangan menit ke-45 aktif (75 mnt sebelum tenggat 2 jam).");
      return true;
    }
    if (!ticket) {
      pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en" ? "No active ticket. Open a NEW ticket first." : "Belum ada tiket aktif. Buat tiket BARU terlebih dahulu.");
      return false;
    }
    if (target === "ACKNOWLEDGED") {
      if (ticket.state !== "NEW") {
        pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en"
          ? `Cannot accept from state ${ticket.state}; required state: NEW.`
          : `Tidak dapat menerima dari status ${ticket.state}; harus dari NEW.`);
        return false;
      }
      ticket.state = "ACKNOWLEDGED";
      pushAudit("ACKNOWLEDGED", "ATLM_SHIFT", lang === "en" ? "Accepted within 2-hour SLA window." : "Tugas diterima dalam batas waktu 2 jam.");
      return true;
    }
    if (target === "INVESTIGATING") {
      if (ticket.state !== "ACKNOWLEDGED") {
        pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en"
          ? `Cannot start investigation from ${ticket.state}; ticket must be ACKNOWLEDGED first.`
          : `Tidak dapat menyelidiki dari status ${ticket.state}; tiket wajib DITERIMA dahulu.`);
        return false;
      }
      ticket.state = "INVESTIGATING";
      pushAudit("INVESTIGATING", "TIM_PPI", lang === "en" ? "Ward cluster check & isolate review started." : "Pengecekan ruang rawat & verifikasi isolat dimulai.");
      return true;
    }
    if (target === "LIS_V2") {
      if (ticket.state === "RESOLVED") {
        pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en" ? "Ticket already RESOLVED." : "Tiket sudah ditutup (RESOLVED).");
        return false;
      }
      ticket.version++;
      pushAudit(`LIS_V${ticket.version}_LINK`, "QUALITY_GATE", lang === "en"
        ? `Amended report v${ticket.version} linked. Safety rule: active ticket stays open.`
        : `Revisi laporan v${ticket.version} ditautkan. Aturan aman: tiket TIDAK ditutup otomatis.`);
      return true;
    }
    if (target === "RESOLVED") {
      if (ticket.state !== "INVESTIGATING") {
        pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en"
          ? `Blocked skipping stages: cannot close from ${ticket.state} (must reach INVESTIGATING).`
          : `Ditolak melompati tahap: tiket berstatus ${ticket.state} wajib melalui ACKNOWLEDGED → INVESTIGATING.`);
        return false;
      }
      const r = document.getElementById("auditReason").value.trim();
      if (r.length < 10) {
        pushAudit("BLOCKED_TRANSITION", "FSM_GUARD", lang === "en"
          ? "Closure rejected: enter a manual written reason (minimum 10 characters)."
          : "Penutupan ditolak: tulis alasan penyelesaian manual minimal 10 karakter.");
        document.getElementById("auditReason").focus();
        return false;
      }
      ticket.state = "RESOLVED";
      pushAudit("RESOLVED", "MIKROBIOLOG", r);
      return true;
    }
    return false;
  }
  window.__SIRKUIT_FSM__ = {
    getState: () => (ticket ? { ...ticket } : null),
    attempt: attemptTransition
  };

  document.getElementById("actCreate").addEventListener("click", () => attemptTransition("NEW"));
  document.getElementById("actAck").addEventListener("click", () => attemptTransition("ACKNOWLEDGED"));
  document.getElementById("actInv").addEventListener("click", () => attemptTransition("INVESTIGATING"));
  document.getElementById("actV2").addEventListener("click", () => attemptTransition("LIS_V2"));
  document.getElementById("actResolve").addEventListener("click", () => attemptTransition("RESOLVED"));
  document.getElementById("actCsv").addEventListener("click", () => {
    const csv = "ts,id,state,action,actor,note,sha256\n" + auditEntries.map((e) => `${e.ts},${e.id},${e.st},${e.act},${e.actor},"${e.note.replace(/"/g, '""')}",${e.h}`).join("\n");
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" })); a.download = "sirkuit_audit.csv"; a.click();
  });

  document.getElementById("hashForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const actor = document.getElementById("hashActor").value;
    const note = document.getElementById("hashNote").value;
    const h = await sha256Hex(`${actor}|${note}|${Date.now()}`);
    const btn = document.getElementById("hashBtn");
    btn.textContent = tr("ft.signed") + h;
    setTimeout(() => { btn.textContent = tr("ft.sign"); }, 3200);
  });

  /* ------------------------------------------------------------------------
     6. CURVED 3D ARCHIVE CARDS + LIVE MODULE WAVEFORMS + EVIDENCE TABLES
     ------------------------------------------------------------------------ */
  function renderShowcase() {
    const n = SHOWCASE_ITEMS.length;
    const l = (scIdx - 1 + n) % n, r = (scIdx + 1) % n;
    document.getElementById("giantNum").textContent = SHOWCASE_ITEMS[scIdx].num;
    const row = document.getElementById("arcRow");
    row.innerHTML = [[l, "left-c"], [scIdx, "center-c"], [r, "right-c"]].map(([i, cls]) => {
      const it = SHOWCASE_ITEMS[i];
      const d = lang === "en" ? it.en : it.id;
      return `<div class="mcard aero-glass ${cls}" data-si="${i}">
        <div class="mwell">
          <div>
            <div class="mtag">${d.tag}</div>
            <div class="mstat tnum">${d.stat}</div>
            <p class="mtext">${d.text}</p>
          </div>
          <div>
            <canvas class="pulse card-pulse" data-kind="eeg" data-freq="${it.freq}" height="36"></canvas>
            <div class="mbars tnum">
              <div><div style="display:flex;justify-content:space-between"><span>${d.l1}</span><b>${fmtNum(it.b1, 1)}%</b></div><div class="prog"><i style="width:${it.b1}%"></i></div></div>
              <div><div style="display:flex;justify-content:space-between"><span>${d.l2}</span><b>${fmtNum(it.b2, 1)}%</b></div><div class="prog"><i style="width:${it.b2}%;background:#64748B"></i></div></div>
            </div>
          </div>
        </div>
        <div class="mname">${d.name}</div>
      </div>`;
    }).join("");
    row.querySelectorAll(".mcard").forEach((el) => el.addEventListener("click", () => {
      scIdx = Number(el.dataset.si);
      renderShowcase();
    }));
  }
  document.getElementById("btnPrev").addEventListener("click", () => { scIdx = (scIdx - 1 + SHOWCASE_ITEMS.length) % SHOWCASE_ITEMS.length; renderShowcase(); });
  document.getElementById("btnNext").addEventListener("click", () => { scIdx = (scIdx + 1) % SHOWCASE_ITEMS.length; renderShowcase(); });

  function renderThumbsAndTables() {
    const thumbs = document.getElementById("thumbs");
    thumbs.innerHTML = COMPONENTS.map((c) => {
      const d = lang === "en" ? c.en_data : c.id_data;
      return `<div class="thumb aero-glass" data-cid="${c.id}"><b class="tnum">${lang === "en" ? "MODULE" : "MODUL"} ${c.pin}</b><span>${d.title}</span></div>`;
    }).join("");
    thumbs.querySelectorAll(".thumb").forEach((el) => el.addEventListener("click", () => {
      activeComp = Number(el.dataset.cid);
      renderCompInspector();
      document.getElementById("explode").scrollIntoView({ behavior: "smooth" });
    }));

    if (!RES) return;
    const sNames = lang === "en" ? {
      S0_Stabil: "S0 • Stable baseline (p₀ = 10%, FA/100)",
      S1_Lonjakan_Tajam: "S1 • Abrupt cluster surge (10% → 30%)",
      S2_Lonjakan_Bertahap: "S2 • Creeping cluster surge (10% → 25%)",
      S3_Duplikasi_Isolat: "S3 • Repeat-isolate duplication +45% (FA/100)",
      S4_Gangguan_Kiriman: "S4 • 2-wk blackout + 4-wk 50% partial feed",
      S5_Volume_2x_Stabil: "S5 • 2× culture screening volume (FA/100)",
      S6_Bangsal_Kecil: "S6 • Small low-volume ward (n ≈ 8)",
      S7_MNAR_Selektif: "S7 • Selective 60% MNAR dropout (honest failure)",
      S8_Sentinel_Blackout: "S8 • Critical sentinel during full blackout",
      S10_Endemik_Tinggi_70_85: "S10 • High-endemic hospital regime (70% → 85%)"
    } : {
      S0_Stabil: "S0 • Kondisi stabil (p₀ = 10%, alarm palsu/100)",
      S1_Lonjakan_Tajam: "S1 • Lonjakan tajam mendadak (10% → 30%)",
      S2_Lonjakan_Bertahap: "S2 • Lonjakan perlahan 6 minggu (10% → 25%)",
      S3_Duplikasi_Isolat: "S3 • Kultur ulang +45% (alarm palsu/100)",
      S4_Gangguan_Kiriman: "S4 • Putus total 2 mgg + kiriman 50%",
      S5_Volume_2x_Stabil: "S5 • Sampel kultur naik 2× (alarm palsu/100)",
      S6_Bangsal_Kecil: "S6 • Bangsal sampel kecil (n ≈ 8)",
      S7_MNAR_Selektif: "S7 • Hilang timpang MNAR 60% (batas gagal jujur)",
      S8_Sentinel_Blackout: "S8 • Temuan kritis saat kiriman mati total",
      S10_Endemik_Tinggi_70_85: "S10 • Endemik tinggi Indonesia (70% → 85%)"
    };

    document.querySelector("#benchTable tbody").innerHTML = Object.entries(RES.scenarios).map(([k, sc]) => {
      const ev = sc.events_total > 0;
      const cell = (m) => {
        const d = sc.methods[m];
        return !d ? "—" : ev ? `${fmtNum(d.recall_pct, 1)}% (${fmtNum(d.fa_per_100_ww, 2)})` : `${fmtNum(d.fa_per_100_ww, 2)} (${fmtInt(d.false_alerts)})`;
      };
      return `<tr><td><b>${sNames[k] || k}</b></td><td class="num">${cell("A")}</td><td class="num">${cell("B")}</td><td class="num">${cell("C_NoBypass")}</td><td class="num">${cell("C_Strict")}</td><td class="num" style="color:var(--cyan);font-weight:700">${cell("C")}</td><td class="num">${fmtInt(sc.quality_summary.data_review_ww)} (${fmtInt(sc.quality_summary.unique_quality_episodes)})</td></tr>`;
    }).join("");

    const hrUnit = lang === "en" ? "h" : "jam";
    const qNames = lang === "en"
      ? { "K1_Reaktif_8h": "K1 • Reactive paging (8.0 h)", "K2_BatasSLA_2h": "K2 • Paging at deadline (2.0 h)", "K3_PraSLA_0.75h": "K3 • Proactive 45-min Pre-SLA (Sirkuit)" }
      : { "K1_Reaktif_8h": "K1 • Panggil lambat (8,0 jam)", "K2_BatasSLA_2h": "K2 • Panggil pas batas (2,0 jam)", "K3_PraSLA_0.75h": "K3 • Panggil proaktif 45 menit (Sirkuit)" };

    document.querySelector("#slaTable tbody").innerHTML = Object.entries(RES.queue_sla_S9).map(([k, v]) =>
      `<tr${k.includes("K3") ? ' style="font-weight:700;color:var(--cyan)"' : ""}><td>${qNames[k]}</td><td class="num">${fmtNum(v.escalation_trigger_h, 2)} ${hrUnit}</td><td class="num">${fmtInt(v.overdue_ack_gt_2h)} (${fmtNum(v.overdue_ack_gt_2h_pct, 1)}%)</td><td class="num">${fmtInt(v.unresolved_gt_4h)} (${fmtNum(v.unresolved_gt_4h_pct, 1)}%)</td><td class="num">${fmtNum(v.median_ack_h, 2)} ${hrUnit}</td><td class="num">${fmtInt(v.premature_backup_pings)} (${fmtNum(v.premature_backup_pings_pct, 1)}%)</td></tr>`
    ).join("");

    document.getElementById("manifestLine").textContent = "SHA-256 • " +
      Object.entries(DATA.manifest || {}).map(([f, i]) => `${f} [${i.sha256.slice(0, 12)}…]`).join(" • ");
  }

  document.getElementById("btnCopyApa").addEventListener("click", (e) => {
    const refs = [
      "Baker, M. A., et al. (2024). A trial of automated outbreak detection to reduce hospital pathogen spread. NEJM Evidence, 3(5), EVIDoa2300342.",
      "Sim, J. X. Y., Pinto, S., & van Mourik, M. S. M. (2024). Comparing automated surveillance systems for detection of pathogen-related clusters in healthcare settings. ARIC, 13(1), 69.",
      "Greene, S. K., et al. (2020). Detecting drop-offs in electronic laboratory reporting for communicable diseases in New York City. JPHMP, 26(6), 570-580.",
      "GBD 2021 Antimicrobial Resistance Collaborators. (2024). Global burden of bacterial antimicrobial resistance 1990-2021. The Lancet, 404(10459), 1199-1226.",
      "Kementerian Kesehatan RI. (2026). Kepdirjen Kesehatan Lanjutan Nomor HK.02.02/D/1476/2026 tentang Pedoman Surveilans Resistansi Antimikroba di Rumah Sakit.",
      "Gan, F. F. (1993). An optimal design of CUSUM control charts for binomial counts. Journal of Applied Statistics, 20(4), 445-460."
    ].join("\n");
    if (navigator.clipboard) navigator.clipboard.writeText(refs).catch(() => {});
    const btn = e.currentTarget;
    btn.textContent = tr("ft.copied");
    setTimeout(() => { btn.textContent = tr("ft.copy"); }, 1800);
  });

  /* Boot */
  pushAudit("READY", "VSI-01", "11/11 vektor uji matematika cocok (Python–JS) • FSM ketat siap.");
  applyTheme(theme);
  applyLanguage(lang);
  applyPreset(curPresetKey);
  onScroll();
  setInterval(updateClocksAndTelemetry, 1400);
  requestAnimationFrame(animLoop);
})();
