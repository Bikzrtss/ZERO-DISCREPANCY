"""
SIRKUIT RESISTANSI — Reproducible Monte Carlo Validation & Control-Theory Suite
JTLM National Competition 2027 | Subtema B (Transformasi Digital Laboratorium Medis)
Author: Bimo Satrio (Universitas Brawijaya)

Protokol pra-registrasi (Data Sintetis — Zero Patient Data / Zero PHI):
- 4 bangsal x 104 minggu x 300 pengulangan berpasangan (paired seeds, base=20270101)
- Pembagian kronologis ketat: 26 minggu baseline -> 26 minggu kalibrasi -> 52 minggu uji (held-out)
- Total periode uji per skenario: 300 * 4 * 52 = 62.400 minggu-bangsal (1.200 klaster pada skenario lonjakan)
- Pembanding adil pada anggaran alarm palsu setara (<= 1,00 FA / 100 minggu-bangsal pada kalibrasi):
  * A           : Ambang jumlah kasus unik tetap (fixed unique-case count)
  * B           : Binomial LLR-CUSUM standar (deduplikasi sama, tanpa gate mutu / audit)
  * C_NoBypass  : Ablasi penyaring mutu naif (menahan seluruh sinyal bila mutu gagal)
  * C_Strict    : SIRKUIT RESISTANSI titik operasi konservatif (anggaran FA <= 0,60 / 100 wb)
  * C           : SIRKUIT RESISTANSI penuh (CUSUM + Confidence Gate 4D + Non-Masking Sentinel Bypass + Closed-Loop)
- Analisis tambahan:
  * 10 Skenario S0-S9 + S10 Endemik Tinggi (p0=0,70->0,85, konteks 70,8% Kemenkes 2026)
  * Ablasi deduplikasi (tanpa deduplikasi vs jendela 7/14/30 hari)
  * Dinamika antrean SLA (K1 Reaktif 8 jam, K2 Batas-SLA 2 jam, K3 Pra-SLA Proaktif 0,75 jam)
  * Analisis Bode domain-z untuk penapis tampilan beban kerja H(z) = alpha / (1 - (1-alpha)z^-1)
  * 12 Uji Batas Domain & Vektor Paritas Python-JS (bit-exact)
"""

import hashlib
import json
import math
import os
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

# ---------------------------------------------------------------------------
# KONFIGURASI TERKUNCI
# ---------------------------------------------------------------------------
SEED_BASE = 20270101
N_SEEDS = 300
N_WARDS = 4
W_BASE = 26
W_CAL = 26
W_TEST = 52
W_TOTAL = W_BASE + W_CAL + W_TEST  # 104 minggu
CONSOL_WINDOW = 6                  # konsolidasi alarm berulang (minggu)
BOOTSTRAP_B = 2000

# Ambang Gerbang Kepercayaan (Confidence Gate — parameter rancangan awal)
N_MIN = 20
Q_MIN = 0.90
C_MIN = 0.95
L_MAX = 24.0  # jam (persentil ke-90 ingestion lag)

OUT_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# INTI MATEMATIKA DETERMINISTIK (SINKRON 100% DENGAN MESIN JS WEBSITE)
# ---------------------------------------------------------------------------
def safe_sirkuit_step(
    n_t,
    x_t,
    p0,
    p1,
    h,
    s_prev,
    q_t,
    cov_t,
    lag_t,
    sentinel=False,
    n_min=N_MIN,
    q_min=Q_MIN,
    c_min=C_MIN,
    l_max=L_MAX,
    vol_ratio=1.0,
):
    """Satu langkah keputusan ortogonal dua jalur dengan penjaga batas domain ketat."""
    # Validasi domain numerik
    for val in (n_t, x_t, p0, p1, h, s_prev, q_t, cov_t, lag_t, vol_ratio):
        if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
            return {
                "valid_input": False,
                "error": "INVALID_NUMERIC_NAN_INF",
                "p_t": None,
                "L_t": 0.0,
                "S_t": max(0.0, float(s_prev)) if (s_prev is not None and not math.isnan(s_prev)) else 0.0,
                "G_t": False,
                "signal_track": "REVIEW_PRIORITAS" if sentinel else "INPUT_TIDAK_SAH",
                "quality_track": "DATA_REVIEW",
                "alert_triggered": bool(sentinel),
                "reset_next_s": False,
            }

    if not (0.0 < p0 < p1 < 1.0) or h <= 0.0:
        return {
            "valid_input": False,
            "error": "INVALID_PARAM_DOMAIN",
            "p_t": None,
            "L_t": 0.0,
            "S_t": max(0.0, float(s_prev)),
            "G_t": False,
            "signal_track": "REVIEW_PRIORITAS" if sentinel else "KONFIGURASI_TIDAK_SAH",
            "quality_track": "DATA_REVIEW",
            "alert_triggered": bool(sentinel),
            "reset_next_s": False,
        }

    if n_t < 0 or x_t < 0 or x_t > n_t or q_t < 0.0 or q_t > 1.0 or cov_t < 0.0 or cov_t > 1.0 or lag_t < 0.0:
        return {
            "valid_input": False,
            "error": "INVALID_OBSERVATION_BOUNDS",
            "p_t": None,
            "L_t": 0.0,
            "S_t": max(0.0, float(s_prev)),
            "G_t": False,
            "signal_track": "REVIEW_PRIORITAS" if sentinel else "DATA_TIDAK_SAH",
            "quality_track": "DATA_REVIEW",
            "alert_triggered": bool(sentinel),
            "reset_next_s": False,
        }

    s_prev_clean = max(0.0, float(s_prev))

    # Jalur II: Gerbang Kepercayaan (Confidence Gate)
    gate_n = n_t >= n_min
    gate_q = q_t >= q_min
    gate_c = cov_t >= c_min
    gate_l = lag_t <= l_max
    g_t = bool(gate_n and gate_q and gate_c and gate_l)
    vol_anomaly = (vol_ratio < 0.65) or (vol_ratio > 1.65)

    # Jalur I: Radar Resistansi (Binomial LLR-CUSUM)
    if n_t == 0:
        p_t = None
        l_t = 0.0
        s_t = s_prev_clean  # pertahankan S sebelumnya, jangan reset jadi 0!
    else:
        p_t = x_t / n_t
        l_t = x_t * math.log(p1 / p0) + (n_t - x_t) * math.log((1.0 - p1) / (1.0 - p0))
        s_t = max(0.0, s_prev_clean + l_t)

    stat_signal = (n_t > 0) and (s_t >= h - 1e-12)
    priority = bool(sentinel or stat_signal)

    if priority:
        signal_track = "REVIEW_PRIORITAS"
    elif not g_t:
        signal_track = "BUKTI_TERBATAS"
    else:
        signal_track = "TIDAK_ADA_SINYAL"

    if (not g_t) or vol_anomaly:
        quality_track = "DATA_REVIEW"
    else:
        quality_track = "MUTU_MEMADAI"

    # Interval Wilson 95% deskriptif
    if n_t > 0:
        z = 1.959963984540054
        denom = 1.0 + z * z / n_t
        center = (p_t + z * z / (2.0 * n_t)) / denom
        half = (z / denom) * math.sqrt((p_t * (1.0 - p_t) + z * z / (4.0 * n_t)) / n_t)
        wilson = [round(max(0.0, center - half), 6), round(min(1.0, center + half), 6)]
    else:
        wilson = None

    return {
        "valid_input": True,
        "error": None,
        "p_t": round(p_t, 6) if p_t is not None else None,
        "wilson_95": wilson,
        "L_t": round(l_t, 6),
        "S_t": round(s_t, 6),
        "G_t": g_t,
        "gate_flags": {
            "n_ok": gate_n,
            "q_ok": gate_q,
            "cov_ok": gate_c,
            "lag_ok": gate_l,
            "vol_anomaly": vol_anomaly,
        },
        "stat_signal": stat_signal,
        "sentinel": bool(sentinel),
        "signal_track": signal_track,
        "quality_track": quality_track,
        "alert_triggered": priority,
        "reset_next_s": stat_signal,
    }


def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)
    return (max(0.0, center - half), min(1.0, center + half))


def bootstrap_ci_diff(arr_a, arr_b, rng, n_boot=BOOTSTRAP_B):
    """Bootstrap berpasangan 95% untuk selisih rerata (arr_b - arr_a)."""
    diff = np.asarray(arr_b, dtype=float) - np.asarray(arr_a, dtype=float)
    n = len(diff)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = diff[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(diff.mean()), float(lo), float(hi)


def bootstrap_ci_mean(arr, rng, n_boot=BOOTSTRAP_B):
    arr = np.asarray(arr, dtype=float)
    n = len(arr)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(arr.mean()), float(lo), float(hi)


def mcnemar_test(a_hit, b_hit):
    """Uji McNemar berpasangan (b = A gagal & B berhasil, c = A berhasil & B gagal)."""
    a = np.asarray(a_hit, dtype=bool)
    b = np.asarray(b_hit, dtype=bool)
    n_01 = int(np.sum((~a) & b))
    n_10 = int(np.sum(a & (~b)))
    disc = n_01 + n_10
    if disc == 0:
        return {"b_only": 0, "a_only": 0, "chi2": 0.0, "p_value": 1.0}
    chi2 = ((abs(n_01 - n_10) - 1.0) ** 2) / disc if abs(n_01 - n_10) >= 1 else 0.0
    p_exact = float(stats.binomtest(min(n_01, n_10), disc, 0.5).pvalue)
    return {"b_only": n_01, "a_only": n_10, "chi2": round(float(chi2), 4), "p_value": p_exact}


# ---------------------------------------------------------------------------
# SIMULATOR ALIRAN DATA & EVALUASI METODE
# ---------------------------------------------------------------------------
def eval_stream_count_method(x_series, thresh, consol=CONSOL_WINDOW):
    """Metode A: ambang jumlah kasus unik tetap dengan konsolidasi alarm."""
    T = len(x_series)
    alerts = np.zeros(T, dtype=bool)
    cooldown = 0
    for t in range(T):
        if cooldown > 0:
            cooldown -= 1
            continue
        if x_series[t] >= thresh:
            alerts[t] = True
            cooldown = consol - 1
    return alerts


def eval_stream_cusum(
    n_series,
    x_series,
    p0,
    p1,
    h,
    g_series=None,
    sentinel_series=None,
    suppress_on_bad_gate=False,
    consol=CONSOL_WINDOW,
):
    """Evaluasi CUSUM Binomial dengan opsi bypass atau penyaringan naif."""
    T = len(n_series)
    alerts = np.zeros(T, dtype=bool)
    s_trace = np.zeros(T, dtype=float)
    stat_hits = np.zeros(T, dtype=bool)
    log_r1 = math.log(p1 / p0)
    log_r0 = math.log((1.0 - p1) / (1.0 - p0))

    s = 0.0
    cooldown = 0
    for t in range(T):
        n_t = int(n_series[t])
        x_t = int(x_series[t])
        g_ok = True if g_series is None else bool(g_series[t])
        sent = False if sentinel_series is None else bool(sentinel_series[t])

        if n_t > 0:
            l_t = x_t * log_r1 + (n_t - x_t) * log_r0
            s = max(0.0, s + l_t)
        s_trace[t] = s

        raw_stat = (n_t > 0) and (s >= h - 1e-12)
        if raw_stat:
            stat_hits[t] = True

        if suppress_on_bad_gate and (not g_ok):
            # Ablasi penyaring mutu naif: memblokir alarm saat gate gagal
            if raw_stat:
                s = 0.0
            if cooldown > 0:
                cooldown -= 1
            continue

        if sent:
            # Sentinel tidak pernah ditahan oleh cooldown maupun gate
            alerts[t] = True
            if raw_stat:
                s = 0.0
            continue

        if cooldown > 0:
            cooldown -= 1
            if raw_stat:
                s = 0.0
            continue

        if raw_stat:
            alerts[t] = True
            s = 0.0
            cooldown = consol - 1

    return alerts, s_trace, stat_hits


def calibrate_thresholds(n_base_all, x_base_all, n_cal_all, x_cal_all, p1_delta=0.15, fa_budget=1.00, fa_strict=0.60):
    """
    Kalibrasi adil pada 26 minggu validasi (menggunakan seluruh seed & bangsal berpasangan
    atau per-replikasi — di sini kita hitung p0 per (seed, ward) dari 26 minggu baseline,
    lalu cari ambang k_A dan h_B/h_strict yang mencapai anggaran FA <= target pada 26 minggu kalibrasi).
    """
    # Estimasi p0 per (seed, ward) dengan smoothing ringan Jeffreys (X+0.5)/(N+1)
    X_b = x_base_all.sum(axis=2)
    N_b = n_base_all.sum(axis=2)
    p0_est = (X_b + 0.5) / (N_b + 1.0)
    p1_est = np.clip(p0_est + p1_delta, p0_est + 0.05, 0.97)

    total_cal_ww = N_SEEDS * N_WARDS * W_CAL

    # Cari ambang diskret k_A terkecil dengan FA rate <= fa_budget / 100
    max_x = int(x_cal_all.max()) + 2
    best_kA = max_x
    for k in range(1, max_x + 1):
        fa = 0
        for s in range(N_SEEDS):
            for w in range(N_WARDS):
                fa += int(eval_stream_count_method(x_cal_all[s, w], k).sum())
        rate = 100.0 * fa / total_cal_ww
        if rate <= fa_budget:
            best_kA = k
            best_kA_rate = rate
            break

    # Cari ambang kontinu h untuk CUSUM via grid halus pada validasi
    def eval_h_rate(h_val):
        fa = 0
        for s in range(N_SEEDS):
            for w in range(N_WARDS):
                al, _, _ = eval_stream_cusum(
                    n_cal_all[s, w], x_cal_all[s, w], float(p0_est[s, w]), float(p1_est[s, w]), h_val
                )
                fa += int(al.sum())
        return 100.0 * fa / total_cal_ww

    grid = np.round(np.arange(1.5, 9.01, 0.1), 2)
    best_h = float(grid[-1])
    best_h_rate = 0.0
    for hv in grid:
        r = eval_h_rate(float(hv))
        if r <= fa_budget:
            best_h = float(hv)
            best_h_rate = r
            break

    best_h_strict = float(grid[-1])
    best_h_strict_rate = 0.0
    strict_target = min(fa_strict, best_kA_rate)
    for hv in grid:
        r = eval_h_rate(float(hv))
        if r <= strict_target:
            best_h_strict = float(hv)
            best_h_strict_rate = r
            break

    return {
        "p0_est": p0_est,
        "p1_est": p1_est,
        "kA": int(best_kA),
        "kA_cal_fa100": round(best_kA_rate, 4),
        "h_B": round(best_h, 2),
        "h_B_cal_fa100": round(best_h_rate, 4),
        "h_strict": round(best_h_strict, 2),
        "h_strict_cal_fa100": round(best_h_strict_rate, 4),
    }


def generate_base_and_cal(rng, p0_true=0.10, lam_n=30.0):
    """Bangkitkan 26 minggu baseline + 26 minggu kalibrasi bersih."""
    n_base = rng.poisson(lam_n, size=(N_SEEDS, N_WARDS, W_BASE))
    x_base = rng.binomial(n_base, p0_true)
    n_cal = rng.poisson(lam_n, size=(N_SEEDS, N_WARDS, W_CAL))
    x_cal = rng.binomial(n_cal, p0_true)
    return n_base, x_base, n_cal, x_cal


def evaluate_scenario(
    name,
    n_test,
    x_test,
    q_test,
    cov_test,
    lag_test,
    sentinel_test,
    event_windows,
    cal,
    vol_ratio_test=None,
    x_test_raw_dup=None,
    primary_windows=None,
):
    """
    Evaluasi serentak A, B, C, C_Strict, C_NoBypass (dan opsional A_NoDedup / B_NoDedup)
    pada 62.400 minggu-bangsal uji berpasangan.
    event_windows: array (N_SEEDS, N_WARDS, 2) berisi [t_start, t_end] (inklusif) atau [-1, -1] jika tidak ada event.
    """
    p0_est = cal["p0_est"]
    p1_est = cal["p1_est"]
    kA = cal["kA"]
    h_B = cal["h_B"]
    h_strict = cal["h_strict"]

    if vol_ratio_test is None:
        vol_ratio_test = np.ones_like(n_test, dtype=float)

    G_test = (n_test >= N_MIN) & (q_test >= Q_MIN) & (cov_test >= C_MIN) & (lag_test <= L_MAX)
    vol_flag = (vol_ratio_test < 0.65) | (vol_ratio_test > 1.65)
    data_review_test = (~G_test) | vol_flag

    methods = ["A", "B", "C", "C_Strict", "C_NoBypass"]
    if x_test_raw_dup is not None:
        methods.extend(["A_NoDedup", "B_NoDedup"])

    has_events = bool(np.any(event_windows[:, :, 0] >= 0))
    total_events = int(np.sum(event_windows[:, :, 0] >= 0))

    # Pelacak tingkat replikasi (untuk paired bootstrap 95% CI & McNemar)
    seed_rec = {m: np.zeros(N_SEEDS) for m in methods}
    seed_fa100 = {m: np.zeros(N_SEEDS) for m in methods}
    ev_hit_vec = {m: [] for m in methods}
    ev_hit_primary = {m: [] for m in methods}
    delays = {m: [] for m in methods}
    tot_fa = {m: 0 for m in methods}
    tot_fa_flagged = {m: 0 for m in methods}
    tot_fa_unflagged = {m: 0 for m in methods}
    tot_free_ww = 0
    tot_tp_alerts = {m: 0 for m in methods}
    tot_all_alerts = {m: 0 for m in methods}

    # Metrik mutu & dual-track khusus C
    ww_total = N_SEEDS * N_WARDS * W_TEST
    c_limited_only = 0
    c_dual_parallel = 0
    c_data_review_ww = int(data_review_test.sum())
    c_unique_quality_episodes = 0
    c_gate_pass_ww = int(G_test.sum())
    sentinel_total = int(sentinel_test.sum())
    sentinel_caught = {"C": 0, "C_NoBypass": 0, "A": 0}

    for s in range(N_SEEDS):
        s_ev_n = 0
        s_hits = {m: 0 for m in methods}
        s_fa = {m: 0 for m in methods}
        s_free = 0

        for w in range(N_WARDS):
            t0, t1 = int(event_windows[s, w, 0]), int(event_windows[s, w, 1])
            in_ev = np.zeros(W_TEST, dtype=bool)
            if t0 >= 0:
                in_ev[t0 : t1 + 1] = True
                s_ev_n += 1
            free_mask = ~in_ev
            s_free += int(free_mask.sum())
            tot_free_ww += int(free_mask.sum())

            n_w = n_test[s, w]
            x_w = x_test[s, w]
            g_w = G_test[s, w]
            sent_w = sentinel_test[s, w]

            al = {}
            al["A"] = eval_stream_count_method(x_w, kA)
            al["B"], _, _ = eval_stream_cusum(n_w, x_w, float(p0_est[s, w]), float(p1_est[s, w]), h_B)
            al["C"], _, _ = eval_stream_cusum(
                n_w, x_w, float(p0_est[s, w]), float(p1_est[s, w]), h_B, g_series=g_w, sentinel_series=sent_w, suppress_on_bad_gate=False
            )
            al["C_Strict"], _, _ = eval_stream_cusum(
                n_w, x_w, float(p0_est[s, w]), float(p1_est[s, w]), h_strict, g_series=g_w, sentinel_series=sent_w, suppress_on_bad_gate=False
            )
            al["C_NoBypass"], _, _ = eval_stream_cusum(
                n_w, x_w, float(p0_est[s, w]), float(p1_est[s, w]), h_B, g_series=g_w, sentinel_series=sent_w, suppress_on_bad_gate=True
            )
            if x_test_raw_dup is not None:
                al["A_NoDedup"] = eval_stream_count_method(x_test_raw_dup[s, w], kA)
                al["B_NoDedup"], _, _ = eval_stream_cusum(
                    np.maximum(n_w, x_test_raw_dup[s, w]),
                    x_test_raw_dup[s, w],
                    float(p0_est[s, w]),
                    float(p1_est[s, w]),
                    h_B,
                )

            # Hitung status paralel C & episode mutu unik (minggu berurutan digabung = 1 episode)
            c_al = al["C"]
            dr_w = data_review_test[s, w]
            c_dual_parallel += int(np.sum(c_al & dr_w))
            c_limited_only += int(np.sum((~c_al) & (~g_w)))
            c_unique_quality_episodes += int(np.sum(dr_w & np.concatenate(([True], ~dr_w[:-1]))))

            if sent_w.any():
                sentinel_caught["C"] += int(np.sum(c_al & sent_w))
                sentinel_caught["C_NoBypass"] += int(np.sum(al["C_NoBypass"] & sent_w))
                sentinel_caught["A"] += int(np.sum(al["A"] & sent_w))

            in_prim = np.zeros(W_TEST, dtype=bool)
            if primary_windows is not None and int(primary_windows[s, w, 0]) >= 0:
                p0_w, p1_w = int(primary_windows[s, w, 0]), int(primary_windows[s, w, 1])
                in_prim[p0_w : p1_w + 1] = True

            for m in methods:
                am = al[m]
                fa_mask = am & free_mask
                fa_cnt = int(np.sum(fa_mask))
                s_fa[m] += fa_cnt
                tot_fa[m] += fa_cnt
                tot_fa_flagged[m] += int(np.sum(fa_mask & dr_w))
                tot_fa_unflagged[m] += int(np.sum(fa_mask & (~dr_w)))
                tot_all_alerts[m] += int(am.sum())

                if t0 >= 0:
                    ev_idxs = np.where(am & in_ev)[0]
                    hit = len(ev_idxs) > 0
                    ev_hit_vec[m].append(hit)
                    if primary_windows is not None:
                        ev_hit_primary[m].append(bool(np.any(am & in_prim)))
                    if hit:
                        s_hits[m] += 1
                        tot_tp_alerts[m] += int(len(ev_idxs))
                        delays[m].append(int(ev_idxs[0] - t0))

        for m in methods:
            if s_ev_n > 0:
                seed_rec[m][s] = 100.0 * s_hits[m] / s_ev_n
            seed_fa100[m][s] = 100.0 * s_fa[m] / max(1, s_free)

    rng_boot = np.random.default_rng(SEED_BASE + 9999)
    res_methods = {}
    for m in methods:
        fa_mean, fa_lo, fa_hi = bootstrap_ci_mean(seed_fa100[m], rng_boot)
        entry = {
            "false_alerts": int(tot_fa[m]),
            "fa_with_quality_flag": int(tot_fa_flagged[m]),
            "fa_without_quality_flag": int(tot_fa_unflagged[m]),
            "fa_flagged_pct": round(100.0 * tot_fa_flagged[m] / max(1, tot_fa[m]), 2) if tot_fa[m] > 0 else 0.0,
            "free_ward_weeks": int(tot_free_ww),
            "fa_per_100_ww": round(100.0 * tot_fa[m] / max(1, tot_free_ww), 4),
            "fa_per_100_ci95": [round(fa_lo, 4), round(fa_hi, 4)],
            "total_alerts": int(tot_all_alerts[m]),
        }
        if has_events:
            hits = int(sum(ev_hit_vec[m]))
            rec_mean, rec_lo, rec_hi = bootstrap_ci_mean(seed_rec[m], rng_boot)
            prec = 100.0 * tot_tp_alerts[m] / max(1, tot_all_alerts[m])
            med_d = float(np.median(delays[m])) if delays[m] else None
            iqr_d = (
                [float(np.percentile(delays[m], 25)), float(np.percentile(delays[m], 75))]
                if delays[m]
                else None
            )
            entry.update(
                {
                    "events_detected": hits,
                    "events_missed": int(total_events - hits),
                    "events_total": int(total_events),
                    "recall_pct": round(100.0 * hits / total_events, 2),
                    "recall_ci95": [round(rec_lo, 2), round(rec_hi, 2)],
                    "precision_pct": round(prec, 2),
                    "median_delay_detected_w": med_d,
                    "iqr_delay_detected_w": iqr_d,
                }
            )
            if primary_windows is not None:
                p_hits = int(sum(ev_hit_primary[m]))
                entry["events_detected_primary_window"] = p_hits
                entry["recall_primary_window_pct"] = round(100.0 * p_hits / total_events, 2)
        res_methods[m] = entry

    comparisons = {}
    if has_events:
        diff_ca, lo_ca, hi_ca = bootstrap_ci_diff(seed_rec["A"], seed_rec["C"], rng_boot)
        comparisons["C_vs_A_recall_pp"] = {
            "diff_pp": round(diff_ca, 2),
            "ci95": [round(lo_ca, 2), round(hi_ca, 2)],
            "mcnemar": mcnemar_test(ev_hit_vec["A"], ev_hit_vec["C"]),
        }
        diff_cnb, lo_cnb, hi_cnb = bootstrap_ci_diff(seed_rec["C_NoBypass"], seed_rec["C"], rng_boot)
        comparisons["C_vs_C_NoBypass_recall_pp"] = {
            "diff_pp": round(diff_cnb, 2),
            "ci95": [round(lo_cnb, 2), round(hi_cnb, 2)],
            "mcnemar": mcnemar_test(ev_hit_vec["C_NoBypass"], ev_hit_vec["C"]),
        }
        diff_csa, lo_csa, hi_csa = bootstrap_ci_diff(seed_rec["A"], seed_rec["C_Strict"], rng_boot)
        comparisons["C_Strict_vs_A_recall_pp"] = {
            "diff_pp": round(diff_csa, 2),
            "ci95": [round(lo_csa, 2), round(hi_csa, 2)],
            "mcnemar": mcnemar_test(ev_hit_vec["A"], ev_hit_vec["C_Strict"]),
        }

    return {
        "scenario": name,
        "ward_weeks_total": int(ww_total),
        "events_total": int(total_events),
        "quality_summary": {
            "gate_pass_ww": c_gate_pass_ww,
            "coverage_routine_pct": round(100.0 * c_gate_pass_ww / ww_total, 2),
            "data_review_ww": c_data_review_ww,
            "data_review_per_100_ww": round(100.0 * c_data_review_ww / ww_total, 2),
            "unique_quality_episodes": int(c_unique_quality_episodes),
            "limited_evidence_only_ww": int(c_limited_only),
            "dual_parallel_ww": int(c_dual_parallel),
            "sentinel_total": sentinel_total,
            "sentinel_caught": sentinel_caught,
        },
        "methods": res_methods,
        "comparisons": comparisons,
    }


# ---------------------------------------------------------------------------
# SIMULASI ANTREAN SLA & ESKALASI TERTUTUP (S9)
# ---------------------------------------------------------------------------
def simulate_queue_sla(rng, n_tasks=1666):
    """
    Simulasi dinamika penerimaan & penyelesaian tugas tertutup (closed-loop):
    - Peluang petugas utama (ATLM/PPI primer) tak tersedia saat notifikasi awal = 60%.
    - Jika primer tersedia: waktu ack ~ LogNormal(med=0,45 jam), durasi triase/tindak lanjut ~ Gamma(med=1,4 jam).
    - Jika primer tak tersedia: menunggu sampai ambang eskalasi theta_esc tercapai, lalu dialihkan ke petugas cadangan
      (waktu respons cadangan ~ LogNormal(med=0,55 jam), durasi triase ~ Gamma(med=1,5 jam)).
    - Tiga kebijakan diuji berpasangan (paired draws):
      * K1: Reaktif 8,0 jam (eskalasi lambat / shift berikutnya)
      * K2: Eskalasi tepat di batas SLA 2,0 jam
      * K3: Eskalasi Pra-SLA Proaktif 0,75 jam (45 menit — inovasi SIRKUIT RESISTANSI)
    """
    primary_unavail = rng.random(n_tasks) < 0.60
    t_ack_prim = rng.lognormal(mean=math.log(0.45), sigma=0.45, size=n_tasks)
    t_ack_back = rng.lognormal(mean=math.log(0.55), sigma=0.40, size=n_tasks)
    t_work_prim = rng.gamma(shape=3.0, scale=0.48, size=n_tasks)
    t_work_back = rng.gamma(shape=3.0, scale=0.52, size=n_tasks)

    policies = [
        ("K1_Reaktif_8h", 8.0),
        ("K2_BatasSLA_2h", 2.0),
        ("K3_PraSLA_0.75h", 0.75),
    ]
    out = {}
    for pname, theta in policies:
        # Jika primer tersedia tapi sangat lambat melewati theta, cadangan ikut dipanggil
        escalated = primary_unavail | (t_ack_prim > theta)
        t_ack = np.where(primary_unavail, theta + t_ack_back, np.minimum(t_ack_prim, theta + t_ack_back))
        t_work = np.where(escalated, t_work_back, t_work_prim)
        t_disp = t_ack + t_work

        ov_ack_2h = int(np.sum(t_ack > 2.0))
        ov_disp_4h = int(np.sum(t_disp > 4.0))
        esc_cnt = int(np.sum(escalated))
        false_esc_cnt = int(np.sum((~primary_unavail) & (t_ack_prim > theta)))

        out[pname] = {
            "escalation_trigger_h": theta,
            "n_tasks": int(n_tasks),
            "median_ack_h": round(float(np.median(t_ack)), 2),
            "p90_ack_h": round(float(np.percentile(t_ack, 90)), 2),
            "overdue_ack_gt_2h": ov_ack_2h,
            "overdue_ack_gt_2h_pct": round(100.0 * ov_ack_2h / n_tasks, 2),
            "median_disp_h": round(float(np.median(t_disp)), 2),
            "p90_disp_h": round(float(np.percentile(t_disp, 90)), 2),
            "unresolved_gt_4h": ov_disp_4h,
            "unresolved_gt_4h_pct": round(100.0 * ov_disp_4h / n_tasks, 2),
            "backup_escalations": esc_cnt,
            "backup_escalations_pct": round(100.0 * esc_cnt / n_tasks, 2),
            "premature_backup_pings": false_esc_cnt,
            "premature_backup_pings_pct": round(100.0 * false_esc_cnt / n_tasks, 2),
        }
    return out


# ---------------------------------------------------------------------------
# ANALISIS BODE DOMAIN-Z PENAPIS BEBAN KERJA
# ---------------------------------------------------------------------------
def compute_bode_analysis():
    """
    y_t = alpha * u_t + (1 - alpha) * y_{t-1}
    H(e^{j*2*pi*f}) = alpha / (1 - (1 - alpha) * e^{-j*2*pi*f}), f in (0, 0.5] siklus/minggu.
    Pada f = 0,25 siklus/minggu (periode T = 4 minggu) & alpha = 0,25:
    |H| = 0,25 / sqrt(1 + 0,75^2) = 0,25 / 1,25 = 0,2000 (-13,9794 dB)
    phase = -arctan(0,75) = -36,8699 deg (delay 0,4097 minggu)
    """
    freqs = np.logspace(np.log10(0.01), np.log10(0.5), 250)
    results = {}
    for alpha in (0.25, 0.50, 1.00):
        a = 1.0 - alpha
        w = 2.0 * np.pi * freqs
        H = alpha / (1.0 - a * np.exp(-1j * w))
        mag = np.abs(H)
        mag_db = 20.0 * np.log10(mag)
        phase_deg = np.degrees(np.angle(H))

        # Nilai eksak pada T = 4 minggu (f = 0,25) dan T = 6 minggu (f = 1/6)
        checkpoints = {}
        for T_w in (4, 6, 8):
            f_c = 1.0 / T_w
            Hc = alpha / (1.0 - a * np.exp(-1j * 2.0 * np.pi * f_c))
            mc = float(np.abs(Hc))
            ph = float(np.degrees(np.angle(Hc)))
            lag_w = (-ph / 360.0) * T_w
            checkpoints[f"T_{T_w}w"] = {
                "freq_cpw": round(f_c, 6),
                "amplitude_ratio": round(mc, 6),
                "amplitude_pct": round(100.0 * mc, 2),
                "magnitude_db": round(20.0 * math.log10(mc), 4),
                "phase_deg": round(ph, 4),
                "phase_lag_weeks": round(lag_w, 4),
            }
        # Frekuensi cutoff -3 dB (di mana |H|^2 = 0.5)
        if alpha < 1.0:
            cos_wc = (1.0 + a * a - 2.0 * alpha * alpha) / (2.0 * a)
            f_3db = math.acos(max(-1.0, min(1.0, cos_wc))) / (2.0 * math.pi)
        else:
            f_3db = 0.5

        results[f"alpha_{alpha:.2f}"] = {
            "alpha": alpha,
            "cutoff_3db_cpw": round(f_3db, 4),
            "cutoff_3db_period_w": round(1.0 / f_3db, 2) if f_3db > 0 else None,
            "checkpoints": checkpoints,
        }
    return results


# ---------------------------------------------------------------------------
# 12 UJI BATAS DOMAIN & VEKTOR PARITAS PYTHON-JS
# ---------------------------------------------------------------------------
def run_domain_unit_tests():
    tests = [
        ("T01_Normal_Stabil", dict(n_t=30, x_t=3, p0=0.10, p1=0.25, h=4.0, s_prev=0.0, q_t=0.98, cov_t=1.0, lag_t=4.0, sentinel=False),
         lambda r: r["valid_input"] and r["signal_track"] == "TIDAK_ADA_SINYAL" and r["quality_track"] == "MUTU_MEMADAI"),
        ("T02_Paradoks_6_per_60", dict(n_t=60, x_t=6, p0=0.10, p1=0.25, h=4.0, s_prev=2.0, q_t=0.98, cov_t=1.0, lag_t=4.0, sentinel=False),
         lambda r: r["valid_input"] and r["S_t"] == 0.0 and r["signal_track"] == "TIDAK_ADA_SINYAL"),
        ("T03_Paradoks_6_per_30_Pekan1", dict(n_t=30, x_t=6, p0=0.10, p1=0.25, h=4.0, s_prev=2.0, q_t=0.98, cov_t=1.0, lag_t=4.0, sentinel=False),
         lambda r: r["valid_input"] and abs(r["L_t"] - 1.122027) < 1e-5 and abs(r["S_t"] - 3.122027) < 1e-5 and r["signal_track"] == "TIDAK_ADA_SINYAL"),
        ("T04_Paradoks_6_per_30_Pekan2_Alert", dict(n_t=30, x_t=6, p0=0.10, p1=0.25, h=4.0, s_prev=3.122027, q_t=0.98, cov_t=1.0, lag_t=4.0, sentinel=False),
         lambda r: r["valid_input"] and r["S_t"] >= 4.0 and r["signal_track"] == "REVIEW_PRIORITAS" and r["alert_triggered"]),
        ("T05_N_Nol_Tidak_Jadi_0_Persen", dict(n_t=0, x_t=0, p0=0.10, p1=0.25, h=4.0, s_prev=2.5, q_t=0.0, cov_t=0.0, lag_t=36.0, sentinel=False),
         lambda r: r["valid_input"] and r["p_t"] is None and r["S_t"] == 2.5 and r["signal_track"] == "BUKTI_TERBATAS" and r["quality_track"] == "DATA_REVIEW"),
        ("T06_Sentinel_Saat_Blackout_Paralel", dict(n_t=0, x_t=0, p0=0.10, p1=0.25, h=4.0, s_prev=0.0, q_t=0.0, cov_t=0.0, lag_t=48.0, sentinel=True),
         lambda r: r["valid_input"] and r["signal_track"] == "REVIEW_PRIORITAS" and r["quality_track"] == "DATA_REVIEW" and r["alert_triggered"]),
        ("T07_Exact_Threshold_Boundary", dict(n_t=30, x_t=6, p0=0.10, p1=0.25, h=3.122027, s_prev=2.0, q_t=0.90, cov_t=0.95, lag_t=24.0, sentinel=False),
         lambda r: r["valid_input"] and r["G_t"] is True and r["stat_signal"] is True and r["signal_track"] == "REVIEW_PRIORITAS"),
        ("T08_Vol_Drop_MNAR_Warning", dict(n_t=25, x_t=7, p0=0.10, p1=0.25, h=4.0, s_prev=1.5, q_t=0.95, cov_t=1.0, lag_t=6.0, sentinel=False, vol_ratio=0.52),
         lambda r: r["valid_input"] and r["G_t"] is True and r["quality_track"] == "DATA_REVIEW" and r["gate_flags"]["vol_anomaly"] is True),
        ("T09_Guard_X_Greater_Than_N", dict(n_t=10, x_t=12, p0=0.10, p1=0.25, h=4.0, s_prev=1.0, q_t=1.0, cov_t=1.0, lag_t=2.0, sentinel=False),
         lambda r: (not r["valid_input"]) and r["error"] == "INVALID_OBSERVATION_BOUNDS"),
        ("T10_Guard_P1_LE_P0", dict(n_t=30, x_t=5, p0=0.25, p1=0.20, h=4.0, s_prev=1.0, q_t=1.0, cov_t=1.0, lag_t=2.0, sentinel=False),
         lambda r: (not r["valid_input"]) and r["error"] == "INVALID_PARAM_DOMAIN"),
        ("T11_Guard_NaN_Input", dict(n_t=30, x_t=5, p0=0.10, p1=0.25, h=4.0, s_prev=float("nan"), q_t=1.0, cov_t=1.0, lag_t=2.0, sentinel=False),
         lambda r: (not r["valid_input"]) and r["error"] == "INVALID_NUMERIC_NAN_INF"),
        ("T12_Endemic_High_Baseline_70_to_85", dict(n_t=30, x_t=26, p0=0.70, p1=0.85, h=4.0, s_prev=2.5, q_t=0.96, cov_t=0.98, lag_t=8.0, sentinel=False),
         lambda r: r["valid_input"] and r["L_t"] > 1.5 and r["signal_track"] == "REVIEW_PRIORITAS" and r["quality_track"] == "MUTU_MEMADAI"),
    ]
    passed = 0
    vectors = []
    for tname, inp, pred in tests:
        res = safe_sirkuit_step(**inp)
        ok = bool(pred(res))
        if ok:
            passed += 1
        # Simpan vektor yang bebas NaN untuk uji paritas JS
        if tname != "T11_Guard_NaN_Input":
            vectors.append({"id": tname, "input": inp, "expected": res})
    return {"passed": passed, "total": len(tests), "all_passed": passed == len(tests), "parity_vectors": vectors}


# ---------------------------------------------------------------------------
# EKSEKUSI UTAMA
# ---------------------------------------------------------------------------
def main():
    print(f"[SIRKUIT RESISTANSI] Running 300-seed paired Monte Carlo suite (Python {platform.python_version()})...")
    rng_cal = np.random.default_rng(SEED_BASE)
    n_base, x_base, n_cal, x_cal = generate_base_and_cal(rng_cal, p0_true=0.10, lam_n=30.0)
    cal_std = calibrate_thresholds(n_base, x_base, n_cal, x_cal, p1_delta=0.15, fa_budget=1.00, fa_strict=0.60)
    print("  Calibrated std (p0~0.10):", {k: v for k, v in cal_std.items() if not isinstance(v, np.ndarray)})

    # Kalibrasi skenario endemik tinggi S10 (p0 = 0.70 -> 0.85)
    rng_end = np.random.default_rng(SEED_BASE + 1000)
    nb_e, xb_e, nc_e, xc_e = generate_base_and_cal(rng_end, p0_true=0.70, lam_n=30.0)
    cal_end = calibrate_thresholds(nb_e, xb_e, nc_e, xc_e, p1_delta=0.15, fa_budget=1.00, fa_strict=0.60)
    print("  Calibrated endemic (p0~0.70):", {k: v for k, v in cal_end.items() if not isinstance(v, np.ndarray)})

    no_ev = np.full((N_SEEDS, N_WARDS, 2), -1, dtype=int)
    ones_q = np.full((N_SEEDS, N_WARDS, W_TEST), 0.97)
    ones_c = np.full((N_SEEDS, N_WARDS, W_TEST), 1.00)
    low_lag = np.full((N_SEEDS, N_WARDS, W_TEST), 5.0)
    no_sent = np.zeros((N_SEEDS, N_WARDS, W_TEST), dtype=bool)

    scenarios = {}

    # S0: Stabil (dengan jitter mutu realistis 6% minggu punya n<20 atau lag ringan)
    rng = np.random.default_rng(SEED_BASE + 10)
    n_s0 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    x_s0 = rng.binomial(n_s0, 0.10)
    q_s0 = np.clip(rng.normal(0.96, 0.03, size=(N_SEEDS, N_WARDS, W_TEST)), 0.80, 1.0)
    lag_s0 = rng.gamma(shape=2.5, scale=2.5, size=(N_SEEDS, N_WARDS, W_TEST))
    scenarios["S0_Stabil"] = evaluate_scenario("S0_Stabil", n_s0, x_s0, q_s0, ones_c, lag_s0, no_sent, no_ev, cal_std)

    # S1: Lonjakan tajam (p: 0.10 -> 0.30 selama 4 minggu, mulai t=20..23)
    rng = np.random.default_rng(SEED_BASE + 11)
    n_s1 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    p_s1 = np.full((N_SEEDS, N_WARDS, W_TEST), 0.10)
    p_s1[:, :, 20:24] = 0.30
    x_s1 = rng.binomial(n_s1, p_s1)
    ev_s1 = np.tile(np.array([20, 25]), (N_SEEDS, N_WARDS, 1))
    scenarios["S1_Lonjakan_Tajam"] = evaluate_scenario("S1_Lonjakan_Tajam", n_s1, x_s1, ones_q, ones_c, low_lag, no_sent, ev_s1, cal_std)

    # S2: Lonjakan bertahap / Creeping surge (p: 0.10 -> 0.25 linear 6 minggu t=18..23)
    rng = np.random.default_rng(SEED_BASE + 12)
    n_s2 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    p_s2 = np.full((N_SEEDS, N_WARDS, W_TEST), 0.10)
    ramp = np.linspace(0.125, 0.25, 6)
    p_s2[:, :, 18:24] = ramp
    x_s2 = rng.binomial(n_s2, p_s2)
    ev_s2 = np.tile(np.array([18, 25]), (N_SEEDS, N_WARDS, 1))
    scenarios["S2_Lonjakan_Bertahap"] = evaluate_scenario("S2_Lonjakan_Bertahap", n_s2, x_s2, ones_q, ones_c, low_lag, no_sent, ev_s2, cal_std)

    # S3: Ledakan duplikasi (+40% isolat ulang dari episode resistan yang sama tanpa kenaikan risiko sejati)
    rng = np.random.default_rng(SEED_BASE + 13)
    n_s3 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    x_s3_dedup = rng.binomial(n_s3, 0.10)
    dup_extra = rng.binomial(x_s3_dedup, 0.45)  # isolat ulang bila tidak dideduplikasi
    x_s3_raw = x_s3_dedup + dup_extra
    scenarios["S3_Duplikasi_Isolat"] = evaluate_scenario(
        "S3_Duplikasi_Isolat", n_s3, x_s3_dedup, ones_q, ones_c, low_lag, no_sent, no_ev, cal_std, x_test_raw_dup=x_s3_raw
    )

    # S4: Gangguan kiriman (2 minggu putus total t=18..19, lalu 4 minggu coverage 50% & lag 30 jam t=20..23 saat lonjakan 0.10->0.28!)
    rng = np.random.default_rng(SEED_BASE + 14)
    n_true_s4 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    p_s4 = np.full((N_SEEDS, N_WARDS, W_TEST), 0.10)
    p_s4[:, :, 18:24] = 0.28
    x_true_s4 = rng.binomial(n_true_s4, p_s4)

    n_obs_s4 = n_true_s4.copy()
    x_obs_s4 = x_true_s4.copy()
    cov_s4 = ones_c.copy()
    lag_s4 = low_lag.copy()
    # 2 minggu putus total
    n_obs_s4[:, :, 18:20] = 0
    x_obs_s4[:, :, 18:20] = 0
    cov_s4[:, :, 18:20] = 0.0
    lag_s4[:, :, 18:20] = 48.0
    # 4 minggu parsial 50% — pencuplikan tanpa pengembalian dari rekaman asal (0 <= x_obs <= x_true, 0 <= n_obs <= n_true)
    x_obs_s4[:, :, 20:24] = rng.binomial(x_true_s4[:, :, 20:24], 0.50)
    nonres_obs_s4 = rng.binomial(n_true_s4[:, :, 20:24] - x_true_s4[:, :, 20:24], 0.50)
    n_obs_s4[:, :, 20:24] = x_obs_s4[:, :, 20:24] + nonres_obs_s4
    s4_subset_violations = int(np.sum((x_obs_s4 > x_true_s4) | (n_obs_s4 > n_true_s4) | ((n_obs_s4 - x_obs_s4) > (n_true_s4 - x_true_s4))))
    assert s4_subset_violations == 0, f"S4 physical subset violation: {s4_subset_violations}"
    cov_s4[:, :, 20:24] = 0.50
    lag_s4[:, :, 20:24] = 30.0
    ev_s4_primary = np.tile(np.array([18, 23]), (N_SEEDS, N_WARDS, 1))
    ev_s4 = np.tile(np.array([18, 25]), (N_SEEDS, N_WARDS, 1))
    scenarios["S4_Gangguan_Kiriman"] = evaluate_scenario(
        "S4_Gangguan_Kiriman",
        n_obs_s4,
        x_obs_s4,
        ones_q,
        cov_s4,
        lag_s4,
        no_sent,
        ev_s4,
        cal_std,
        vol_ratio_test=n_obs_s4 / 30.0,
        primary_windows=ev_s4_primary,
    )
    scenarios["S4_Gangguan_Kiriman"]["physical_subset_violations"] = s4_subset_violations

    # S5: Volume kultur naik 2x (lam=60) tanpa perubahan proporsi p=0.10
    rng = np.random.default_rng(SEED_BASE + 15)
    n_s5 = rng.poisson(60.0, size=(N_SEEDS, N_WARDS, W_TEST))
    x_s5 = rng.binomial(n_s5, 0.10)
    scenarios["S5_Volume_2x_Stabil"] = evaluate_scenario(
        "S5_Volume_2x_Stabil", n_s5, x_s5, ones_q, ones_c, low_lag, no_sent, no_ev, cal_std, vol_ratio_test=n_s5 / 30.0
    )

    # S6: Bangsal kecil (n ~ Poisson(8), sering < n_min=20) + lonjakan halus
    rng = np.random.default_rng(SEED_BASE + 16)
    n_s6 = rng.poisson(8.0, size=(N_SEEDS, N_WARDS, W_TEST))
    p_s6 = np.full((N_SEEDS, N_WARDS, W_TEST), 0.10)
    p_s6[:, :, 20:26] = 0.30
    x_s6 = rng.binomial(n_s6, p_s6)
    ev_s6 = np.tile(np.array([20, 27]), (N_SEEDS, N_WARDS, 1))
    scenarios["S6_Bangsal_Kecil"] = evaluate_scenario("S6_Bangsal_Kecil", n_s6, x_s6, ones_q, ones_c, low_lag, no_sent, ev_s6, cal_std)

    # S7: Hilang tidak acak / MNAR (60% rekaman non-resistan hilang kelengkapannya di t=18..25 -> proporsi semu melonjak!)
    rng = np.random.default_rng(SEED_BASE + 17)
    n_true_s7 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    x_true_s7 = rng.binomial(n_true_s7, 0.10)
    nonres_s7 = n_true_s7 - x_true_s7
    nonres_kept = nonres_s7.copy()
    nonres_kept[:, :, 18:26] = rng.binomial(nonres_s7[:, :, 18:26], 0.40)  # 60% non-resistan hilang!
    n_obs_s7 = x_true_s7 + nonres_kept
    q_s7 = ones_q.copy()
    q_s7[:, :, 18:26] = np.divide(n_obs_s7[:, :, 18:26], np.maximum(1, n_true_s7[:, :, 18:26]))
    scenarios["S7_MNAR_Selektif"] = evaluate_scenario(
        "S7_MNAR_Selektif", n_obs_s7, x_true_s7, q_s7, ones_c, low_lag, no_sent, no_ev, cal_std, vol_ratio_test=n_obs_s7 / 30.0
    )

    # S8: Kejadian sentinel sintetis (1.200 kejadian, 1 per seed-ward pada t=22) saat kiriman putus total!
    rng = np.random.default_rng(SEED_BASE + 18)
    n_s8 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    x_s8 = rng.binomial(n_s8, 0.10)
    cov_s8 = ones_c.copy()
    lag_s8 = low_lag.copy()
    sent_s8 = np.zeros((N_SEEDS, N_WARDS, W_TEST), dtype=bool)
    n_s8[:, :, 21:24] = 0
    x_s8[:, :, 21:24] = 0
    cov_s8[:, :, 21:24] = 0.0
    lag_s8[:, :, 21:24] = 48.0
    sent_s8[:, :, 22] = True  # tepat di tengah blackout!
    ev_s8 = np.tile(np.array([22, 22]), (N_SEEDS, N_WARDS, 1))
    scenarios["S8_Sentinel_Blackout"] = evaluate_scenario(
        "S8_Sentinel_Blackout", n_s8, x_s8, ones_q, cov_s8, lag_s8, sent_s8, ev_s8, cal_std
    )

    # S9: Dinamika antrean SLA & Eskalasi Pra-SLA
    rng_q = np.random.default_rng(SEED_BASE + 19)
    queue_res = simulate_queue_sla(rng_q, n_tasks=1666)

    # S10: Endemik Tinggi Indonesia (p0=0.70 -> 0.85 bertahap 6 minggu, konteks 70,8% Kemenkes 2026)
    rng = np.random.default_rng(SEED_BASE + 20)
    n_s10 = rng.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
    p_s10 = np.full((N_SEEDS, N_WARDS, W_TEST), 0.70)
    p_s10[:, :, 18:24] = np.linspace(0.725, 0.85, 6)
    x_s10 = rng.binomial(n_s10, p_s10)
    ev_s10 = np.tile(np.array([18, 25]), (N_SEEDS, N_WARDS, 1))
    scenarios["S10_Endemik_Tinggi_70_85"] = evaluate_scenario(
        "S10_Endemik_Tinggi_70_85", n_s10, x_s10, ones_q, ones_c, low_lag, no_sent, ev_s10, cal_end
    )

    # Kurva Frontier Pareto pada S2 (h = 2.0 .. 7.0)
    pareto_s2 = []
    for hv in [2.5, 3.0, 3.5, cal_std["h_B"], 4.5, cal_std["h_strict"], 5.5, 6.0]:
        hits = 0
        fas = 0
        free_ww = 0
        for s in range(N_SEEDS):
            for w in range(N_WARDS):
                al, _, _ = eval_stream_cusum(n_s2[s, w], x_s2[s, w], float(cal_std["p0_est"][s, w]), float(cal_std["p1_est"][s, w]), hv)
                in_ev = np.zeros(W_TEST, dtype=bool)
                in_ev[18:26] = True
                if np.any(al & in_ev):
                    hits += 1
                fas += int(np.sum(al & (~in_ev)))
                free_ww += int(np.sum(~in_ev))
        pareto_s2.append({
            "h": round(float(hv), 2),
            "recall_pct": round(100.0 * hits / (N_SEEDS * N_WARDS), 2),
            "fa_per_100_ww": round(100.0 * fas / free_ww, 4),
        })

    # Rekam 1 lintasan representatif (seed=0, ward=0) untuk S2, S4, S7 guna visualisasi Lampiran 4 & Website!
    def build_trace(n_arr, x_arr, q_arr, c_arr, l_arr, p0_v, p1_v, h_v, sent_arr=None):
        rows = []
        s_val = 0.0
        for t in range(W_TEST):
            st = safe_sirkuit_step(
                int(n_arr[t]),
                int(x_arr[t]),
                p0_v,
                p1_v,
                h_v,
                s_val,
                float(q_arr[t]),
                float(c_arr[t]),
                float(l_arr[t]),
                bool(sent_arr[t]) if sent_arr is not None else False,
                vol_ratio=float(n_arr[t]) / 30.0,
            )
            rows.append({
                "week": t + 1,
                "n": int(n_arr[t]),
                "x": int(x_arr[t]),
                "p_pct": round(100.0 * st["p_t"], 2) if st["p_t"] is not None else None,
                "L": st["L_t"],
                "S": st["S_t"],
                "G": st["G_t"],
                "cov": round(float(c_arr[t]), 2),
                "q": round(float(q_arr[t]), 2),
                "lag": round(float(l_arr[t]), 1),
                "signal_track": st["signal_track"],
                "quality_track": st["quality_track"],
            })
            s_val = 0.0 if st["reset_next_s"] else st["S_t"]
        return rows

    p0_rep = float(cal_std["p0_est"][0, 0])
    p1_rep = float(cal_std["p1_est"][0, 0])
    traces = {
        "S2_rep": build_trace(n_s2[0, 0], x_s2[0, 0], ones_q[0, 0], ones_c[0, 0], low_lag[0, 0], p0_rep, p1_rep, cal_std["h_B"]),
        "S4_rep": build_trace(n_obs_s4[0, 0], x_obs_s4[0, 0], ones_q[0, 0], cov_s4[0, 0], lag_s4[0, 0], p0_rep, p1_rep, cal_std["h_B"]),
        "S7_rep": build_trace(n_obs_s7[0, 0], x_true_s7[0, 0], q_s7[0, 0], ones_c[0, 0], low_lag[0, 0], p0_rep, p1_rep, cal_std["h_B"]),
    }

    # Uji sensitivitas jendela deduplikasi (ilustratif 7 / 14 / 30 hari pada pola ulang pasien)
    rng_dd = np.random.default_rng(SEED_BASE + 21)
    dedup_sens = []
    for win_d, dup_rate in [(0, 0.45), (7, 0.14), (14, 0.03), (30, 0.005)]:
        n_d = rng_dd.poisson(30.0, size=(N_SEEDS, N_WARDS, W_TEST))
        x_true_d = rng_dd.binomial(n_d, 0.10)
        x_eff_d = x_true_d + rng_dd.binomial(x_true_d, dup_rate)
        fa_a, fa_c = 0, 0
        for s in range(N_SEEDS):
            for w in range(N_WARDS):
                fa_a += int(eval_stream_count_method(x_eff_d[s, w], cal_std["kA"]).sum())
                al_c, _, _ = eval_stream_cusum(
                    np.maximum(n_d[s, w], x_eff_d[s, w]), x_eff_d[s, w], float(cal_std["p0_est"][s, w]), float(cal_std["p1_est"][s, w]), cal_std["h_B"]
                )
                fa_c += int(al_c.sum())
        tot_ww = N_SEEDS * N_WARDS * W_TEST
        dedup_sens.append({
            "window_days": win_d,
            "residual_dup_rate": dup_rate,
            "A_fa_per_100": round(100.0 * fa_a / tot_ww, 3),
            "C_fa_per_100": round(100.0 * fa_c / tot_ww, 3),
        })

    # Analisis Bode & Uji Batas Domain
    bode = compute_bode_analysis()
    unit_tests = run_domain_unit_tests()

    # Model Ekonomi Sensitivitas (Tabel break-even)
    econ = []
    capex_with_srv = 31.9  # juta Rp
    capex_no_srv = 26.4    # juta Rp (24 jt + 10% kontingensi)
    opex_mo = 1.2          # juta Rp / bulan
    for wage_k in (75, 100, 125):
        for net_hrs in (10, 12, 15, 20, 25, 30, 40):
            val_mo = (net_hrs * wage_k) / 1000.0
            net_mo = val_mo - opex_mo
            net_yr = 12.0 * net_mo
            pb_srv = round(capex_with_srv / net_mo, 1) if net_mo > 0 else None
            pb_nosrv = round(capex_no_srv / net_mo, 1) if net_mo > 0 else None
            econ.append({
                "tariff_k_rp_per_h": wage_k,
                "net_hours_saved_per_mo": net_hrs,
                "gross_value_mo_m": round(val_mo, 2),
                "net_benefit_mo_m": round(net_mo, 2),
                "net_benefit_yr_m": round(net_yr, 2),
                "payback_months_with_server": pb_srv,
                "payback_months_no_server": pb_nosrv,
            })

    summary = {
        "meta": {
            "project": "SIRKUIT RESISTANSI — Verified Signal Instrument (VSI-01)",
            "competition": "JTLM National Competition 2027 (Subtema B)",
            "author": "Bimo Satrio (Universitas Brawijaya)",
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "seed_base": SEED_BASE,
            "n_seeds": N_SEEDS,
            "n_wards": N_WARDS,
            "weeks_split": {"baseline": W_BASE, "calibration": W_CAL, "test": W_TEST},
            "data_status": "SYNTHETIC_SIMULATION_ONLY_ZERO_PHI",
        },
        "calibration_std": {k: v for k, v in cal_std.items() if not isinstance(v, np.ndarray)},
        "calibration_endemic": {k: v for k, v in cal_end.items() if not isinstance(v, np.ndarray)},
        "scenarios": scenarios,
        "queue_sla_S9": queue_res,
        "pareto_S2": pareto_s2,
        "dedup_sensitivity": dedup_sens,
        "bode_analysis": bode,
        "domain_unit_tests": {k: v for k, v in unit_tests.items() if k != "parity_vectors"},
        "economics_sensitivity": econ,
        "representative_traces": traces,
    }

    # Ekspor JSON, CSV ringkasan, dan vektor paritas JS
    res_path = OUT_DIR / "results.json"
    res_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    parity_path = OUT_DIR / "parity_vectors.json"
    parity_path.write_text(json.dumps(unit_tests["parity_vectors"], indent=2), encoding="utf-8")

    # Ekspor CSV datar untuk audit independen
    flat_rows = []
    for sname, sdata in scenarios.items():
        for mname, mdata in sdata["methods"].items():
            row = {"scenario": sname, "method": mname}
            row.update({k: v for k, v in mdata.items() if not isinstance(v, list)})
            flat_rows.append(row)
    csv_path = OUT_DIR / "benchmark_summary.csv"
    pd.DataFrame(flat_rows).to_csv(csv_path, index=False)

    # Buat manifes SHA-256
    manifest = {}
    for fpath in [Path(__file__), res_path, parity_path, csv_path]:
        h = hashlib.sha256(fpath.read_bytes()).hexdigest()
        manifest[fpath.name] = {"bytes": fpath.stat().st_size, "sha256": h}
    (OUT_DIR / "MANIFEST_SHA256.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Sinkronkan otomatis assets/benchmark_data.js agar website 100% cocok dengan results.json
    web_js = OUT_DIR.parent / "assets" / "benchmark_data.js"
    web_payload = {
        "results": summary,
        "parity_vectors": unit_tests["parity_vectors"],
        "manifest": manifest,
    }
    web_js.write_text("window.SIRKUIT_DATA = " + json.dumps(web_payload, separators=(",", ":")) + ";\n", encoding="utf-8")

    # Cetak ringkasan eksekutif
    print("\n=== HASIL UTAMA SIMULASI (300 SEEDS x 4 BANGSAL = 62.400 MINGGU-BANGSAL) ===")
    for sname, sdata in scenarios.items():
        mA = sdata["methods"]["A"]
        mC = sdata["methods"]["C"]
        mNB = sdata["methods"]["C_NoBypass"]
        if sdata["events_total"] > 0:
            print(
                f"  {sname:24s} | A Rec={mA['recall_pct']:5.2f}% FA={mA['fa_per_100_ww']:.3f} | "
                f"C Rec={mC['recall_pct']:5.2f}% FA={mC['fa_per_100_ww']:.3f} | "
                f"C_NoBypass Rec={mNB['recall_pct']:5.2f}% | DR_ww={sdata['quality_summary']['data_review_ww']}"
            )
        else:
            extra = ""
            if "A_NoDedup" in sdata["methods"]:
                extra = f" | A_NoDedup FA={sdata['methods']['A_NoDedup']['fa_per_100_ww']:.3f} B_NoDedup FA={sdata['methods']['B_NoDedup']['fa_per_100_ww']:.3f}"
            print(
                f"  {sname:24s} | A FA={mA['fa_per_100_ww']:.3f} ({mA['false_alerts']}) | "
                f"C FA={mC['fa_per_100_ww']:.3f} ({mC['false_alerts']}) | DR_ww={sdata['quality_summary']['data_review_ww']}{extra}"
            )
    print("\n=== ANTREAN SLA (S9, N=1.666 TUGAS) ===")
    for k, v in queue_res.items():
        print(f"  {k:16s} | Ack>2h={v['overdue_ack_gt_2h']:4d} ({v['overdue_ack_gt_2h_pct']:5.2f}%) | Disp>4h={v['unresolved_gt_4h']:4d} ({v['unresolved_gt_4h_pct']:5.2f}%) | MedAck={v['median_ack_h']}h")
    print("\n=== BODE CHECK (alpha=0.25, T=4w) ===")
    print(" ", bode["alpha_0.25"]["checkpoints"]["T_4w"])
    print(f"\n=== DOMAIN UNIT TESTS: {unit_tests['passed']}/{unit_tests['total']} PASSED ===")


if __name__ == "__main__":
    main()
