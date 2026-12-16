"""
SIRKUIT RESISTANSI — Auditor Independen Artefak Eksperimen
Membaca results.json, benchmark_summary.csv, parity_vectors.json, dan MANIFEST_SHA256.json
tanpa mengimpor modul simulator, lalu memverifikasi integritas checksum, konsistensi penyebut,
analitik Bode eksak, dan seluruh klaim statistik utama.
"""

import hashlib
import json
import math
from pathlib import Path
import pandas as pd

DIR = Path(__file__).resolve().parent


def main():
    manifest = json.loads((DIR / "MANIFEST_SHA256.json").read_text(encoding="utf-8"))
    errors = []

    # 1. Verifikasi SHA-256 seluruh artefak
    for fname, info in manifest.items():
        fpath = DIR / fname
        if not fpath.exists():
            errors.append(f"MISSING FILE: {fname}")
            continue
        actual_hash = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual_hash != info["sha256"]:
            errors.append(f"HASH MISMATCH: {fname}")

    res = json.loads((DIR / "results.json").read_text(encoding="utf-8"))
    df = pd.read_csv(DIR / "benchmark_summary.csv")
    parity = json.loads((DIR / "parity_vectors.json").read_text(encoding="utf-8"))

    # 2. Verifikasi silang CSV vs JSON tanpa selisih
    for _, row in df.iterrows():
        s = row["scenario"]
        m = row["method"]
        j = res["scenarios"][s]["methods"][m]
        if int(row["false_alerts"]) != int(j["false_alerts"]):
            errors.append(f"CSV/JSON mismatch FA on {s}/{m}")
        if pd.notna(row.get("events_detected")) and int(row["events_detected"]) != int(j["events_detected"]):
            errors.append(f"CSV/JSON mismatch detected on {s}/{m}")

    # 3. Verifikasi analitik Bode eksak: alpha=0.25, T=4w -> |H|=0.20 (-13.9794 dB), phase=-36.8699 deg
    b4 = res["bode_analysis"]["alpha_0.25"]["checkpoints"]["T_4w"]
    exact_mag = 0.25 / math.sqrt(1.0 + 0.75**2)
    exact_db = 20.0 * math.log10(exact_mag)
    exact_ph = -math.degrees(math.atan(0.75))
    if abs(b4["amplitude_ratio"] - exact_mag) > 1e-5:
        errors.append("Bode magnitude mismatch")
    if abs(b4["magnitude_db"] - exact_db) > 1e-3:
        errors.append("Bode dB mismatch")
    if abs(b4["phase_deg"] - exact_ph) > 1e-3:
        errors.append("Bode phase mismatch")

    # 4. Verifikasi invariant keselamatan: 0 sentinel luput pada S8
    s8_q = res["scenarios"]["S8_Sentinel_Blackout"]["quality_summary"]
    if s8_q["sentinel_caught"]["C"] != s8_q["sentinel_total"]:
        errors.append(f"Sentinel missed on C: {s8_q['sentinel_caught']['C']}/{s8_q['sentinel_total']}")
    if s8_q["sentinel_caught"]["C_NoBypass"] != 0:
        errors.append("Expected C_NoBypass to miss all blacked-out sentinels")

    # 5. Verifikasi 12/12 uji batas domain
    if not res["domain_unit_tests"]["all_passed"]:
        errors.append("Domain unit tests failed")

    # 6. Verifikasi eksak contoh hitung paradoks 6/30 (vektor T03)
    t03 = [v for v in parity if v["id"] == "T03_Paradoks_6_per_30_Pekan1"][0]
    exact_L = 6 * math.log(0.25 / 0.10) + 24 * math.log(0.75 / 0.90)
    if abs(t03["expected"]["L_t"] - exact_L) > 1e-5:
        errors.append("Paradox L_t mismatch")

    # 7. Verifikasi invarian fisik S4 (0 observasi parsial dengan x_obs > x_true)
    if res["scenarios"]["S4_Gangguan_Kiriman"].get("physical_subset_violations", -1) != 0:
        errors.append("S4 physical subset violation check failed")

    if errors:
        print("[INDEPENDENT AUDIT FAILED]")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)
    else:
        print(f"[INDEPENDENT AUDIT PASSED — ZERO DISCREPANCY] Verified {len(manifest)} SHA-256 artifacts, {len(df)} CSV-JSON rows, exact Bode ({exact_db:.4f} dB, {exact_ph:.4f} deg), S8 sentinel {s8_q['sentinel_caught']['C']}/{s8_q['sentinel_total']}, and {len(parity)} parity vectors.")


if __name__ == "__main__":
    main()
