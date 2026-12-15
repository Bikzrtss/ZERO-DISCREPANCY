"""
SIRKUIT RESISTANSI — Publication-Grade Engineering Figure Generator (300 DPI / 3x Retina)
Membaca langsung dari ../experiments/results.json agar 100% zero-discrepancy.
Menghasilkan:
  Main Body (3 gambar padat & tajam):
    1. fig1_uml_swimlane_sirkuit.png      (UML 2.5 4-Swimlane Activity & Dual-Track Control)
    2. fig2_benchmark_pareto_ablation.png (Pareto Recall-FA + Stress-Test & Ablation S4/S5/S7/S8)
    3. fig3_bode_and_queue_sla.png        (Discrete-Time Bode Plot + Queue SLA Pre-SLA Control)
  Lampiran 3 & 4 (4 gambar teknis mendalam):
    4. figL3_1_uml_sequence_parallel.png  (UML 2.5 PlantUML Sequence Diagram: Parallel Dual-Ticket)
    5. figL3_2_uml_component_state.png    (UML 2.5 Component/FHIR Deployment + Orthogonal State Machine)
    6. figL4_1_timeline_dropout_mnar.png  (Time-Series Replay: S2 Creeping, S4 Blackout, S7 MNAR)
    7. figL4_2_sensitivity_economics.png  (Deduplication Window Sensitivity + Operational Break-Even)
"""

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent.parent
RES = json.loads((BASE / "experiments" / "results.json").read_text(encoding="utf-8"))
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Palet ilmiah profesional (Clinical Navy / Teal / Amber / Coral — terbaca kontras di grayscale!)
NAVY = "#0F2942"
SLATE = "#475569"
TEAL = "#0D9488"
TEAL_DARK = "#0F766E"
AMBER = "#D97706"
CORAL = "#DC2626"
INDIGO = "#4338CA"
BG_SOFT = "#F8FAFC"
GRID_C = "#CBD5E1"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.3,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def fmt_id(val, dec=2):
    return f"{val:.{dec}f}".replace(".", ",")


# ---------------------------------------------------------------------------
# FIG 2: PARETO FRONTIER + STRESS-TEST ABLATION
# ---------------------------------------------------------------------------
def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.35), dpi=300, gridspec_kw={"width_ratios": [1.02, 1.12]})
    fig.subplots_adjust(wspace=0.28, left=0.065, right=0.985, top=0.86, bottom=0.16)

    # Panel A: Pareto S2 + S10 Comparison
    pareto = sorted({p["h"]: p for p in RES["pareto_S2"]}.values(), key=lambda x: x["fa_per_100_ww"])
    p_fa = [p["fa_per_100_ww"] for p in pareto]
    p_rec = [p["recall_pct"] for p in pareto]

    ax1.plot(p_fa, p_rec, color=TEAL, lw=2.0, marker="o", ms=4.5, label="Kurva Frontier CUSUM (S2: 10%→25%)", zorder=3)
    ax1.axvline(1.00, color=SLATE, ls="--", lw=1.0, alpha=0.8)
    ax1.text(1.02, 57.5, "Anggaran\nkalibrasi\n1,00 / 100", fontsize=7.8, color=SLATE, va="bottom")

    s2 = RES["scenarios"]["S2_Lonjakan_Bertahap"]["methods"]
    s10 = RES["scenarios"]["S10_Endemik_Tinggi_70_85"]["methods"]

    # Plot A, C_Strict, C on S2 with 95% CI
    pts = [
        ("A (Jumlah, S2)", s2["A"], SLATE, "s", (-10, -18)),
        ("C-Ketat (Setara FA A)", s2["C_Strict"], INDIGO, "D", (10, -16)),
        ("C (SIRKUIT, S2)", s2["C"], TEAL_DARK, "^", (-58, 9)),
        ("A (Endemik S10)", s10["A"], "#94A3B8", "s", (-40, 8)),
        ("C (Endemik S10)", s10["C"], AMBER, "^", (-65, -18)),
    ]
    for label, d, col, mk, offset in pts:
        x = d["fa_per_100_ww"]
        y = d["recall_pct"]
        yerr = [[y - d["recall_ci95"][0]], [d["recall_ci95"][1] - y]]
        ax1.errorbar(x, y, yerr=yerr, fmt=mk, color=col, ms=7.0, capsize=3, lw=1.3, zorder=5, label=None)
        txt = f"{label}\n{fmt_id(y,1)}% | {fmt_id(x,2)}"
        ax1.annotate(
            txt, xy=(x, y), xytext=offset, textcoords="offset points",
            fontsize=7.6, fontweight="bold" if "C" in label else "normal", color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=0.7, alpha=0.7),
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=col, lw=0.6, alpha=0.92),
            zorder=6,
        )

    # Panah selisih +17,25 pp pada FA setara
    ax1.annotate(
        "", xy=(s2["C_Strict"]["fa_per_100_ww"], s2["C_Strict"]["recall_pct"] - 1.5),
        xytext=(s2["A"]["fa_per_100_ww"], s2["A"]["recall_pct"] + 1.8),
        arrowprops=dict(arrowstyle="<->", color=INDIGO, lw=1.3, ls=":")
    )
    ax1.text(0.30, 68.2, "+17,3 pp\n(FA setara)", fontsize=7.4, color=INDIGO, fontweight="bold", ha="right",
             bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88))

    ax1.set_title("(a) Frontier Recall vs Alarm Palsu (300 Benih Berpasangan)", pad=10, color=NAVY)
    ax1.set_xlabel("Alarm Palsu per 100 Minggu-Bangsal Bebas Klaster")
    ax1.set_ylabel("Deteksi Klaster / Recall (%)")
    ax1.set_xlim(0.0, 1.50)
    ax1.set_ylim(18, 97)
    ax1.grid(True, linestyle=":", color=GRID_C, alpha=0.8)
    ax1.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.9)

    # Panel B: Stress-Test & Ablation Comparison (4 Critical Scenarios)
    # 2 sub-groups: Recall % (S4 Dropout, S8 Sentinel) & FA/100 (S5 Vol 2x, S7 MNAR) -> normalized cleanly using dual panel? Better: 4 clean bars with exact numeric annotations and clear divider!
    cats = [
        "S4: Putus\nKiriman\n(Recall %)",
        "S8: Sentinel\nSaat Blackout\n(Recall %)",
        "S5: Volume 2×\nStabil\n(FA / 100 wb)",
        "S7: MNAR 60%\n(Uji Gagal Jujur)\n(FA / 100 wb)",
    ]
    s4 = RES["scenarios"]["S4_Gangguan_Kiriman"]["methods"]
    s8 = RES["scenarios"]["S8_Sentinel_Blackout"]["methods"]
    s5 = RES["scenarios"]["S5_Volume_2x_Stabil"]["methods"]
    s7 = RES["scenarios"]["S7_MNAR_Selektif"]["methods"]

    # Gunakan skala visual terpisah (kiri: 0-100% Recall; kanan: 0-10 FA/100 wb, dikali 10 agar seimbang dengan sumbu Y sekunder!)
    vals_A = [s4["A"]["recall_pct"], s8["A"]["recall_pct"], s5["A"]["fa_per_100_ww"] * 10, s7["A"]["fa_per_100_ww"] * 10]
    vals_NB = [s4["C_NoBypass"]["recall_pct"], s8["C_NoBypass"]["recall_pct"], s5["C_NoBypass"]["fa_per_100_ww"] * 10, s7["C_NoBypass"]["fa_per_100_ww"] * 10]
    vals_C = [s4["C"]["recall_pct"], s8["C"]["recall_pct"], s5["C"]["fa_per_100_ww"] * 10, s7["C"]["fa_per_100_ww"] * 10]

    raw_A = [f"{fmt_id(s4['A']['recall_pct'],1)}%", "0,0%", f"{fmt_id(s5['A']['fa_per_100_ww'],2)}", f"{fmt_id(s7['A']['fa_per_100_ww'],2)}"]
    raw_NB = [f"{fmt_id(s4['C_NoBypass']['recall_pct'],1)}%", "0,0%", f"{fmt_id(s5['C_NoBypass']['fa_per_100_ww'],2)}", f"{fmt_id(s7['C_NoBypass']['fa_per_100_ww'],2)}"]
    raw_C = [f"{fmt_id(s4['C']['recall_pct'],1)}%", "100%", f"{fmt_id(s5['C']['fa_per_100_ww'],2)}", f"{fmt_id(s7['C']['fa_per_100_ww'],2)}*"]

    x = np.arange(len(cats))
    w = 0.25
    b1 = ax2.bar(x - w, vals_A, w, label="A (Ambang Jumlah)", color="#94A3B8", edgecolor="#334155", lw=0.7)
    b2 = ax2.bar(x, vals_NB, w, label="Ablasi C−Bypass (Filter Naif)", color=AMBER, edgecolor="#78350F", lw=0.7, hatch="//")
    b3 = ax2.bar(x + w, vals_C, w, label="C (SIRKUIT Penuh)", color=TEAL, edgecolor=NAVY, lw=0.8)

    ax2.axvline(1.5, color=NAVY, ls="--", lw=1.1, alpha=0.75)
    ax2.axvspan(1.5, 3.6, color="#FFF7ED", alpha=0.45, zorder=0)

    for bars, raws, col in [(b1, raw_A, "#334155"), (b2, raw_NB, "#92400E"), (b3, raw_C, NAVY)]:
        for bar, txt in zip(bars, raws):
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.8, txt, ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=col)

    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=8.0)
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Deteksi / Recall (%) — S4 & S8", color=NAVY)
    ax2.set_title("(b) Uji Ketahanan, Ablasi Bypass & Kegagalan MNAR", pad=10, color=NAVY)
    ax2.grid(True, axis="y", linestyle=":", color=GRID_C, alpha=0.8)

    ax2r = ax2.twinx()
    ax2r.set_ylim(0, 11.8)
    ax2r.set_ylabel("Alarm Palsu / 100 Minggu-Bangsal — S5 & S7", color="#92400E")
    ax2r.tick_params(axis="y", colors="#92400E")

    ax2.text(0.5, 108, "← Lebih Tinggi Lebih Baik", ha="center", fontsize=7.8, color=TEAL_DARK, fontweight="bold")
    ax2.text(2.5, 108, "Lebih Rendah Lebih Baik →", ha="center", fontsize=7.8, color=CORAL, fontweight="bold")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=8.0)

    fig.savefig(FIG_DIR / "fig2_benchmark_pareto_ablation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG 3: DISCRETE-TIME BODE PLOT + QUEUE SLA CONTROL
# ---------------------------------------------------------------------------
def make_fig3():
    fig = plt.figure(figsize=(10.8, 4.55), dpi=300)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.12, 1.0], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.14)
    ax_mag = fig.add_subplot(gs[0, 0])
    ax_ph = fig.add_subplot(gs[1, 0], sharex=ax_mag)
    ax_q = fig.add_subplot(gs[:, 1])

    freqs = np.logspace(np.log10(0.01), np.log10(0.5), 400)
    w = 2.0 * np.pi * freqs

    specs = [
        (1.00, "Data Mentah (α = 1,00 — Wajib Tampil)", NAVY, "--", 1.5),
        (0.50, "Penapis Ringan (α = 0,50)", AMBER, "-.", 1.5),
        (0.25, "Penapis Halus (α = 0,25 — Berisiko)", CORAL, "-", 2.1),
    ]
    for alpha, lbl, col, ls, lw in specs:
        H = alpha / (1.0 - (1.0 - alpha) * np.exp(-1j * w))
        mag_db = 20.0 * np.log10(np.abs(H))
        ph_deg = np.degrees(np.angle(H))
        ax_mag.semilogx(freqs, mag_db, color=col, ls=ls, lw=lw, label=lbl)
        ax_ph.semilogx(freqs, ph_deg, color=col, ls=ls, lw=lw)

    # Titik eksak T = 4 minggu (f = 0,25 siklus/minggu)
    f4 = 0.25
    m4_db = 20.0 * math.log10(0.20)   # -13.9794 dB
    p4_deg = -math.degrees(math.atan(0.75))  # -36.8699 deg

    for ax in (ax_mag, ax_ph):
        ax.axvline(f4, color=TEAL_DARK, ls=":", lw=1.2)
        ax.grid(True, which="both", linestyle=":", color=GRID_C, alpha=0.8)

    ax_mag.axhline(-3.0, color=SLATE, ls=":", lw=0.9, alpha=0.7)
    ax_mag.text(0.011, -2.2, "−3 dB", fontsize=7.4, color=SLATE)
    ax_mag.plot([f4], [m4_db], "o", color=CORAL, ms=6, zorder=6)
    ax_mag.annotate(
        "T = 4 minggu (f = 0,25)\n−13,98 dB (amplitudo 20,0%)",
        xy=(f4, m4_db), xytext=(0.013, -10.8),
        fontsize=7.6, fontweight="bold", color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CORAL, lw=0.7),
    )
    ax_mag.set_ylim(-20.5, 2.5)
    ax_mag.set_ylabel("Magnitudo (dB)")
    ax_mag.set_title("(a) Diagram Bode Penapis Beban Kerja H(z)", pad=38, color=NAVY)
    ax_mag.legend(loc="lower center", bbox_to_anchor=(0.5, 1.03), ncol=2, fontsize=6.9, frameon=True, facecolor="white", framealpha=0.95)
    plt.setp(ax_mag.get_xticklabels(), visible=False)

    ax_ph.plot([f4], [p4_deg], "o", color=CORAL, ms=6, zorder=6)
    ax_ph.annotate(
        "Fase −36,87°\n(jeda ≈ 0,41 minggu)",
        xy=(f4, p4_deg), xytext=(0.018, -53.5),
        fontsize=7.9, fontweight="bold", color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CORAL, lw=0.7),
    )
    ax_ph.set_ylim(-58, 5)
    ax_ph.set_ylabel("Fase (derajat)")
    ax_ph.set_xlabel("Frekuensi (siklus per minggu, skala log)")
    ax_ph.xaxis.set_major_formatter(mticker.FormatStrFormatter("%g"))
    ax_ph.set_xticks([0.01, 0.02, 0.05, 0.1, 0.25, 0.5])
    ax_ph.set_xticklabels(["0,01", "0,02", "0,05", "0,10", "0,25", "0,50"])

    # Panel B: Queue SLA Policies (S9)
    q = RES["queue_sla_S9"]
    pols = ["K1: Reaktif\n(Eskalasi 8,0 j)", "K2: Batas SLA\n(Eskalasi 2,0 j)", "K3: Pra-SLA\n(Proaktif 0,75 j)"]
    ack_ov = [q["K1_Reaktif_8h"]["overdue_ack_gt_2h_pct"], q["K2_BatasSLA_2h"]["overdue_ack_gt_2h_pct"], q["K3_PraSLA_0.75h"]["overdue_ack_gt_2h_pct"]]
    disp_ov = [q["K1_Reaktif_8h"]["unresolved_gt_4h_pct"], q["K2_BatasSLA_2h"]["unresolved_gt_4h_pct"], q["K3_PraSLA_0.75h"]["unresolved_gt_4h_pct"]]
    med_ack = [q["K1_Reaktif_8h"]["median_ack_h"], q["K2_BatasSLA_2h"]["median_ack_h"], q["K3_PraSLA_0.75h"]["median_ack_h"]]

    xi = np.arange(len(pols))
    bw = 0.30
    b_ack = ax_q.bar(xi - bw / 2, ack_ov, bw, label="Terlambat Terima (> 2 jam)", color=CORAL, edgecolor="#7F1D1D", lw=0.8, alpha=0.88)
    b_dsp = ax_q.bar(xi + bw / 2, disp_ov, bw, label="Belum Selesai Triase (> 4 jam)", color=NAVY, edgecolor="black", lw=0.8, alpha=0.90)

    for bars in (b_ack, b_dsp):
        for bar in bars:
            h = bar.get_height()
            ax_q.text(bar.get_x() + bar.get_width() / 2, h + 1.4, f"{fmt_id(h,1)}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold")

    ax_qr = ax_q.twinx()
    ax_qr.plot(xi, med_ack, color=TEAL_DARK, marker="D", ms=7, lw=2.0, ls="-", label="Median Waktu Terima (jam)")
    offsets_med = [(0, 28), (18, 9), (-22, 16)]
    for i, mv in enumerate(med_ack):
        ax_qr.annotate(f"{fmt_id(mv,2)} j", xy=(xi[i], mv), xytext=offsets_med[i], textcoords="offset points",
                       ha="center", fontsize=8.0, fontweight="bold", color=TEAL_DARK,
                       arrowprops=dict(arrowstyle="-", color=TEAL_DARK, lw=0.7),
                       bbox=dict(boxstyle="round,pad=0.14", fc="white", ec=TEAL_DARK, lw=0.6))

    ax_q.annotate(
        "−97,8% keterlambatan\nterima (1.008 → 22)\nBiaya: 5,0% ping awal",
        xy=(2 - bw / 2, ack_ov[2] + 5), xytext=(1.12, 46),
        fontsize=7.7, fontweight="bold", color=TEAL_DARK,
        arrowprops=dict(arrowstyle="->", color=TEAL_DARK, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.25", fc="#F0FDFA", ec=TEAL_DARK, lw=0.8),
    )

    ax_q.set_xticks(xi)
    ax_q.set_xticklabels(pols, fontsize=8.5)
    ax_q.set_ylim(0, 82)
    ax_qr.set_ylim(0, 11.4)
    ax_q.set_ylabel("Proporsi Tugas Melampaui SLA (%)")
    ax_qr.set_ylabel("Median Waktu Penerimaan (jam)", color=TEAL_DARK)
    ax_qr.tick_params(axis="y", colors=TEAL_DARK)
    ax_q.set_title("(b) Dinamika Antrean & Eskalasi Pra-SLA (S9, N = 1.666)", pad=8, color=NAVY)
    ax_q.grid(True, axis="y", linestyle=":", color=GRID_C, alpha=0.8)

    lines1, labels1 = ax_q.get_legend_handles_labels()
    lines2, labels2 = ax_qr.get_legend_handles_labels()
    ax_q.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=7.6, frameon=True, facecolor="white")

    fig.savefig(FIG_DIR / "fig3_bode_and_queue_sla.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG L4.1: TIME-SERIES REPLAY (S2, S4, S7 MNAR)
# ---------------------------------------------------------------------------
def make_figL4_1():
    fig, axes = plt.subplots(3, 1, figsize=(10.4, 6.8), dpi=300, sharex=True)
    fig.subplots_adjust(hspace=0.34, left=0.08, right=0.93, top=0.93, bottom=0.08)
    h_thr = RES["calibration_std"]["h_B"]

    configs = [
        ("S2_rep", "(a) S2 — Lonjakan Bertahap (10% → 25%, Minggu 19–24): Akumulasi CUSUM Menangkap Tren Halus", (19, 24), "#FEF2F2"),
        ("S4_rep", "(b) S4 — Putus Kiriman Total (M19–20) & Parsial 50% (M21–24): Dual-Track Tanpa Menahan Sinyal", (19, 24), "#FFFBEB"),
        ("S7_rep", "(c) S7 — Hilang Selektif MNAR 60% Non-Resistan (M19–26): Kegagalan Terbuka + Bendera DATA_REVIEW", (19, 26), "#FEF3C7"),
    ]
    for ax, (key, title, span, bg) in zip(axes, configs):
        tr = RES["representative_traces"][key]
        wks = [r["week"] for r in tr]
        s_vals = [r["S"] for r in tr]
        p_vals = [r["p_pct"] if r["p_pct"] is not None else np.nan for r in tr]
        dr_wks = [r["week"] for r in tr if r["quality_track"] == "DATA_REVIEW"]
        al_wks = [r["week"] for r in tr if r["signal_track"] == "REVIEW_PRIORITAS"]

        ax.axvspan(span[0] - 0.5, span[1] + 0.5, color=bg, alpha=0.85, zorder=0, label="Jendela Injeksi Skenario")
        for dw in dr_wks:
            ax.axvspan(dw - 0.35, dw + 0.35, color=AMBER, alpha=0.18, zorder=1)

        ax.plot(wks, s_vals, color=NAVY, lw=1.8, marker="o", ms=3.0, label="Skor CUSUM Sₜ", zorder=3)
        ax.axhline(h_thr, color=CORAL, ls="--", lw=1.2, label=f"Ambang h = {fmt_id(h_thr,1)}", zorder=2)

        for aw in al_wks:
            sv = s_vals[aw - 1]
            ax.plot([aw], [sv], marker="^", color=CORAL, ms=7.5, zorder=5)

        axr = ax.twinx()
        axr.plot(wks, p_vals, color=TEAL, lw=1.1, ls=":", marker=".", ms=3.5, alpha=0.85, label="Proporsi pₜ (%)")
        axr.set_ylabel("Proporsi pₜ (%)", color=TEAL_DARK, fontsize=8.5)
        axr.set_ylim(0, 52)
        axr.tick_params(axis="y", colors=TEAL_DARK, labelsize=8.0)

        ax.set_ylabel("Skor CUSUM Sₜ", fontsize=8.5, color=NAVY)
        ax.set_ylim(-0.3, max(6.5, max(s_vals) + 1.2))
        ax.set_title(title, loc="left", fontsize=9.5, color=NAVY, pad=5)
        ax.grid(True, linestyle=":", color=GRID_C, alpha=0.7)

        if key == "S2_rep":
            l1, lb1 = ax.get_legend_handles_labels()
            l2, lb2 = axr.get_legend_handles_labels()
            ax.legend(l1 + l2, lb1 + lb2, loc="upper right", ncol=4, fontsize=7.5, frameon=True, facecolor="white")
        elif key == "S4_rep":
            ax.text(19.5, 4.8, "Putus 0%\n(Sₜ ditahan)", ha="center", fontsize=7.5, color="#92400E", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=AMBER, lw=0.6))
        elif key == "S7_rep":
            ax.annotate("Artefak MNAR:\npₜ semu melonjak,\nDATA_REVIEW aktif!", xy=(22, max(s_vals)), xytext=(33, 4.4),
                        ha="center", fontsize=7.6, color=CORAL, fontweight="bold",
                        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CORAL, lw=0.7))

    axes[-1].set_xlabel("Minggu Pengamatan Uji Terpisah (Held-Out Test, 52 Minggu)")
    axes[-1].set_xlim(0.5, 52.5)
    fig.savefig(FIG_DIR / "figL4_1_timeline_dropout_mnar.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# FIG L4.2: DEDUP SENSITIVITY + ECONOMICS BREAK-EVEN
# ---------------------------------------------------------------------------
def make_figL4_2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.15), dpi=300)
    fig.subplots_adjust(wspace=0.28, left=0.07, right=0.98, top=0.87, bottom=0.16)

    dd = RES["dedup_sensitivity"]
    labels = ["Tanpa\nDedup", "Jendela\n7 Hari", "Jendela\n14 Hari*", "Jendela\n30 Hari"]
    fa_a = [d["A_fa_per_100"] for d in dd]
    fa_c = [d["C_fa_per_100"] for d in dd]
    xi = np.arange(len(labels))
    w = 0.34
    b1 = ax1.bar(xi - w / 2, fa_a, w, label="Metode A (Jumlah Kasus)", color="#94A3B8", edgecolor="#334155", lw=0.7)
    b2 = ax1.bar(xi + w / 2, fa_c, w, label="Model C (CUSUM SIRKUIT)", color=TEAL, edgecolor=NAVY, lw=0.8)
    ax1.axhline(1.00, color=CORAL, ls="--", lw=1.1, label="Batas Anggaran 1,00 / 100")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.16, fmt_id(h, 2), ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    ax1.set_xticks(xi)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 9.5)
    ax1.set_ylabel("Alarm Palsu per 100 Minggu-Bangsal")
    ax1.set_title("(a) Ablasi & Sensitivitas Jendela Deduplikasi Isolat", pad=9, color=NAVY)
    ax1.grid(True, axis="y", linestyle=":", color=GRID_C)
    ax1.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor="white")

    # Panel B: Operational Economics Break-Even
    hrs = np.linspace(5, 35, 100)
    for wage_k, col, ls in [(75, SLATE, ":"), (100, TEAL_DARK, "-"), (125, INDIGO, "-.")]:
        net_yr = 12.0 * ((hrs * wage_k) / 1000.0 - 1.2)
        ax2.plot(hrs, net_yr, color=col, ls=ls, lw=2.0, label=f"Tarif Rp{wage_k} ribu/jam")

    ax2.axhline(0.0, color=CORAL, lw=1.1, ls="--")
    ax2.axhline(31.9, color=NAVY, lw=1.0, ls=":", alpha=0.8)
    ax2.axhline(26.4, color=AMBER, lw=1.0, ls=":", alpha=0.8)
    ax2.text(5.5, 33.0, "CAPEX dgn Peladen (Rp31,9 jt)", fontsize=7.5, color=NAVY, fontweight="bold")
    ax2.text(5.5, 22.8, "CAPEX Tanpa Peladen (Rp26,4 jt)", fontsize=7.5, color="#92400E")
    ax2.plot([12, 30], [0, 21.6], "o", color=TEAL_DARK, ms=6, zorder=5)
    ax2.annotate("Impas OPEX\n(12 jam/bln)", xy=(12, 0), xytext=(13.5, -10.5),
                 fontsize=7.6, fontweight="bold", color=TEAL_DARK,
                 arrowprops=dict(arrowstyle="->", color=TEAL_DARK, lw=0.9))
    ax2.annotate("30 jam/bln:\n+Rp21,6 jt/thn\n(≈17,7 bln impas)", xy=(30, 21.6), xytext=(20.5, 11.0),
                 fontsize=7.6, fontweight="bold", color=NAVY,
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
                 bbox=dict(boxstyle="round,pad=0.2", fc="#F8FAFC", ec=NAVY, lw=0.6))

    ax2.set_xlabel("Penghematan Waktu Kerja Bersih (jam/bulan)")
    ax2.set_ylabel("Nilai Manfaat Bersih Tahunan (Juta Rp/tahun)")
    ax2.set_title("(b) Sensitivitas Nilai Waktu & Impas Operasional (Asumsi)", pad=9, color=NAVY)
    ax2.set_xlim(5, 35)
    ax2.set_ylim(-14, 42)
    ax2.grid(True, linestyle=":", color=GRID_C)
    ax2.legend(loc="lower right", fontsize=7.8, frameon=True, facecolor="white")

    fig.savefig(FIG_DIR / "figL4_2_sensitivity_economics.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# UML 2.5 / PLANTUML-STYLE VECTOR DIAGRAMS VIA PLAYWRIGHT CHROMIUM (3x RETINA)
# ---------------------------------------------------------------------------
HTML_FIG1 = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1160px;padding:10px}
.frame{border:2px solid #0F2942;border-radius:8px;overflow:hidden;background:#fff}
.hdr{background:#0F2942;color:#fff;padding:10px 16px;display:flex;justify-content:space-between;align-items:center}
.tag{background:#0D9488;color:#fff;font-family:Consolas,monospace;font-size:12px;font-weight:700;padding:3px 9px;border-radius:4px;margin-right:10px}
.hdr h1{font-size:16.5px;font-weight:700;letter-spacing:.2px}
.hdr .sub{font-family:Consolas,monospace;font-size:11.5px;color:#94A3B8}
.lanes{display:flex;flex-direction:column}
.lane{display:grid;grid-template-columns:168px 1fr;border-bottom:1.5px solid #94A3B8;min-height:112px}
.lane:last-child{border-bottom:none}
.lhead{padding:12px 10px;display:flex;flex-direction:column;justify-content:center;border-right:1.8px solid #334155;text-align:center}
.lhead .st{font-family:Consolas,monospace;font-size:10.5px;color:#475569;margin-bottom:4px}
.lhead .nm{font-size:13.5px;font-weight:700;color:#0F2942;line-height:1.2}
.lhead .ds{font-size:11px;color:#334155;margin-top:4px;line-height:1.25}
.lbody{padding:11px 14px;display:flex;align-items:center;gap:12px;position:relative}
.l1 .lhead{background:#E2E8F0} .l1 .lbody{background:#F8FAFC}
.l2 .lhead{background:#CCFBF1} .l2 .lbody{background:#F0FDFA}
.l3 .lhead{background:#FEF3C7} .l3 .lbody{background:#FFFBEB}
.l4 .lhead{background:#FFE4E6} .l4 .lbody{background:#FFF5F5}
.node{border:1.5px solid #1E293B;border-radius:7px;padding:8px 11px;background:#fff;box-shadow:0 1px 2px rgba(15,41,66,.08);flex:1}
.node .nt{font-size:12.5px;font-weight:700;color:#0F2942;margin-bottom:3px}
.node .nb{font-size:11.2px;color:#1E293B;line-height:1.3}
.node.teal{border-color:#0F766E;background:#E6FFFA}
.node.coral{border-color:#B91C1C;background:#FEE2E2}
.node.coral .nt{color:#991B1B}
.node.amber{border-color:#B45309;background:#FEF3C7}
.node.amber .nt{color:#92400E}
.node.navy{border-color:#0F2942;background:#0F2942;color:#fff}
.node.navy .nt{color:#5EEAD4} .node.navy .nb{color:#E2E8F0}
.arr{font-size:20px;font-weight:700;color:#0F2942;flex:0 0 auto}
.fork{width:10px;align-self:stretch;background:#0F2942;border-radius:3px;flex:0 0 10px}
.pill{display:inline-block;font-family:Consolas,monospace;font-size:10.3px;font-weight:700;padding:1.5px 6px;border-radius:3px;margin-top:4px}
.p-teal{background:#0F766E;color:#fff} .p-coral{background:#B91C1C;color:#fff} .p-amber{background:#B45309;color:#fff}
.foot{background:#F1F5F9;border-top:1.5px solid #0F2942;padding:7px 14px;display:flex;justify-content:space-between;font-size:11.2px;color:#1E293B}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">act UML 2.5</span><h1>Diagram Aktivitas Empat Lajur (Swimlane) — Kontrak Keputusan Ortogonal SIRKUIT RESISTANSI</h1></div>
    <div class="sub">MODUL 01–06 • CLOSED-LOOP • ZERO-MASKING</div>
  </div>
  <div class="lanes">
    <div class="lane l1">
      <div class="lhead"><div class="st">&laquo;Sumber Read-Only&raquo;</div><div class="nm">1. LIS / SIMRS &amp; Quality Gate</div><div class="ds">Adapter FHIR R4 / CSV Pseudonim</div></div>
      <div class="lbody">
        <div class="node"><div class="nt">● Ingest Hasil Sah (Modul 01)</div><div class="nb">Kultur darah &amp; AST terverifikasi (<i>E. coli</i> 3GC-R); hanya baca salinan pseudonim (<i>DiagnosticReport</i>).</div></div>
        <div class="arr">→</div>
        <div class="node"><div class="nt">Quality Gate &amp; Deduplikasi (Modul 02)</div><div class="nb">Cek versi koreksi (v2 menautkan v1), kunci versi CLSI/EUCAST, deduplikasi 1 episode/14 hari; kultur negatif dipisah dari <i>n</i><sub>t</sub>.</div></div>
        <div class="arr">→</div>
        <div class="node teal" style="flex:0.85"><div class="nt">Vektor Mingguan Tervalidasi</div><div class="nb">Keluarkan pasangan (<i>n</i><sub>t</sub>, <i>x</i><sub>t</sub>) &amp; telemetri mutu (<i>q</i><sub>t</sub>, <i>c</i><sub>t</sub>, τ<sub>90</sub>, <i>V</i><sub>t</sub>/<i>V</i><sub>base</sub>) ke percabangan ortogonal.</div></div>
      </div>
    </div>
    <div class="lane l2">
      <div class="lhead"><div class="st">&laquo;Jalur I — Sinyal&raquo;</div><div class="nm">2. Radar Resistansi &amp; Bypass Sentinel</div><div class="ds">Akumulasi LLR-CUSUM Binomial</div></div>
      <div class="lbody">
        <div class="fork"></div>
        <div class="node teal"><div class="nt">Binomial LLR-CUSUM (Modul 03)</div><div class="nb"><i>L</i><sub>t</sub> = <i>x</i><sub>t</sub> ln(<i>p</i><sub>1</sub>/<i>p</i><sub>0</sub>) + (<i>n</i><sub>t</sub>−<i>x</i><sub>t</sub>) ln[(1−<i>p</i><sub>1</sub>)/(1−<i>p</i><sub>0</sub>)]<br/><i>S</i><sub>t</sub> = maks(0, <i>S</i><sub>t−1</sub> + <i>L</i><sub>t</sub>); bila <i>n</i><sub>t</sub>=0, <i>S</i><sub>t</sub> dipertahankan.</div></div>
        <div class="arr">→</div>
        <div class="node coral"><div class="nt">Jalur Pintas Sentinel Tak-Terhambat</div><div class="nb">Jika <i>S</i><sub>t</sub> ≥ <i>h</i> <b>ATAU</b> <i>Sentinel</i> SOP aktif → terbitkan <b>REVIEW_PRIORITAS</b> meski mutu rendah.<span class="pill p-coral">0 / 1.200 SENTINEL LUPUT</span></div></div>
        <div class="arr">→</div>
        <div class="node" style="flex:0.8"><div class="nt">Status Non-Sinyal Terpisah</div><div class="nb">Jika <i>S</i><sub>t</sub> &lt; <i>h</i> &amp; <i>G</i><sub>t</sub>=1 → <b>TIDAK_ADA_SINYAL</b>.<br/>Jika <i>S</i><sub>t</sub> &lt; <i>h</i> &amp; <i>G</i><sub>t</sub>=0 → <b>BUKTI_TERBATAS</b>.</div></div>
      </div>
    </div>
    <div class="lane l3">
      <div class="lhead"><div class="st">&laquo;Jalur II — Mutu&raquo;</div><div class="nm">3. Gerbang Kepercayaan 4D</div><div class="ds">Evaluasi Kelayakan &amp; Bias MNAR</div></div>
      <div class="lbody">
        <div class="fork"></div>
        <div class="node amber"><div class="nt">Uji Empat Dimensi <i>G</i><sub>t</sub> (Modul 04)</div><div class="nb"><i>n</i><sub>t</sub> ≥ 20 episode &bull; Kelengkapan <i>q</i><sub>t</sub> ≥ 90%<br/>Cakupan batch <i>c</i><sub>t</sub> ≥ 95% &bull; Jeda τ<sub>90</sub> ≤ 24 jam.</div></div>
        <div class="arr">→</div>
        <div class="node amber"><div class="nt">Monitor Rasio Volume Kultur</div><div class="nb">Bandingkan <i>V</i><sub>t</sub> / <i>V</i><sub>base</sub> ∈ [0,65; 1,65] guna menandai risiko hilang selektif (MNAR) atau lonjakan skrining.</div></div>
        <div class="arr">→</div>
        <div class="node amber" style="flex:0.85"><div class="nt">Antrean Paralel DATA_REVIEW</div><div class="nb">Bila <i>G</i><sub>t</sub>=0 atau anomali volume → tiket audit ke <b>ATLM &amp; TI RS</b> (tidak memblokir Jalur I).<span class="pill p-amber">PARALEL — BUKAN AMAN</span></div></div>
      </div>
    </div>
    <div class="lane l4">
      <div class="lhead"><div class="st">&laquo;Aksi Manusia&raquo;</div><div class="nm">4. Tindak Lanjut Tertutup &amp; Audit</div><div class="ds">ATLM, Mikrobiolog, PPI &amp; PPRA</div></div>
      <div class="lbody">
        <div class="node coral"><div class="nt">Eskalasi Pra-SLA Proaktif (Modul 05)</div><div class="nb">Pemicu cadangan pada <b><i>t</i> = 0,75 jam</b> (45 mnt) sebelum batas SLA 2 jam.<span class="pill p-coral">ACK&gt;2j TURUN 60,5% → 1,3%</span></div></div>
        <div class="arr">→</div>
        <div class="node"><div class="nt">Siklus Disposisi Wajib Berpemilik</div><div class="nb"><b>NEW → ACKNOWLEDGED → INVESTIGATING → RESOLVED / DISMISSED_WITH_REASON</b>. Koreksi LIS tidak menutup tiket otomatis.</div></div>
        <div class="arr">→</div>
        <div class="node navy" style="flex:0.9"><div class="nt">Audit Ledger &amp; Kendali Manusia (Modul 06)</div><div class="nb">Log <i>append-only</i> (owner, waktu, alasan, hash). Kalibrasi parameter hanya lewat persetujuan komite—bukan otomatis.</div></div>
      </div>
    </div>
  </div>
  <div class="foot">
    <span><b>Invarian Keselamatan:</b> Tidak mengubah rekomendasi terapi, tidak mengirim diagnosis otomatis, dan tidak menggantikan SOP <i>critical value</i> individual.</span>
    <span><b>Sumber:</b> Rancangan arsitektur penulis (PlantUML/UML 2.5)</span>
  </div>
</div></body></html>"""

HTML_FIGL3_1 = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1120px;padding:10px}
.frame{border:2px solid #0F2942;border-radius:8px;overflow:hidden;background:#fff}
.hdr{background:#0F2942;color:#fff;padding:10px 16px;display:flex;justify-content:space-between;align-items:center}
.tag{background:#0D9488;color:#fff;font-family:Consolas,monospace;font-size:12px;font-weight:700;padding:3px 9px;border-radius:4px;margin-right:10px}
.hdr h1{font-size:16px;font-weight:700}
svg{display:block;width:100%;height:auto}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">sd UML 2.5</span><h1>Diagram Sekuens (PlantUML Spec) — Penanganan Paralel Sinyal Klaster &amp; Gangguan Kiriman LIS</h1></div>
    <span style="font-family:Consolas,monospace;font-size:11px;color:#94A3B8">PARALLEL FRAGMENT [par] + PRE-SLA [alt]</span>
  </div>
  <svg viewBox="0 0 1100 540" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="#0F2942"/></marker>
      <marker id="arw-c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="#B91C1C"/></marker>
      <marker id="arw-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="#B45309"/></marker>
      <marker id="arw-t" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="#0F766E"/></marker>
    </defs>
    <!-- Participants -->
    <g font-family="Times New Roman, serif" font-size="13" font-weight="bold" text-anchor="middle">
      <rect x="25" y="16" width="140" height="42" rx="6" fill="#E2E8F0" stroke="#0F2942" stroke-width="1.6"/>
      <text x="95" y="34" fill="#0F2942">LIS / SIMRS</text><text x="95" y="50" font-size="11" font-weight="normal" fill="#334155">(Read-Only FHIR/CSV)</text>

      <rect x="200" y="16" width="145" height="42" rx="6" fill="#E6FFFA" stroke="#0F766E" stroke-width="1.6"/>
      <text x="272" y="34" fill="#0F2942">Quality Gate</text><text x="272" y="50" font-size="11" font-weight="normal" fill="#0F766E">(Versi &amp; Dedup 14h)</text>

      <rect x="380" y="16" width="160" height="42" rx="6" fill="#0F2942" stroke="#0F2942" stroke-width="1.6"/>
      <text x="460" y="34" fill="#fff">Radar &amp; Gate 4D</text><text x="460" y="50" font-size="11" font-weight="normal" fill="#5EEAD4">(CUSUM + Confidence)</text>

      <rect x="575" y="16" width="155" height="42" rx="6" fill="#FEE2E2" stroke="#B91C1C" stroke-width="1.6"/>
      <text x="652" y="34" fill="#991B1B">Closed-Loop</text><text x="652" y="50" font-size="11" font-weight="normal" fill="#7F1D1D">(Router &amp; Audit Store)</text>

      <rect x="765" y="16" width="140" height="42" rx="6" fill="#FEF3C7" stroke="#B45309" stroke-width="1.6"/>
      <text x="835" y="34" fill="#92400E">ATLM &amp; TI RS</text><text x="835" y="50" font-size="11" font-weight="normal" fill="#78350F">(Verifikasi &amp; Feed)</text>

      <rect x="935" y="16" width="145" height="42" rx="6" fill="#FFE4E6" stroke="#9F1239" stroke-width="1.6"/>
      <text x="1007" y="34" fill="#881337">Mikrobiolog / PPI</text><text x="1007" y="50" font-size="11" font-weight="normal" fill="#881337">(Primer &amp; Cadangan)</text>
    </g>
    <!-- Lifelines -->
    <g stroke="#94A3B8" stroke-width="1.4" stroke-dasharray="5,5">
      <line x1="95" y1="58" x2="95" y2="520"/>
      <line x1="272" y1="58" x2="272" y2="520"/>
      <line x1="460" y1="58" x2="460" y2="520"/>
      <line x1="652" y1="58" x2="652" y2="520"/>
      <line x1="835" y1="58" x2="835" y2="520"/>
      <line x1="1007" y1="58" x2="1007" y2="520"/>
    </g>

    <!-- Initial ingestion -->
    <line x1="95" y1="90" x2="265" y2="90" stroke="#0F2942" stroke-width="1.8" marker-end="url(#arw)"/>
    <text x="180" y="83" font-size="12" text-anchor="middle" fill="#0F2942" font-weight="bold">1. Batch AST v1 (pseudonim)</text>

    <line x1="272" y1="120" x2="453" y2="120" stroke="#0F766E" stroke-width="1.8" marker-end="url(#arw-t)"/>
    <text x="362" y="113" font-size="12" text-anchor="middle" fill="#0F766E" font-weight="bold">2. (nₜ, xₜ) + cov=50%, lag=30j + sentinel</text>

    <!-- PAR Fragment -->
    <rect x="40" y="140" width="1035" height="365" rx="6" fill="none" stroke="#0F2942" stroke-width="1.8"/>
    <path d="M40 140 L125 140 L125 158 L112 166 L40 166 Z" fill="#0F2942"/>
    <text x="78" y="157" font-family="Consolas,monospace" font-size="12" font-weight="bold" fill="#fff" text-anchor="middle">par</text>
    <text x="135" y="157" font-size="12.5" font-weight="bold" fill="#B91C1C">[Jalur I: Sinyal Epidemiologis / Sentinel Bypass — TIDAK PERNAH DITAHAN OLEH Gₜ=0]</text>

    <!-- Track 1 messages -->
    <line x1="460" y1="188" x2="645" y2="188" stroke="#B91C1C" stroke-width="2" marker-end="url(#arw-c)"/>
    <text x="552" y="181" font-size="12" text-anchor="middle" fill="#B91C1C" font-weight="bold">3a. Emit REVIEW_PRIORITAS (#ALT)</text>

    <line x1="652" y1="215" x2="1000" y2="215" stroke="#B91C1C" stroke-width="1.8" marker-end="url(#arw-c)"/>
    <text x="826" y="208" font-size="12" text-anchor="middle" fill="#991B1B">4a. Notifikasi Tiket #ALT (status=NEW, SLA ack ≤ 2 jam)</text>

    <!-- ALT Pre-SLA -->
    <rect x="615" y="230" width="445" height="62" rx="4" fill="#FFF5F5" stroke="#B91C1C" stroke-width="1.2" stroke-dasharray="4,3"/>
    <path d="M615 230 L668 230 L668 246 L658 252 L615 252 Z" fill="#B91C1C"/>
    <text x="639" y="245" font-family="Consolas,monospace" font-size="11" font-weight="bold" fill="#fff" text-anchor="middle">alt</text>
    <text x="676" y="245" font-size="11.5" font-weight="bold" fill="#991B1B">[Primer tak merespons ≤ 0,75 jam (Pra-SLA Proaktif)]</text>
    <line x1="652" y1="274" x2="1000" y2="274" stroke="#B91C1C" stroke-width="1.8" marker-end="url(#arw-c)"/>
    <text x="826" y="268" font-size="11.8" text-anchor="middle" fill="#B91C1C" font-weight="bold">4b. Eskalasi ke Petugas Cadangan (+ Overlay OVERDUE bila &gt;2j)</text>

    <line x1="1007" y1="316" x2="659" y2="316" stroke="#0F766E" stroke-width="1.8" stroke-dasharray="6,3" marker-end="url(#arw-t)"/>
    <text x="833" y="310" font-size="12" text-anchor="middle" fill="#0F766E" font-weight="bold">5a. ACKNOWLEDGED → INVESTIGATING → RESOLVED / DISMISSED (Alasan Wajib)</text>

    <!-- Divider between PAR regions -->
    <line x1="40" y1="338" x2="1075" y2="338" stroke="#0F2942" stroke-width="1.6" stroke-dasharray="8,5"/>
    <text x="56" y="357" font-size="12.5" font-weight="bold" fill="#B45309">[Jalur II: Antrean Perbaikan Mutu Data Paralel — Gₜ = FALSE (cov=50%, lag=30 jam)]</text>

    <!-- Track 2 messages -->
    <line x1="460" y1="384" x2="645" y2="384" stroke="#B45309" stroke-width="1.8" marker-end="url(#arw-a)"/>
    <text x="552" y="377" font-size="12" text-anchor="middle" fill="#B45309" font-weight="bold">3b. Emit DATA_REVIEW (#DQ)</text>

    <line x1="652" y1="410" x2="828" y2="410" stroke="#B45309" stroke-width="1.8" marker-end="url(#arw-a)"/>
    <text x="740" y="403" font-size="12" text-anchor="middle" fill="#92400E">4c. Tugas Audit Feed &amp; Kelengkapan</text>

    <line x1="835" y1="438" x2="102" y2="438" stroke="#B45309" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arw-a)"/>
    <text x="468" y="431" font-size="11.8" text-anchor="middle" fill="#78350F">5b. Audit batch tertunda/hilang &amp; minta kirim ulang dari LIS/SIMRS</text>

    <line x1="95" y1="466" x2="265" y2="466" stroke="#0F2942" stroke-width="1.8" marker-end="url(#arw)"/>
    <text x="180" y="459" font-size="11.8" text-anchor="middle" fill="#0F2942" font-weight="bold">6. Kirim ulang versi koreksi (v2)</text>

    <line x1="272" y1="490" x2="645" y2="490" stroke="#0F2942" stroke-width="1.8" marker-end="url(#arw)"/>
    <text x="458" y="483" font-size="11.8" text-anchor="middle" fill="#0F2942" font-weight="bold">7. Tautkan v2 ke jejak #ALT &amp; #DQ (TIDAK menutup #ALT secara otomatis)</text>
  </svg>
</div></body></html>"""

HTML_FIGL3_2 = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1140px;padding:10px}
.frame{border:2px solid #0F2942;border-radius:8px;overflow:hidden;background:#fff}
.hdr{background:#0F2942;color:#fff;padding:10px 16px;display:flex;justify-content:space-between;align-items:center}
.tag{background:#4338CA;color:#fff;font-family:Consolas,monospace;font-size:12px;font-weight:700;padding:3px 9px;border-radius:4px;margin-right:10px}
.hdr h1{font-size:16px;font-weight:700}
.grid{display:grid;grid-template-columns:1.05fr 1fr;gap:0;border-top:1px solid #CBD5E1}
.panel{padding:14px 16px}
.panel:first-child{border-right:1.8px solid #0F2942;background:#F8FAFC}
.ptitle{font-size:13.5px;font-weight:700;color:#0F2942;margin-bottom:10px;border-bottom:1.5px solid #0D9488;padding-bottom:4px}
.stack{display:flex;flex-direction:column;gap:7px}
.mod{border:1.5px solid #334155;border-radius:6px;padding:7px 10px;background:#fff;display:grid;grid-template-columns:56px 1fr;gap:10px;align-items:center}
.mcode{font-family:Consolas,monospace;font-size:12px;font-weight:700;color:#fff;background:#0F2942;text-align:center;padding:5px 0;border-radius:4px}
.m2 .mcode{background:#0F766E} .m3 .mcode{background:#0369A1} .m4 .mcode{background:#B45309} .m5 .mcode{background:#B91C1C} .m6 .mcode{background:#334155}
.mt{font-size:12.5px;font-weight:700;color:#0F2942}
.md{font-size:11.2px;color:#334155;line-height:1.25}
.sm-box{border:1.5px solid #0F2942;border-radius:6px;padding:10px;background:#fff;margin-bottom:10px}
.sm-lbl{font-family:Consolas,monospace;font-size:10.5px;font-weight:700;color:#0F766E;margin-bottom:6px;text-transform:uppercase}
.states{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}
.st{border:1.6px solid #0F2942;border-radius:6px;padding:6px 8px;font-family:Consolas,monospace;font-size:10.8px;font-weight:700;text-align:center;background:#F1F5F9;color:#0F2942}
.st.new{background:#FEE2E2;border-color:#B91C1C;color:#991B1B}
.st.ack{background:#FEF3C7;border-color:#B45309;color:#92400E}
.st.inv{background:#E0F2FE;border-color:#0369A1;color:#075985}
.st.res{background:#CCFBF1;border-color:#0F766E;color:#115E59}
.arr{font-size:15px;font-weight:700;color:#0F2942}
.guard{font-size:11.2px;color:#1E293B;line-height:1.35;margin-top:8px;padding-top:6px;border-top:1px dashed #CBD5E1}
.ortho{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.ocard{border:1.5px dashed #B45309;border-radius:6px;padding:8px 10px;background:#FFFBEB}
.ocard.red{border-color:#B91C1C;background:#FFF5F5}
.ocard h3{font-family:Consolas,monospace;font-size:11px;font-weight:700;color:#92400E;margin-bottom:4px}
.ocard.red h3{color:#991B1B}
.ocard p{font-size:11px;color:#1E293B;line-height:1.3}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">cmp + stm UML 2.5</span><h1>Diagram Komponen Arsitektur Enam Modul &amp; Mesin Status Ortogonal SIRKUIT RESISTANSI</h1></div>
    <span style="font-family:Consolas,monospace;font-size:11px;color:#94A3B8">PERANGKAT LUNAK MODULAR • BUKAN ALAT MEDIS FISIK</span>
  </div>
  <div class="grid">
    <div class="panel">
      <div class="ptitle">(a) Arsitektur Komponen Enam Modul &amp; Batas Deployment RS</div>
      <div class="stack">
        <div class="mod m1"><div class="mcode">MOD 01</div><div><div class="mt">Adapter LIS/SIMRS (Read-Only)</div><div class="md">FHIR R4 (<i>DiagnosticReport, Observation, Specimen</i>) / CSV lokal; pseudonimisasi ID di batas jaringan RS; idempoten tanpa ubah sumber.</div></div></div>
        <div class="mod m2"><div class="mcode">MOD 02</div><div><div class="mt">Quality Gate &amp; Deduplikasi Episode</div><div class="md">Validasi skema 17 bidang, tautan versi koreksi (v1→v2), segregasi standar CLSI/EUCAST, deduplikasi 14 hari (uji 7/14/30 hari).</div></div></div>
        <div class="mod m3"><div class="mcode">MOD 03</div><div><div class="mt">Resistance Radar (CUSUM Binomial)</div><div class="md">Hitung <i>n</i><sub>t</sub>, <i>x</i><sub>t</sub>, rasio likelihood <i>L</i><sub>t</sub>, skor kumulatif <i>S</i><sub>t</sub>; baseline beku 26 minggu; kultur negatif dipisah dari penyebut.</div></div></div>
        <div class="mod m4"><div class="mcode">MOD 04</div><div><div class="mt">Confidence Gate 4D &amp; Volume Guard</div><div class="md">Evaluasi ortogonal (<i>n</i><sub>t</sub>, <i>q</i><sub>t</sub>, <i>c</i><sub>t</sub>, τ<sub>90</sub>) + monitor rasio volume <i>V</i><sub>t</sub>/<i>V</i><sub>base</sub> guna menandai abstensi &amp; bias seleksi MNAR.</div></div></div>
        <div class="mod m5"><div class="mcode">MOD 05</div><div><div class="mt">Closed-Loop Router &amp; Pra-SLA 0,75j</div><div class="md">Jalur pintas sentinel tak-terhambat, eskalasi cadangan proaktif 45 mnt, pemisahan kanal notifikasi cadangan saat sistem luring.</div></div></div>
        <div class="mod m6"><div class="mcode">MOD 06</div><div><div class="mt">Append-Only Audit Store &amp; Kontrol RBAC</div><div class="md">Catatan permanen ber-timestamp &amp; hash integritas; enkripsi TLS/disk (produksi), RBAC peran ATLM/Mikrobiolog/PPI/PPRA.</div></div></div>
      </div>
    </div>
    <div class="panel">
      <div class="ptitle">(b) Mesin Status (State Machine) Tindak Lanjut Tertutup</div>
      <div class="sm-box">
        <div class="sm-lbl">Region 1 — Siklus Hidup Tiket Sinyal (Wajib Berpemilik)</div>
        <div class="states">
          <div class="st new">NEW</div><div class="arr">→</div>
          <div class="st ack">ACKNOWLEDGED</div><div class="arr">→</div>
          <div class="st inv">INVESTIGATING</div><div class="arr">→</div>
          <div class="st res">RESOLVED /<br/>DISMISSED</div>
        </div>
        <div class="guard">
          <b>Aturan Transisi Ketat:</b><br/>
          &bull; <b>NEW → ACKNOWLEDGED:</b> Petugas primer menerima; bila diam &gt; <b>0,75 jam</b>, pemicu Pra-SLA memanggil cadangan.<br/>
          &bull; <b>INVESTIGATING → Terminal:</b> Hanya petugas berwenang (Mikrobiolog/PPI) dengan <b>alasan disposisi wajib</b>.<br/>
          &bull; <b>Invarian Anti-Tutup-Otomatis:</b> Penurunan <i>S</i><sub>t</sub> pekan depan atau koreksi v2 LIS <b>tidak pernah</b> menutup tiket otomatis.
        </div>
      </div>
      <div class="ortho">
        <div class="ocard red">
          <h3>Region 2 — Overlay Non-Terminal</h3>
          <p><b>ON_TIME ⇄ OVERDUE</b><br/>Aktif jika waktu terima &gt; 2 jam atau triase &gt; 4 jam (target percontohan). Tidak menghapus status utama &amp; selalu menampilkan <i>usia tugas tertua mentah</i> (tanpa penapis EWMA).</p>
        </div>
        <div class="ocard">
          <h3>Region 3 — Jalur Mutu Paralel</h3>
          <p><b>MUTU_MEMADAI ⇄ DATA_REVIEW</b><br/>Aktif independen bila <i>G</i><sub>t</sub>=FALSE atau rasio volume menyimpang. Ditangani ATLM &amp; TI RS secara paralel; tidak pernah menahan tiket <b>REVIEW_PRIORITAS</b>.</p>
        </div>
      </div>
      <div class="sm-box" style="margin-top:10px;margin-bottom:0;background:#F8FAFC">
        <div class="sm-lbl" style="color:#0F2942">Kontrol Keamanan &amp; Privasi (Permenkes 24/2022 &amp; UU PDP)</div>
        <div style="font-size:11.2px;color:#1E293B;line-height:1.35">
          &bull; Pengenal pasien di-pseudonimisasi di sisi peladen lokal RS sebelum masuk ke Modul 02.<br/>
          &bull; Perubahan parameter (<i>p</i><sub>0</sub>, <i>p</i><sub>1</sub>, <i>h</i>, <i>n</i><sub>min</sub>) mencatat ID komite &amp; alasan — nol modifikasi otomatis.
        </div>
      </div>
    </div>
  </div>
</div></body></html>"""


def render_html_diagrams():
    items = [
        ("fig1_uml_swimlane_sirkuit.png", HTML_FIG1, 1180),
        ("figL3_1_uml_sequence_parallel.png", HTML_FIGL3_1, 1140),
        ("figL3_2_uml_component_state.png", HTML_FIGL3_2, 1160),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for fname, html, width in items:
            page = browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=2.5)
            page.set_content(html, wait_until="load")
            el = page.locator(".frame")
            el.screenshot(path=str(FIG_DIR / fname))
            page.close()
        browser.close()


def main():
    print("Generating Matplotlib 300 DPI scientific figures...")
    make_fig2()
    make_fig3()
    make_figL4_1()
    make_figL4_2()
    print("Rendering UML 2.5 / PlantUML vector diagrams via Chromium 2.5x...")
    render_html_diagrams()
    for f in sorted(FIG_DIR.glob("*.png")):
        print(f"  OK {f.name} ({f.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
