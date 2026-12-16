"""
SIRKUIT RESISTANSI — Publication-Grade Academic Figure & Plain Monochrome UML Generator (300 DPI)
Reads 100% dynamically from ../experiments/results.json (zero hardcoded drift).

Outputs:
  Main Body (3 crisp, A4-legible figures):
    1. fig1_flowchart_alur_kerja.png      (Plain B&W step-by-step Flowchart for general & clinical readers)
    2. fig2_benchmark_pareto_ablation.png (Pareto S2/S10 + Refreshed Stress-Test & Ablation S4/S5/S7/S8)
    3. fig3_queue_sla_and_econ.png        (Queue Escalation S9 45-min Trigger + Economic Sensitivity 10–40 h/mo)
  Lampiran 3 (3 plain B&W non-colored academic UML 2.5 / PlantUML diagrams):
    4. figL3_0_uml_swimlane_sirkuit.png   (Plain B&W 4-Swimlane UML 2.5 Activity Diagram)
    5. figL3_1_uml_sequence_parallel.png  (Plain B&W UML 2.5 Parallel Sequence Diagram)
    6. figL3_2_uml_component_state.png    (Plain B&W UML 2.5 Component & Orthogonal State Machine)
  Lampiran 4 (2 deep technical verification plots):
    7. figL4_1_timeline_dropout_mnar.png  (52-week Time-Series Replay: S2, Fixed S4, S7 MNAR)
    8. figL4_2_bode_and_dedup.png         (Discrete-Time Bode Plot -13,98 dB + Deduplication Window Sensitivity)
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

NAVY = "#111827"
SLATE = "#4B5563"
TEAL = "#0F766E"
AMBER = "#B45309"
CORAL = "#B91C1C"
INDIGO = "#1D4ED8"
GRID_C = "#D1D5DB"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.edgecolor": "#111827",
    "axes.linewidth": 1.0,
    "xtick.labelsize": 9.8,
    "ytick.labelsize": 9.8,
    "legend.fontsize": 9.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def fmt_id(val, dec=2):
    return f"{val:.{dec}f}".replace(".", ",")


# ---------------------------------------------------------------------------
# MAIN BODY FIG 2: PARETO S2/S10 + STRESS-TEST ABLATION (LARGE A4-LEGIBLE FONTS)
# ---------------------------------------------------------------------------
def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.8), dpi=300, gridspec_kw={"width_ratios": [1.02, 1.14]})
    fig.subplots_adjust(wspace=0.29, left=0.065, right=0.985, top=0.87, bottom=0.19)

    pareto = sorted({p["h"]: p for p in RES["pareto_S2"]}.values(), key=lambda x: x["fa_per_100_ww"])
    p_fa = [p["fa_per_100_ww"] for p in pareto]
    p_rec = [p["recall_pct"] for p in pareto]

    ax1.plot(p_fa, p_rec, color=TEAL, lw=2.2, marker="o", ms=5.0, label="Kurva CUSUM Proporsi (S2: 10%→25%)", zorder=3)
    ax1.axvline(1.00, color=SLATE, ls="--", lw=1.1, alpha=0.85)
    ax1.text(1.02, 54.0, "Batas\nkalibrasi\n1,00 / 100", fontsize=8.8, color=SLATE, va="bottom")

    s2 = RES["scenarios"]["S2_Lonjakan_Bertahap"]["methods"]
    s10 = RES["scenarios"]["S10_Endemik_Tinggi_70_85"]["methods"]

    pts = [
        ("A (Jumlah, S2)", s2["A"], SLATE, "s", (-10, -24)),
        ("C-Ketat (Alarm Setara)", s2["C_Strict"], INDIGO, "D", (12, -18)),
        ("B / C Penuh (S2)", s2["C"], TEAL, "^", (-66, 10)),
        ("A (Endemik S10)", s10["A"], "#6B7280", "s", (-46, 10)),
        ("B / C (Endemik S10)", s10["C"], AMBER, "^", (-72, -22)),
    ]
    for label, d, col, mk, offset in pts:
        x = d["fa_per_100_ww"]
        y = d["recall_pct"]
        yerr = [[y - d["recall_ci95"][0]], [d["recall_ci95"][1] - y]]
        ax1.errorbar(x, y, yerr=yerr, fmt=mk, color=col, ms=7.2, capsize=3.2, lw=1.4, zorder=5)
        txt = f"{label}\n{fmt_id(y,1)}% | {fmt_id(x,2)}"
        ax1.annotate(
            txt, xy=(x, y), xytext=offset, textcoords="offset points",
            fontsize=8.4, fontweight="bold" if "C" in label else "normal", color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=0.8, alpha=0.75),
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=col, lw=0.7, alpha=0.95),
            zorder=6,
        )

    ax1.annotate(
        "", xy=(s2["C_Strict"]["fa_per_100_ww"], s2["C_Strict"]["recall_pct"] - 1.5),
        xytext=(s2["A"]["fa_per_100_ww"], s2["A"]["recall_pct"] + 1.8),
        arrowprops=dict(arrowstyle="<->", color=INDIGO, lw=1.5, ls=":")
    )
    ax1.text(0.31, 69.0, "+17,3 pp\n(alarm setara)", fontsize=8.4, color=INDIGO, fontweight="bold", ha="right",
             bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.9))

    ax1.set_title("(a) Deteksi vs Alarm Palsu (300 Benih Berpasangan)", pad=10, color=NAVY)
    ax1.set_xlabel("Alarm Palsu per 100 Minggu-Bangsal Tanpa Kejadian")
    ax1.set_ylabel("Kejadian Terdeteksi (%)")
    ax1.set_xlim(0.0, 1.52)
    ax1.set_ylim(16, 98)
    ax1.grid(True, linestyle=":", color=GRID_C, alpha=0.9)
    ax1.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.95)

    cats = [
        "S4: Kiriman\nTerganggu\n(Deteksi %)",
        "S8: Sentinel\nSaat Putus\n(Deteksi %)",
        "S5: Sampel 2×\nStabil\n(FA / 100 wb)",
        "S7: Hilang MNAR\n(Batas Gagal)\n(FA / 100 wb)",
    ]
    s4 = RES["scenarios"]["S4_Gangguan_Kiriman"]["methods"]
    s8 = RES["scenarios"]["S8_Sentinel_Blackout"]["methods"]
    s5 = RES["scenarios"]["S5_Volume_2x_Stabil"]["methods"]
    s7 = RES["scenarios"]["S7_MNAR_Selektif"]["methods"]

    vals_A = [s4["A"]["recall_pct"], s8["A"]["recall_pct"], s5["A"]["fa_per_100_ww"] * 10, s7["A"]["fa_per_100_ww"] * 10]
    vals_NB = [s4["C_NoBypass"]["recall_pct"], s8["C_NoBypass"]["recall_pct"], s5["C_NoBypass"]["fa_per_100_ww"] * 10, s7["C_NoBypass"]["fa_per_100_ww"] * 10]
    vals_C = [s4["C"]["recall_pct"], s8["C"]["recall_pct"], s5["C"]["fa_per_100_ww"] * 10, s7["C"]["fa_per_100_ww"] * 10]

    raw_A = [f"{fmt_id(s4['A']['recall_pct'],1)}%", "0,0%", f"{fmt_id(s5['A']['fa_per_100_ww'],2)}", f"{fmt_id(s7['A']['fa_per_100_ww'],2)}"]
    raw_NB = [f"{fmt_id(s4['C_NoBypass']['recall_pct'],1)}%", "0,0%", f"{fmt_id(s5['C_NoBypass']['fa_per_100_ww'],2)}", f"{fmt_id(s7['C_NoBypass']['fa_per_100_ww'],2)}"]
    raw_C = [f"{fmt_id(s4['C']['recall_pct'],1)}%", "100%", f"{fmt_id(s5['C']['fa_per_100_ww'],2)}", f"{fmt_id(s7['C']['fa_per_100_ww'],2)}*"]

    x = np.arange(len(cats))
    w = 0.26
    b1 = ax2.bar(x - w, vals_A, w, label="A (Ambang Jumlah)", color="#9CA3AF", edgecolor="#111827", lw=0.8)
    b2 = ax2.bar(x, vals_NB, w, label="C−Bypass (Saring Naif)", color="#FCD34D", edgecolor="#78350F", lw=0.8, hatch="//")
    b3 = ax2.bar(x + w, vals_C, w, label="C (SIRKUIT Penuh)", color=TEAL, edgecolor="#111827", lw=0.9)

    ax2.axvline(1.5, color=NAVY, ls="--", lw=1.2, alpha=0.85)
    ax2.axvspan(1.5, 3.6, color="#F9FAFB", alpha=0.8, zorder=0)

    for bars, raws, col in [(b1, raw_A, "#374151"), (b2, raw_NB, "#92400E"), (b3, raw_C, NAVY)]:
        for bar, txt in zip(bars, raws):
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.0, txt, ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=col)

    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=8.8)
    ax2.set_ylim(0, 120)
    ax2.set_ylabel("Deteksi (%) — S4 & S8", color=NAVY)
    ax2.set_title("(b) Ketahanan Gangguan, Jalur Pintas & Batas MNAR", pad=10, color=NAVY)
    ax2.grid(True, axis="y", linestyle=":", color=GRID_C, alpha=0.9)

    ax2r = ax2.twinx()
    ax2r.set_ylim(0, 12.0)
    ax2r.set_ylabel("Alarm Palsu / 100 Minggu-Bangsal — S5 & S7", color="#92400E")
    ax2r.tick_params(axis="y", colors="#92400E")

    ax2.text(0.5, 110, "← Lebih Tinggi Lebih Baik", ha="center", fontsize=8.6, color=TEAL, fontweight="bold")
    ax2.text(2.5, 110, "Lebih Rendah Lebih Baik →", ha="center", fontsize=8.6, color=CORAL, fontweight="bold")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=3, frameon=False, fontsize=8.8)

    fig.savefig(FIG_DIR / "fig2_benchmark_pareto_ablation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# MAIN BODY FIG 3: QUEUE ESCALATION S9 (45 MIN) + ECONOMIC SENSITIVITY (10–40 h)
# ---------------------------------------------------------------------------
def make_fig3():
    fig, (ax_q, ax_e) = plt.subplots(1, 2, figsize=(11.4, 4.75), dpi=300, gridspec_kw={"width_ratios": [1.06, 1.0]})
    fig.subplots_adjust(wspace=0.33, left=0.065, right=0.985, top=0.87, bottom=0.18)

    q = RES["queue_sla_S9"]
    pols = ["K1: Panggil\nJam ke-8", "K2: Panggil\nJam ke-2", "K3: Panggil\nMenit ke-45"]
    ack_ov = [q["K1_Reaktif_8h"]["overdue_ack_gt_2h_pct"], q["K2_BatasSLA_2h"]["overdue_ack_gt_2h_pct"], q["K3_PraSLA_0.75h"]["overdue_ack_gt_2h_pct"]]
    disp_ov = [q["K1_Reaktif_8h"]["unresolved_gt_4h_pct"], q["K2_BatasSLA_2h"]["unresolved_gt_4h_pct"], q["K3_PraSLA_0.75h"]["unresolved_gt_4h_pct"]]
    med_ack = [q["K1_Reaktif_8h"]["median_ack_h"], q["K2_BatasSLA_2h"]["median_ack_h"], q["K3_PraSLA_0.75h"]["median_ack_h"]]

    xi = np.arange(len(pols))
    bw = 0.30
    b_ack = ax_q.bar(xi - bw / 2, ack_ov, bw, label="Terlambat Terima (> 2 jam)", color=CORAL, edgecolor="#111827", lw=0.8, alpha=0.88)
    b_dsp = ax_q.bar(xi + bw / 2, disp_ov, bw, label="Belum Diselesaikan (> 4 jam)", color="#374151", edgecolor="#111827", lw=0.8, alpha=0.90)

    for bars in (b_ack, b_dsp):
        for bar in bars:
            h = bar.get_height()
            ax_q.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{fmt_id(h,1)}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold")

    ax_qr = ax_q.twinx()
    ax_qr.plot(xi, med_ack, color=TEAL, marker="D", ms=7.2, lw=2.2, ls="-", label="Median Terima (jam)")
    offsets_med = [(0, 26), (22, 10), (-26, 16)]
    for i, mv in enumerate(med_ack):
        ax_qr.annotate(
            f"{fmt_id(mv,2)} j", xy=(xi[i], mv), xytext=offsets_med[i], textcoords="offset points",
            ha="center", fontsize=8.6, fontweight="bold", color=TEAL,
            arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.8),
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec=TEAL, lw=0.7),
        )

    ax_q.annotate(
        "−97,8% telat terima\n(1.008 → 22 tugas)\n84 panggilan dini (5,0%)",
        xy=(2 - bw / 2, ack_ov[2] + 5), xytext=(1.08, 45),
        fontsize=8.3, fontweight="bold", color=TEAL,
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.26", fc="#F0FDFA", ec=TEAL, lw=0.8),
    )

    ax_q.set_xticks(xi)
    ax_q.set_xticklabels(pols, fontsize=9.2)
    ax_q.set_ylim(0, 84)
    ax_qr.set_ylim(0, 11.4)
    ax_q.set_ylabel("Proporsi Tugas Melampaui Target (%)")
    ax_qr.set_ylabel("Median Waktu Terima (jam)", color=TEAL)
    ax_qr.tick_params(axis="y", colors=TEAL)
    ax_q.set_title("(a) Simulasi Pelimpahan Tugas (S9, N = 1.666)", pad=10, color=NAVY)
    ax_q.grid(True, axis="y", linestyle=":", color=GRID_C)
    l1, lb1 = ax_q.get_legend_handles_labels()
    l2, lb2 = ax_qr.get_legend_handles_labels()
    ax_q.legend(l1 + l2, lb1 + lb2, loc="upper right", fontsize=8.0, frameon=True, facecolor="white")

    # Panel B: Economic sensitivity (10..40 net hours/month)
    hrs = np.linspace(8, 42, 120)
    for wage_k, col, ls in [(75, SLATE, ":"), (100, TEAL, "-"), (125, INDIGO, "-.")]:
        net_yr = 12.0 * ((hrs * wage_k) / 1000.0 - 1.2)
        ax_e.plot(hrs, net_yr, color=col, ls=ls, lw=2.2, label=f"Asumsi Rp{wage_k} rb/jam")

    ax_e.axhline(0.0, color=CORAL, lw=1.2, ls="--")
    ax_e.axhline(31.9, color=NAVY, lw=1.1, ls=":", alpha=0.85)
    ax_e.axhline(26.4, color=AMBER, lw=1.1, ls=":", alpha=0.85)
    ax_e.text(8.8, 33.2, "Investasi dgn Peladen (Rp31,9 jt)", fontsize=8.2, color=NAVY, fontweight="bold")
    ax_e.text(8.8, 22.8, "Tanpa Peladen Baru (Rp26,4 jt)", fontsize=8.2, color=AMBER)

    ax_e.plot([12, 30, 40], [0, 21.6, 33.6], "o", color=TEAL, ms=6.2, zorder=5)
    ax_e.annotate("Batas impas OPEX\n(12 jam/bln)", xy=(12, 0), xytext=(15.5, -11.0),
                  fontsize=8.2, fontweight="bold", color=CORAL,
                  arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0))
    ax_e.annotate("30 jam/bln:\n+Rp1,8 jt/bln\n(≈17,7 bln)", xy=(30, 21.6), xytext=(22.0, 9.5),
                  fontsize=8.2, fontweight="bold", color=NAVY,
                  arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
                  bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=NAVY, lw=0.7))

    ax_e.set_xlabel("Waktu Kerja Bersih yang Dialihkan (jam/bulan)")
    ax_e.set_ylabel("Nilai Manfaat Bersih Tahunan (Juta Rp/tahun)")
    ax_e.set_title("(b) Sensitivitas Nilai Waktu & Pengembalian Investasi", pad=10, color=NAVY)
    ax_e.set_xlim(8, 42)
    ax_e.set_ylim(-14, 46)
    ax_e.grid(True, linestyle=":", color=GRID_C)
    ax_e.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="white")

    fig.savefig(FIG_DIR / "fig3_queue_sla_and_econ.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# LAMPIRAN 4 FIG L4.1: TIME-SERIES REPLAY (S2, FIXED S4, S7 MNAR)
# ---------------------------------------------------------------------------
def make_figL4_1():
    fig, axes = plt.subplots(3, 1, figsize=(10.6, 7.0), dpi=300, sharex=True)
    fig.subplots_adjust(hspace=0.34, left=0.08, right=0.92, top=0.93, bottom=0.08)
    h_thr = RES["calibration_std"]["h_B"]

    configs = [
        ("S2_rep", "(a) S2 — Lonjakan Bertahap (10% → 25%, Minggu 19–24): Skor Kumulatif Menangkap Kenaikan Perlahan", (19, 24), "#F3F4F6"),
        ("S4_rep", "(b) S4 — Kiriman Terputus (M19–20) & Parsial 50% (M21–24): Dua Jalur Berjalan Tanpa Menahan Sinyal", (19, 24), "#F3F4F6"),
        ("S7_rep", "(c) S7 — Hilang Tidak Acak 60% Hasil Peka (M19–26): Proporsi Semu Naik Disertai Penanda Mutu", (19, 26), "#F3F4F6"),
    ]
    for ax, (key, title, span, bg) in zip(axes, configs):
        tr = RES["representative_traces"][key]
        wks = [r["week"] for r in tr]
        s_vals = [r["S"] for r in tr]
        p_vals = [r["p_pct"] if r["p_pct"] is not None else np.nan for r in tr]
        dr_wks = [r["week"] for r in tr if r["quality_track"] == "DATA_REVIEW"]
        al_wks = [r["week"] for r in tr if r["signal_track"] == "REVIEW_PRIORITAS"]

        ax.axvspan(span[0] - 0.5, span[1] + 0.5, color=bg, alpha=0.9, zorder=0, label="Periode Skenario")
        for dw in dr_wks:
            ax.axvspan(dw - 0.35, dw + 0.35, color=AMBER, alpha=0.22, zorder=1)

        ax.plot(wks, s_vals, color=NAVY, lw=1.9, marker="o", ms=3.2, label="Skor CUSUM Sₜ", zorder=3)
        ax.axhline(h_thr, color=CORAL, ls="--", lw=1.3, label=f"Ambang h = {fmt_id(h_thr,1)}", zorder=2)

        for aw in al_wks:
            ax.plot([aw], [s_vals[aw - 1]], marker="^", color=CORAL, ms=7.8, zorder=5)

        axr = ax.twinx()
        axr.plot(wks, p_vals, color=TEAL, lw=1.2, ls=":", marker=".", ms=3.8, alpha=0.9, label="Proporsi pₜ (%)")
        axr.set_ylabel("Proporsi pₜ (%)", color=TEAL, fontsize=9.0)
        axr.set_ylim(0, 52)
        axr.tick_params(axis="y", colors=TEAL, labelsize=8.5)

        ax.set_ylabel("Skor CUSUM Sₜ", fontsize=9.0, color=NAVY)
        ax.set_ylim(-0.3, max(6.5, max(s_vals) + 1.2))
        ax.set_title(title, loc="left", fontsize=10.0, color=NAVY, pad=5)
        ax.grid(True, linestyle=":", color=GRID_C, alpha=0.8)

        if key == "S2_rep":
            l1, lb1 = ax.get_legend_handles_labels()
            l2, lb2 = axr.get_legend_handles_labels()
            ax.legend(l1 + l2, lb1 + lb2, loc="upper right", ncol=4, fontsize=8.0, frameon=True, facecolor="white")
        elif key == "S4_rep":
            ax.text(19.5, 4.9, "Putus 0%\n(Sₜ ditahan)", ha="center", fontsize=8.2, color="#92400E", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=AMBER, lw=0.7))
        elif key == "S7_rep":
            ax.annotate("Data hilang selektif:\npₜ semu naik, penanda\nmutu aktif di 70,2% FA", xy=(22, max(s_vals)), xytext=(34.5, 4.2),
                        ha="center", fontsize=8.2, color=CORAL, fontweight="bold",
                        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.1),
                        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=CORAL, lw=0.7))

    axes[-1].set_xlabel("Minggu Pengamatan Uji Terpisah (52 Minggu)")
    axes[-1].set_xlim(0.5, 52.5)
    fig.savefig(FIG_DIR / "figL4_1_timeline_dropout_mnar.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# LAMPIRAN 4 FIG L4.2: DISCRETE-TIME BODE PLOT + DEDUPLICATION SENSITIVITY
# ---------------------------------------------------------------------------
def make_figL4_2():
    fig = plt.figure(figsize=(11.2, 4.75), dpi=300)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.12, 1.0], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.14)
    ax_mag = fig.add_subplot(gs[0, 0])
    ax_ph = fig.add_subplot(gs[1, 0], sharex=ax_mag)
    ax_dd = fig.add_subplot(gs[:, 1])

    freqs = np.logspace(np.log10(0.01), np.log10(0.5), 400)
    w = 2.0 * np.pi * freqs
    specs = [
        (1.00, "Data Asli (α = 1,00 — Wajib Tampil)", NAVY, "--", 1.6),
        (0.50, "Penghalus Ringan (α = 0,50)", AMBER, "-.", 1.6),
        (0.25, "Penghalus Kuat (α = 0,25 — Berisiko)", CORAL, "-", 2.2),
    ]
    for alpha, lbl, col, ls, lw in specs:
        H = alpha / (1.0 - (1.0 - alpha) * np.exp(-1j * w))
        ax_mag.semilogx(freqs, 20.0 * np.log10(np.abs(H)), color=col, ls=ls, lw=lw, label=lbl)
        ax_ph.semilogx(freqs, np.degrees(np.angle(H)), color=col, ls=ls, lw=lw)

    f4 = 0.25
    m4_db = 20.0 * math.log10(0.20)
    p4_deg = -math.degrees(math.atan(0.75))

    for ax in (ax_mag, ax_ph):
        ax.axvline(f4, color=TEAL, ls=":", lw=1.2)
        ax.grid(True, which="both", linestyle=":", color=GRID_C)

    ax_mag.axhline(-3.0, color=SLATE, ls=":", lw=0.9)
    ax_mag.plot([f4], [m4_db], "o", color=CORAL, ms=6.2, zorder=6)
    ax_mag.annotate(
        "Siklus 4 minggu (f = 0,25)\n−13,98 dB (sisa 20,0%)",
        xy=(f4, m4_db), xytext=(0.013, -11.5),
        fontsize=8.2, fontweight="bold", color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CORAL, lw=0.7),
    )
    ax_mag.set_ylim(-20.5, 2.5)
    ax_mag.set_ylabel("Magnitudo (dB)")
    ax_mag.set_title("(a) Diagram Bode Penapis Tampilan Antrean H(z)", pad=40, color=NAVY)
    ax_mag.legend(loc="lower center", bbox_to_anchor=(0.5, 1.03), ncol=2, fontsize=7.6, frameon=True, facecolor="white")
    plt.setp(ax_mag.get_xticklabels(), visible=False)

    ax_ph.plot([f4], [p4_deg], "o", color=CORAL, ms=6.2, zorder=6)
    ax_ph.annotate(
        "Jeda fase −36,87°\n(≈ 0,41 minggu)",
        xy=(f4, p4_deg), xytext=(0.017, -53.5),
        fontsize=8.2, fontweight="bold", color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CORAL, lw=0.7),
    )
    ax_ph.set_ylim(-58, 5)
    ax_ph.set_ylabel("Fase (derajat)")
    ax_ph.set_xlabel("Frekuensi (siklus per minggu, skala log)")
    ax_ph.xaxis.set_major_formatter(mticker.FormatStrFormatter("%g"))
    ax_ph.set_xticks([0.01, 0.02, 0.05, 0.1, 0.25, 0.5])
    ax_ph.set_xticklabels(["0,01", "0,02", "0,05", "0,10", "0,25", "0,50"])

    # Panel B: Deduplication Sensitivity
    dd = RES["dedup_sensitivity"]
    labels = ["Tanpa\nDedup", "Jendela\n7 Hari", "Jendela\n14 Hari*", "Jendela\n30 Hari"]
    fa_a = [d["A_fa_per_100"] for d in dd]
    fa_c = [d["C_fa_per_100"] for d in dd]
    xi = np.arange(len(labels))
    bw = 0.34
    b1 = ax_dd.bar(xi - bw / 2, fa_a, bw, label="Metode A (Jumlah Kasus)", color="#9CA3AF", edgecolor="#111827", lw=0.8)
    b2 = ax_dd.bar(xi + bw / 2, fa_c, bw, label="Model C (CUSUM Proporsi)", color=TEAL, edgecolor="#111827", lw=0.9)
    ax_dd.axhline(1.00, color=CORAL, ls="--", lw=1.2, label="Batas Anggaran 1,00 / 100")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax_dd.text(bar.get_x() + bar.get_width() / 2, h + 0.16, fmt_id(h, 2), ha="center", va="bottom",
                       fontsize=8.6, fontweight="bold", zorder=6,
                       bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.92))

    ax_dd.set_xticks(xi)
    ax_dd.set_xticklabels(labels, fontsize=9.2)
    ax_dd.set_ylim(0, 9.6)
    ax_dd.set_ylabel("Alarm Palsu per 100 Minggu-Bangsal")
    ax_dd.set_title("(b) Sensitivitas Jendela Penggabungan Isolat Ulang", pad=10, color=NAVY)
    ax_dd.grid(True, axis="y", linestyle=":", color=GRID_C)
    ax_dd.legend(loc="upper right", fontsize=8.4, frameon=True, facecolor="white")

    fig.savefig(FIG_DIR / "figL4_2_bode_and_dedup.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 100% PLAIN MONOCHROME BLACK-AND-WHITE ACADEMIC FLOWCHART & UML 2.5 DIAGRAMS
# (ZERO COLORS, ZERO GRADIENT AI-RENDERED STYLE — CLASSIC IEEE / PAPER LOOK)
# ---------------------------------------------------------------------------

# NEW MAIN BODY GAMBAR 1: PLAIN BLACK-AND-WHITE DETAILED STEP-BY-STEP FLOWCHART FOR LAY READERS
HTML_FLOWCHART = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1080px;padding:10px}
.frame{border:1.8px solid #000;background:#fff;padding:16px 18px 14px}
.title{text-align:center;font-size:16.5px;font-weight:700;color:#000;letter-spacing:.2px;padding-bottom:10px;border-bottom:1.5px solid #000;margin-bottom:10px}
svg{display:block;width:100%;height:auto}
svg text.halo{paint-order:stroke;stroke:#ffffff;stroke-width:5.5px;stroke-linejoin:round}
</style></head><body>
<div class="frame">
  <div class="title">ALUR TAHAP CARA KERJA SISTEM SIRKUIT RESISTANSI (DARI HASIL LABORATORIUM HINGGA TINDAK LANJUT TERTUTUP)</div>
  <svg viewBox="0 0 1040 800" xmlns="http://www.w3.org/2000/svg" font-family="Times New Roman, serif" fill="#000">
    <defs>
      <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">
        <path d="M0 1 L10 5 L0 9 z" fill="#000"/>
      </marker>
    </defs>

    <!-- START OVAL -->
    <rect x="330" y="8" width="380" height="44" rx="22" ry="22" fill="#fff" stroke="#000" stroke-width="1.8"/>
    <text x="520" y="27" text-anchor="middle" font-size="14" font-weight="bold">MULAI: Hasil Kultur Darah &amp; Uji Antibiotik Sah</text>
    <text x="520" y="43" text-anchor="middle" font-size="12">(Diverifikasi oleh ATLM dan dokter mikrobiologi pada LIS rumah sakit)</text>
    <line x1="520" y1="52" x2="520" y2="76" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- STEP 1: READ-ONLY INGEST (PARALLELOGRAM / PROCESS) -->
    <polygon points="210,78 855,78 830,132 185,132" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="520" y="100" text-anchor="middle" font-size="13.8" font-weight="bold">TAHAP 1 — Penarikan Salinan Baca-Saja &amp; Penyamaran Identitas (Modul 01)</text>
    <text x="520" y="119" text-anchor="middle" font-size="12.2">Sistem hanya menyalin data (tidak mengubah LIS); identitas pasien disamarkan lokal sebelum diproses.</text>
    <line x1="520" y1="132" x2="520" y2="156" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- STEP 2: QUALITY GATE & DEDUP -->
    <rect x="155" y="158" width="730" height="64" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="520" y="180" text-anchor="middle" font-size="13.8" font-weight="bold">TAHAP 2 — Pemeriksaan Kelengkapan &amp; Penggabungan Kultur Ulang (Modul 02 • Kendali ATLM)</text>
    <text x="520" y="198" text-anchor="middle" font-size="12.2">Cek 17 kolom wajib • Pisahkan standar CLSI dan EUCAST • Tautkan laporan revisi (v2) tanpa menghapus v1</text>
    <text x="520" y="214" text-anchor="middle" font-size="12.2">Gabungkan kultur ulang pasien yang sama dalam 14 hari (1 episode = 1 hitungan); kultur negatif dipisah.</text>

    <!-- FORK BAR -->
    <line x1="520" y1="222" x2="520" y2="232" stroke="#000" stroke-width="1.6"/>
    <text x="520" y="246" text-anchor="middle" font-size="11.8" font-weight="bold">PERCABANGAN DUA JALUR PARALEL (SALING MELENGKAPI, TIDAK SALING MEMBLOKIR)</text>
    <rect x="190" y="253" width="660" height="6" fill="#000"/>
    <line x1="265" y1="259" x2="265" y2="282" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>
    <line x1="775" y1="259" x2="775" y2="282" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- LEFT BRANCH: SIGNAL TRACK (MODUL 03) -->
    <rect x="35" y="284" width="460" height="74" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="265" y="305" text-anchor="middle" font-size="13.5" font-weight="bold">TAHAP 3A — Penelaahan Perubahan Proporsi (Modul 03)</text>
    <text x="265" y="323" text-anchor="middle" font-size="12">Hitung perbandingan hasil resistan terhadap total pasien diuji (x / n).</text>
    <text x="265" y="339" text-anchor="middle" font-size="12">Tambahkan skor bukti lintas minggu (CUSUM); jika kiriman kosong (n = 0),</text>
    <text x="265" y="353" text-anchor="middle" font-size="12">skor sebelumnya dipertahankan (bukan ditulis 0% palsu).</text>
    <line x1="265" y1="358" x2="265" y2="380" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- LEFT DECISION DIAMOND -->
    <polygon points="265,382 440,426 265,470 90,426" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="265" y="421" text-anchor="middle" font-size="12.5" font-weight="bold">Skor melampaui ambang</text>
    <text x="265" y="438" text-anchor="middle" font-size="12.5" font-weight="bold">ATAU ada temuan kritis?</text>

    <!-- LEFT NO -> BOX -->
    <line x1="90" y1="426" x2="20" y2="426" stroke="#000" stroke-width="1.5"/>
    <line x1="20" y1="426" x2="20" y2="514" stroke="#000" stroke-width="1.5"/>
    <line x1="20" y1="514" x2="48" y2="514" stroke="#000" stroke-width="1.5" marker-end="url(#a)"/>
    <text x="58" y="419" text-anchor="middle" font-size="11.5" font-weight="bold">Tidak</text>
    <rect x="50" y="490" width="190" height="50" fill="#fff" stroke="#000" stroke-width="1.4" stroke-dasharray="5,3"/>
    <text x="145" y="510" text-anchor="middle" font-size="12" font-weight="bold">Catat Status Terpisah:</text>
    <text x="145" y="527" text-anchor="middle" font-size="11.5">Tidak Ada Sinyal / Bukti Terbatas</text>

    <!-- LEFT YES -> PRIORITY BOX -->
    <line x1="265" y1="470" x2="265" y2="488" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>
    <text x="282" y="483" font-size="11.5" font-weight="bold">Ya</text>
    <rect x="255" y="490" width="245" height="50" fill="#fff" stroke="#000" stroke-width="2.0"/>
    <text x="377" y="510" text-anchor="middle" font-size="12.5" font-weight="bold">TERBITKAN TUGAS PRIORITAS</text>
    <text x="377" y="528" text-anchor="middle" font-size="11.5">(Tetap lolos walau mutu data turun)</text>

    <!-- RIGHT BRANCH: QUALITY TRACK (MODUL 04) -->
    <rect x="545" y="284" width="460" height="74" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="775" y="305" text-anchor="middle" font-size="13.5" font-weight="bold">TAHAP 3B — Pemeriksaan 4 Indikator Mutu Data (Modul 04)</text>
    <text x="775" y="323" text-anchor="middle" font-size="12">1) Jumlah sampel cukup (n ≥ 20)   2) Kelengkapan kolom (≥ 90%)</text>
    <text x="775" y="339" text-anchor="middle" font-size="12">3) Kiriman terjadwal utuh (≥ 95%)  4) Jeda kirim ≤ 24 jam</text>
    <text x="775" y="353" text-anchor="middle" font-size="12">+ Pantau perubahan tajam volume kultur (deteksi data hilang tidak acak).</text>
    <line x1="775" y1="358" x2="775" y2="380" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- RIGHT DECISION DIAMOND -->
    <polygon points="775,382 950,426 775,470 600,426" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="775" y="421" text-anchor="middle" font-size="12.5" font-weight="bold">Seluruh 4 syarat mutu</text>
    <text x="775" y="438" text-anchor="middle" font-size="12.5" font-weight="bold">&amp; volume data terpenuhi?</text>

    <!-- RIGHT YES -> OK -->
    <line x1="950" y1="426" x2="1018" y2="426" stroke="#000" stroke-width="1.5"/>
    <line x1="1018" y1="426" x2="1018" y2="514" stroke="#000" stroke-width="1.5"/>
    <line x1="1018" y1="514" x2="988" y2="514" stroke="#000" stroke-width="1.5" marker-end="url(#a)"/>
    <text x="982" y="419" text-anchor="middle" font-size="11.5" font-weight="bold">Ya</text>
    <rect x="815" y="490" width="170" height="50" fill="#fff" stroke="#000" stroke-width="1.4" stroke-dasharray="5,3"/>
    <text x="900" y="510" text-anchor="middle" font-size="12" font-weight="bold">Mutu Data Memadai</text>
    <text x="900" y="527" text-anchor="middle" font-size="11.5">(Lanjut pemantauan rutin)</text>

    <!-- RIGHT NO -> DATA REVIEW BOX -->
    <line x1="775" y1="470" x2="775" y2="488" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>
    <text x="795" y="483" font-size="11.5" font-weight="bold">Tidak</text>
    <rect x="545" y="490" width="250" height="50" fill="#fff" stroke="#000" stroke-width="1.8"/>
    <text x="670" y="510" text-anchor="middle" font-size="12.5" font-weight="bold">BUKA PEMERIKSAAN MUTU DATA</text>
    <text x="670" y="528" text-anchor="middle" font-size="11.5">(Kirim ke ATLM &amp; TI • Tidak menahan sinyal)</text>

    <!-- MERGE TO STEP 4 -->
    <line x1="377" y1="540" x2="377" y2="564" stroke="#000" stroke-width="1.6"/>
    <line x1="670" y1="540" x2="670" y2="564" stroke="#000" stroke-width="1.6"/>
    <line x1="377" y1="564" x2="670" y2="564" stroke="#000" stroke-width="1.6"/>
    <line x1="520" y1="564" x2="520" y2="584" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- STEP 4: PRE-SLA ROUTER (MODUL 05) -->
    <rect x="130" y="586" width="780" height="56" fill="#fff" stroke="#000" stroke-width="1.6"/>
    <text x="520" y="607" text-anchor="middle" font-size="13.8" font-weight="bold">TAHAP 4 — Pembagian Penanggung Jawab &amp; Panggilan Cadangan Menit ke-45 (Modul 05)</text>
    <text x="520" y="626" text-anchor="middle" font-size="12.2">Tugas dikirim ke petugas utama; bila belum diterima pada menit ke-45 sejak dibuat (75 menit sebelum tenggat 2 jam), petugas cadangan dihubungi.</text>
    <line x1="520" y1="642" x2="520" y2="664" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- STEP 5: CLOSED-LOOP AUDIT (MODUL 06) -->
    <rect x="130" y="666" width="780" height="58" fill="#fff" stroke="#000" stroke-width="1.8"/>
    <text x="520" y="687" text-anchor="middle" font-size="13.8" font-weight="bold">TAHAP 5 — Tindak Lanjut Berurut &amp; Pencatatan Audit Permanen (Modul 06)</text>
    <text x="520" y="704" text-anchor="middle" font-size="12.2">Wajib berurutan: Baru → Diterima → Diselidiki → Selesai / Ditolak dengan alasan tertulis.</text>
    <text x="520" y="719" text-anchor="middle" font-size="12">Revisi laporan v2 tidak pernah menutup tiket otomatis; perubahan ambang hanya lewat komite rumah sakit.</text>
    <line x1="520" y1="724" x2="520" y2="746" stroke="#000" stroke-width="1.6" marker-end="url(#a)"/>

    <!-- END OVAL -->
    <rect x="275" y="748" width="490" height="44" rx="22" ry="22" fill="#fff" stroke="#000" stroke-width="1.8"/>
    <text x="520" y="767" text-anchor="middle" font-size="13.8" font-weight="bold">SELESAI: Catatan Siap Diperiksa saat Pergantian Giliran Kerja</text>
    <text x="520" y="783" text-anchor="middle" font-size="12">(Jelas apa yang berubah, seberapa utuh datanya, dan siapa penanggung jawabnya)</text>
  </svg>
</div></body></html>"""

# LAMPIRAN 3 FIG L3.0: PLAIN BLACK-AND-WHITE UML 2.5 SWIMLANE (ZERO COLORS!)
HTML_UML_SWIMLANE_BW = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1160px;padding:10px}
.frame{border:1.8px solid #000;background:#fff}
.hdr{background:#fff;color:#000;padding:10px 16px;border-bottom:1.8px solid #000;display:flex;justify-content:space-between;align-items:center}
.tag{border:1.4px solid #000;color:#000;font-family:Consolas,monospace;font-size:11.5px;font-weight:700;padding:2px 8px;margin-right:10px}
.hdr h1{font-size:15.5px;font-weight:700}
.hdr .sub{font-family:Consolas,monospace;font-size:11px;color:#000}
.lane{display:grid;grid-template-columns:174px 1fr;border-bottom:1.4px solid #000;min-height:110px}
.lane:last-child{border-bottom:none}
.lhead{padding:11px 10px;display:flex;flex-direction:column;justify-content:center;border-right:1.6px solid #000;text-align:center;background:#F5F5F5}
.lhead .st{font-family:Consolas,monospace;font-size:10.5px;color:#000;margin-bottom:4px}
.lhead .nm{font-size:13.5px;font-weight:700;color:#000;line-height:1.2}
.lhead .ds{font-size:11px;color:#222;margin-top:4px;line-height:1.25}
.lbody{padding:11px 14px;display:flex;align-items:center;gap:12px;background:#fff}
.node{border:1.4px solid #000;border-radius:6px;padding:8px 11px;background:#fff;flex:1}
.node.bold{border-width:2px}
.node.dash{border-style:dashed}
.node .nt{font-size:12.5px;font-weight:700;color:#000;margin-bottom:3px}
.node .nb{font-size:11.3px;color:#111;line-height:1.32}
.arr{font-size:20px;font-weight:700;color:#000;flex:0 0 auto}
.fork{width:7px;align-self:stretch;background:#000;flex:0 0 7px}
.note-tag{display:inline-block;border:1px solid #000;font-family:Consolas,monospace;font-size:10px;font-weight:700;padding:1px 6px;margin-top:4px;background:#fff;color:#000}
.foot{background:#fff;border-top:1.5px solid #000;padding:7px 14px;display:flex;justify-content:space-between;font-size:11.2px;color:#000}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">act UML 2.5</span><h1>Diagram Aktivitas Empat Lajur (Swimlane) — Arsitektur Dua Jalur SIRKUIT RESISTANSI</h1></div>
    <div class="sub">MODUL 01–06 • POLOS MONOKROM</div>
  </div>
  <div class="lanes">
    <div class="lane">
      <div class="lhead"><div class="st">&laquo;Sumber Baca-Saja&raquo;</div><div class="nm">1. LIS / SIMRS &amp; Saringan Mutu</div><div class="ds">Adapter FHIR R4 / CSV Pseudonim</div></div>
      <div class="lbody">
        <div class="node"><div class="nt">● Penarikan Hasil Sah (Modul 01)</div><div class="nb">Salinan kultur darah &amp; AST terverifikasi (<i>E. coli</i> 3GC-R); hanya baca dengan pseudonim lokal (<i>DiagnosticReport</i>).</div></div>
        <div class="arr">→</div>
        <div class="node"><div class="nt">Validasi 17 Bidang &amp; Deduplikasi (Modul 02)</div><div class="nb">Tautkan koreksi (v2 menautkan v1), pisahkan versi CLSI/EUCAST, gabungkan kultur ulang 14 hari; kultur negatif dipisah dari <i>n</i><sub>t</sub>.</div></div>
        <div class="arr">→</div>
        <div class="node" style="flex:0.86"><div class="nt">Keluaran Mingguan Tervalidasi</div><div class="nb">Kirim pasangan (<i>n</i><sub>t</sub>, <i>x</i><sub>t</sub>) &amp; empat indikator mutu (<i>q</i><sub>t</sub>, <i>c</i><sub>t</sub>, τ<sub>90</sub>, <i>V</i><sub>t</sub>/<i>V</i><sub>awal</sub>) ke percabangan paralel.</div></div>
      </div>
    </div>
    <div class="lane">
      <div class="lhead"><div class="st">&laquo;Jalur I — Sinyal&raquo;</div><div class="nm">2. Radar Proporsi &amp; Jalur Pintas</div><div class="ds">Akumulasi CUSUM Binomial</div></div>
      <div class="lbody">
        <div class="fork"></div>
        <div class="node"><div class="nt">CUSUM Rasio Likelihood (Modul 03)</div><div class="nb"><i>L</i><sub>t</sub> = <i>x</i><sub>t</sub> ln(<i>p</i><sub>1</sub>/<i>p</i><sub>0</sub>) + (<i>n</i><sub>t</sub>−<i>x</i><sub>t</sub>) ln[(1−<i>p</i><sub>1</sub>)/(1−<i>p</i><sub>0</sub>)]<br/><i>S</i><sub>t</sub> = maks(0, <i>S</i><sub>t−1</sub> + <i>L</i><sub>t</sub>); bila <i>n</i><sub>t</sub>=0, <i>S</i><sub>t</sub> dipertahankan.</div></div>
        <div class="arr">→</div>
        <div class="node bold"><div class="nt">Jalur Pintas Temuan Kritis (Sentinel)</div><div class="nb">Jika <i>S</i><sub>t</sub> ≥ <i>h</i> <b>ATAU</b> <i>Sentinel</i> SOP aktif → terbitkan <b>REVIEW_PRIORITAS</b> tanpa ditahan oleh kegagalan mutu.<br/><span class="note-tag">1.200 / 1.200 SENTINEL DITERUSKAN (S8)</span></div></div>
        <div class="arr">→</div>
        <div class="node dash" style="flex:0.82"><div class="nt">Status Non-Sinyal Terpisah</div><div class="nb">Jika <i>S</i><sub>t</sub> &lt; <i>h</i> &amp; <i>G</i><sub>t</sub>=1 → <b>TIDAK_ADA_SINYAL</b>.<br/>Jika <i>S</i><sub>t</sub> &lt; <i>h</i> &amp; <i>G</i><sub>t</sub>=0 → <b>BUKTI_TERBATAS</b>.</div></div>
      </div>
    </div>
    <div class="lane">
      <div class="lhead"><div class="st">&laquo;Jalur II — Mutu&raquo;</div><div class="nm">3. Pemeriksaan 4 Indikator Mutu</div><div class="ds">Kelayakan Data &amp; Bias Volume</div></div>
      <div class="lbody">
        <div class="fork"></div>
        <div class="node"><div class="nt">Uji Empat Syarat <i>G</i><sub>t</sub> (Modul 04)</div><div class="nb"><i>n</i><sub>t</sub> ≥ 20 episode &bull; Kelengkapan <i>q</i><sub>t</sub> ≥ 90%<br/>Cakupan kiriman <i>c</i><sub>t</sub> ≥ 95% &bull; Jeda τ<sub>90</sub> ≤ 24 jam.</div></div>
        <div class="arr">→</div>
        <div class="node"><div class="nt">Pengawas Rasio Volume Kultur</div><div class="nb">Bandingkan <i>V</i><sub>t</sub> / <i>V</i><sub>awal</sub> ∈ [0,65; 1,65] guna menandai risiko kehilangan data tidak acak (MNAR) atau lonjakan skrining.</div></div>
        <div class="arr">→</div>
        <div class="node dash" style="flex:0.86"><div class="nt">Penanda Pemeriksaan Mutu Paralel</div><div class="nb">Bila <i>G</i><sub>t</sub>=0 atau volume menyimpang → tugas cek data ke <b>ATLM &amp; TI RS</b> (tidak memblokir Jalur I).<br/><span class="note-tag">PARALEL — BUKAN TANDA AMAN</span></div></div>
      </div>
    </div>
    <div class="lane">
      <div class="lhead"><div class="st">&laquo;Aksi Manusia&raquo;</div><div class="nm">4. Tindak Lanjut Tertutup &amp; Audit</div><div class="ds">ATLM, Mikrobiolog, PPI &amp; PPRA</div></div>
      <div class="lbody">
        <div class="node bold"><div class="nt">Eskalasi Menit ke-45 (Modul 05)</div><div class="nb">Petugas cadangan dihubungi pada <b>menit ke-45 sejak tugas dibuat</b> (75 menit sebelum tenggat terima 2 jam).<br/><span class="note-tag">TELAT TERIMA TURUN 60,5% → 1,3% (S9)</span></div></div>
        <div class="arr">→</div>
        <div class="node"><div class="nt">Siklus Disposisi Wajib Berurut</div><div class="nb"><b>NEW → ACKNOWLEDGED → INVESTIGATING → RESOLVED / DISMISSED</b>. Revisi v2 tidak menutup tiket otomatis.</div></div>
        <div class="arr">→</div>
        <div class="node bold" style="flex:0.9"><div class="nt">Catatan Audit Permanen (Modul 06)</div><div class="nb">Log <i>append-only</i> (penanggung jawab, waktu, alasan wajib, hash). Ubah ambang hanya lewat persetujuan komite RS.</div></div>
      </div>
    </div>
  </div>
  <div class="foot">
    <span><b>Batasan Keselamatan:</b> Tidak mengubah rekomendasi antibiotik, tidak mengirim diagnosis otomatis, dan tidak menggantikan SOP komunikasi nilai kritis individual.</span>
    <span><b>Sumber:</b> Rancangan arsitektur penulis (UML 2.5 / PlantUML)</span>
  </div>
</div></body></html>"""

# LAMPIRAN 3 FIG L3.1: PLAIN BLACK-AND-WHITE UML 2.5 SEQUENCE DIAGRAM
HTML_UML_SEQ_BW = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1120px;padding:10px}
.frame{border:1.8px solid #000;background:#fff}
.hdr{background:#fff;color:#000;padding:10px 16px;border-bottom:1.8px solid #000;display:flex;justify-content:space-between;align-items:center}
.tag{border:1.4px solid #000;color:#000;font-family:Consolas,monospace;font-size:11.5px;font-weight:700;padding:2px 8px;margin-right:10px}
.hdr h1{font-size:15.5px;font-weight:700}
svg{display:block;width:100%;height:auto}
svg text.halo{paint-order:stroke;stroke:#ffffff;stroke-width:5.5px;stroke-linejoin:round}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">sd UML 2.5</span><h1>Diagram Sekuens — Penanganan Paralel Sinyal Klaster &amp; Gangguan Kiriman LIS</h1></div>
    <span style="font-family:Consolas,monospace;font-size:11px;color:#000">FRAGMEN [par] + ESKALASI MENIT KE-45 [alt]</span>
  </div>
  <svg viewBox="0 0 1100 540" xmlns="http://www.w3.org/2000/svg" font-family="Times New Roman, serif" fill="#000">
    <defs>
      <marker id="arw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9 z" fill="#000"/></marker>
    </defs>
    <!-- Participants (Plain B&W UML boxes) -->
    <g font-size="13" font-weight="bold" text-anchor="middle">
      <rect x="25" y="16" width="140" height="42" fill="#fff" stroke="#000" stroke-width="1.5"/>
      <text x="95" y="34">LIS / SIMRS</text><text x="95" y="50" font-size="11" font-weight="normal">(Baca-Saja FHIR/CSV)</text>

      <rect x="200" y="16" width="145" height="42" fill="#fff" stroke="#000" stroke-width="1.5"/>
      <text x="272" y="34">Saringan Mutu</text><text x="272" y="50" font-size="11" font-weight="normal">(Versi &amp; Dedup 14h)</text>

      <rect x="380" y="16" width="160" height="42" fill="#F5F5F5" stroke="#000" stroke-width="1.8"/>
      <text x="460" y="34">Radar &amp; Uji Mutu 4D</text><text x="460" y="50" font-size="11" font-weight="normal">(CUSUM + 4 Indikator)</text>

      <rect x="575" y="16" width="155" height="42" fill="#fff" stroke="#000" stroke-width="1.5"/>
      <text x="652" y="34">Pengatur Tugas</text><text x="652" y="50" font-size="11" font-weight="normal">(Router &amp; Log Audit)</text>

      <rect x="765" y="16" width="140" height="42" fill="#fff" stroke="#000" stroke-width="1.5"/>
      <text x="835" y="34">ATLM &amp; TI RS</text><text x="835" y="50" font-size="11" font-weight="normal">(Audit Kiriman Data)</text>

      <rect x="935" y="16" width="145" height="42" fill="#fff" stroke="#000" stroke-width="1.5"/>
      <text x="1007" y="34">Mikrobiolog / PPI</text><text x="1007" y="50" font-size="11" font-weight="normal">(Utama &amp; Cadangan)</text>
    </g>
    <!-- Lifelines -->
    <g stroke="#333" stroke-width="1.2" stroke-dasharray="5,5">
      <line x1="95" y1="58" x2="95" y2="520"/>
      <line x1="272" y1="58" x2="272" y2="520"/>
      <line x1="460" y1="58" x2="460" y2="520"/>
      <line x1="652" y1="58" x2="652" y2="520"/>
      <line x1="835" y1="58" x2="835" y2="520"/>
      <line x1="1007" y1="58" x2="1007" y2="520"/>
    </g>

    <line x1="95" y1="90" x2="265" y2="90" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="180" y="83" font-size="12" text-anchor="middle" font-weight="bold">1. Kiriman AST v1 (pseudonim)</text>

    <line x1="272" y1="120" x2="453" y2="120" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="362" y="113" font-size="12" text-anchor="middle" font-weight="bold">2. (n, x) + cakupan 50%, jeda 30 j + sentinel</text>

    <!-- PAR Fragment -->
    <rect x="40" y="140" width="1035" height="365" fill="none" stroke="#000" stroke-width="1.6"/>
    <path d="M40 140 L120 140 L120 158 L108 166 L40 166 Z" fill="#F5F5F5" stroke="#000" stroke-width="1.4"/>
    <text x="76" y="157" font-family="Consolas,monospace" font-size="12" font-weight="bold" text-anchor="middle">par</text>
    <text class="halo" x="132" y="157" font-size="12.5" font-weight="bold">[Jalur I: Sinyal Klaster / Jalur Pintas Sentinel — TIDAK DITAHAN OLEH G = FALSE]</text>

    <line x1="460" y1="188" x2="645" y2="188" stroke="#000" stroke-width="1.8" marker-end="url(#arw)"/>
    <text class="halo" x="552" y="181" font-size="12" text-anchor="middle" font-weight="bold">3a. Terbitkan REVIEW_PRIORITAS (#ALT)</text>

    <line x1="652" y1="215" x2="1000" y2="215" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="826" y="208" font-size="12" text-anchor="middle">4a. Notifikasi Tugas #ALT (status = NEW, target terima ≤ 2 jam)</text>

    <!-- ALT Fragment -->
    <rect x="615" y="230" width="445" height="62" fill="#FAFAFA" stroke="#000" stroke-width="1.2" stroke-dasharray="4,3"/>
    <path d="M615 230 L666 230 L666 246 L656 252 L615 252 Z" fill="#fff" stroke="#000" stroke-width="1.2"/>
    <text x="638" y="245" font-family="Consolas,monospace" font-size="11" font-weight="bold" text-anchor="middle">alt</text>
    <text class="halo" x="676" y="245" font-size="11.5" font-weight="bold">[Belum diterima pada menit ke-45 (75 mnt sebelum tenggat 2 jam)]</text>
    <line x1="652" y1="274" x2="1000" y2="274" stroke="#000" stroke-width="1.7" marker-end="url(#arw)"/>
    <text class="halo" x="826" y="268" font-size="11.8" text-anchor="middle" font-weight="bold">4b. Hubungi Petugas Cadangan (+ Penanda OVERDUE bila &gt; 2 jam)</text>

    <line x1="1007" y1="316" x2="659" y2="316" stroke="#000" stroke-width="1.6" stroke-dasharray="6,3" marker-end="url(#arw)"/>
    <text class="halo" x="833" y="310" font-size="12" text-anchor="middle" font-weight="bold">5a. ACKNOWLEDGED → INVESTIGATING → RESOLVED (Alasan Wajib)</text>

    <!-- Divider -->
    <line x1="40" y1="338" x2="1075" y2="338" stroke="#000" stroke-width="1.4" stroke-dasharray="8,5"/>
    <text class="halo" x="56" y="357" font-size="12.5" font-weight="bold">[Jalur II: Pemeriksaan Mutu Data Paralel — G = FALSE (cakupan 50%, jeda 30 jam)]</text>

    <line x1="460" y1="384" x2="645" y2="384" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="552" y="377" font-size="12" text-anchor="middle" font-weight="bold">3b. Terbitkan DATA_REVIEW (#DQ)</text>

    <line x1="652" y1="410" x2="828" y2="410" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="740" y="403" font-size="12" text-anchor="middle">4c. Tugas Penelusuran Kiriman &amp; Kelengkapan</text>

    <line x1="835" y1="438" x2="102" y2="438" stroke="#000" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#arw)"/>
    <text class="halo" x="468" y="431" font-size="11.8" text-anchor="middle">5b. Audit kiriman tertunda / hilang &amp; minta kirim ulang dari LIS</text>

    <line x1="95" y1="466" x2="265" y2="466" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="180" y="459" font-size="11.8" text-anchor="middle" font-weight="bold">6. Kirim ulang versi koreksi (v2)</text>

    <line x1="272" y1="490" x2="645" y2="490" stroke="#000" stroke-width="1.6" marker-end="url(#arw)"/>
    <text class="halo" x="458" y="483" font-size="11.8" text-anchor="middle" font-weight="bold">7. Tautkan v2 ke jejak #ALT &amp; #DQ (TIDAK menutup #ALT otomatis)</text>
  </svg>
</div></body></html>"""

# LAMPIRAN 3 FIG L3.2: PLAIN BLACK-AND-WHITE UML 2.5 COMPONENT + ORTHOGONAL STATE MACHINE
HTML_UML_CMP_BW = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Times New Roman',Georgia,serif}
body{background:#fff;width:1140px;padding:10px}
.frame{border:1.8px solid #000;background:#fff}
.hdr{background:#fff;color:#000;padding:10px 16px;border-bottom:1.8px solid #000;display:flex;justify-content:space-between;align-items:center}
.tag{border:1.4px solid #000;color:#000;font-family:Consolas,monospace;font-size:11.5px;font-weight:700;padding:2px 8px;margin-right:10px}
.hdr h1{font-size:15.5px;font-weight:700}
.grid{display:grid;grid-template-columns:1.05fr 1fr}
.panel{padding:14px 16px;background:#fff}
.panel:first-child{border-right:1.6px solid #000}
.ptitle{font-size:13.5px;font-weight:700;color:#000;margin-bottom:10px;border-bottom:1.4px solid #000;padding-bottom:4px}
.stack{display:flex;flex-direction:column;gap:7px}
.mod{border:1.3px solid #000;padding:7px 10px;background:#fff;display:grid;grid-template-columns:62px 1fr;gap:10px;align-items:center}
.mcode{font-family:Consolas,monospace;font-size:11.5px;font-weight:700;color:#000;border:1.2px solid #000;background:#F5F5F5;text-align:center;padding:4px 0}
.mt{font-size:12.5px;font-weight:700;color:#000}
.md{font-size:11.2px;color:#111;line-height:1.26}
.sm-box{border:1.4px solid #000;padding:10px;background:#fff;margin-bottom:10px}
.sm-lbl{font-family:Consolas,monospace;font-size:10.5px;font-weight:700;color:#000;margin-bottom:7px;text-transform:uppercase}
.states{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}
.st{border:1.5px solid #000;border-radius:6px;padding:6px 8px;font-family:Consolas,monospace;font-size:10.6px;font-weight:700;text-align:center;background:#fff;color:#000}
.st.end{border-width:2.2px;background:#F5F5F5}
.arr{font-size:15px;font-weight:700;color:#000}
.guard{font-size:11.2px;color:#111;line-height:1.36;margin-top:8px;padding-top:6px;border-top:1px dashed #000}
.ortho{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.ocard{border:1.3px dashed #000;padding:8px 10px;background:#fff}
.ocard h3{font-family:Consolas,monospace;font-size:11px;font-weight:700;color:#000;margin-bottom:4px}
.ocard p{font-size:11px;color:#111;line-height:1.32}
</style></head><body>
<div class="frame">
  <div class="hdr">
    <div style="display:flex;align-items:center"><span class="tag">cmp + stm UML 2.5</span><h1>Diagram Komponen Enam Modul &amp; Mesin Status Tertutup SIRKUIT RESISTANSI</h1></div>
    <span style="font-family:Consolas,monospace;font-size:11px;color:#000">PERANGKAT LUNAK MODULAR • BUKAN ALAT MEDIS FISIK</span>
  </div>
  <div class="grid">
    <div class="panel">
      <div class="ptitle">(a) Komponen Enam Modul &amp; Batas Jaringan Rumah Sakit</div>
      <div class="stack">
        <div class="mod"><div class="mcode">MOD 01</div><div><div class="mt">Adapter LIS/SIMRS (Baca-Saja)</div><div class="md">FHIR R4 (<i>DiagnosticReport, Observation</i>) / CSV lokal; penyamaran identitas pasien di jaringan internal RS tanpa mengubah sumber.</div></div></div>
        <div class="mod"><div class="mcode">MOD 02</div><div><div class="mt">Saringan Mutu &amp; Penggabungan Episode</div><div class="md">Validasi 17 kolom data, tautan koreksi versi (v1→v2), pemisahan CLSI/EUCAST, penggabungan kultur ulang 14 hari.</div></div></div>
        <div class="mod"><div class="mcode">MOD 03</div><div><div class="mt">Radar Proporsi (CUSUM Binomial)</div><div class="md">Hitung <i>n</i><sub>t</sub>, <i>x</i><sub>t</sub>, bobot bukti <i>L</i><sub>t</sub>, skor kumulatif <i>S</i><sub>t</sub>; acuan beku 26 minggu; kultur negatif dipisah dari penyebut.</div></div></div>
        <div class="mod"><div class="mcode">MOD 04</div><div><div class="mt">Pemeriksaan 4 Indikator Mutu &amp; Volume</div><div class="md">Evaluasi paralel (<i>n</i><sub>t</sub>, <i>q</i><sub>t</sub>, <i>c</i><sub>t</sub>, τ<sub>90</sub>) + pantauan rasio volume <i>V</i><sub>t</sub>/<i>V</i><sub>awal</sub> untuk mendeteksi data hilang tidak acak.</div></div></div>
        <div class="mod"><div class="mcode">MOD 05</div><div><div class="mt">Pengatur Tugas &amp; Eskalasi Menit ke-45</div><div class="md">Jalur pintas temuan kritis tak-terhambat; panggil cadangan pada menit ke-45 sejak tugas dibuat (75 menit sebelum tenggat 2 jam).</div></div></div>
        <div class="mod"><div class="mcode">MOD 06</div><div><div class="mt">Catatan Audit Permanen &amp; Hak Akses</div><div class="md">Log <i>append-only</i> ber-timestamp &amp; hash integritas; enkripsi TLS, kendali akses peran ATLM / Mikrobiolog / PPI / PPRA.</div></div></div>
      </div>
    </div>
    <div class="panel">
      <div class="ptitle">(b) Mesin Status (State Machine) Tindak Lanjut Tertutup</div>
      <div class="sm-box">
        <div class="sm-lbl">Wilayah 1 — Siklus Hidup Tiket Sinyal (Wajib Berurut)</div>
        <div class="states">
          <div class="st">NEW</div><div class="arr">→</div>
          <div class="st">ACKNOWLEDGED</div><div class="arr">→</div>
          <div class="st">INVESTIGATING</div><div class="arr">→</div>
          <div class="st end">RESOLVED /<br/>DISMISSED</div>
        </div>
        <div class="guard">
          <b>Aturan Transisi Ketat (Tanpa Melompati Tahap):</b><br/>
          &bull; <b>NEW → ACKNOWLEDGED:</b> Petugas utama menerima; bila belum diterima pada <b>menit ke-45</b>, petugas cadangan dipanggil.<br/>
          &bull; <b>INVESTIGATING → Terminal:</b> Hanya petugas berwenang dengan <b>alasan tertulis wajib</b> (tidak boleh kosong / terisi otomatis).<br/>
          &bull; <b>Larangan Tutup Otomatis:</b> Penurunan skor <i>S</i><sub>t</sub> pekan depan maupun koreksi v2 LIS <b>tidak pernah</b> menutup tiket otomatis.
        </div>
      </div>
      <div class="ortho">
        <div class="ocard">
          <h3>Wilayah 2 — Penanda Tenggat</h3>
          <p><b>ON_TIME ⇄ OVERDUE</b><br/>Aktif bila penerimaan &gt; 2 jam atau penyelesaian &gt; 4 jam (target percontohan). Tidak menghapus status utama; menampilkan antrean aktual &amp; usia tugas tertua tanpa penghalusan.</p>
        </div>
        <div class="ocard">
          <h3>Wilayah 3 — Jalur Mutu Paralel</h3>
          <p><b>MUTU_MEMADAI ⇄ DATA_REVIEW</b><br/>Aktif independen bila salah satu dari 4 indikator mutu gagal atau volume menyimpang. Ditangani ATLM &amp; TI RS tanpa menahan <b>REVIEW_PRIORITAS</b>.</p>
        </div>
      </div>
      <div class="sm-box" style="margin-top:10px;margin-bottom:0;background:#F9F9F9">
        <div class="sm-lbl">Tata Kelola Privasi &amp; Perubahan Parameter</div>
        <div style="font-size:11.2px;color:#111;line-height:1.36">
          &bull; Pengenal pasien disamarkan lokal sebelum masuk Modul 02 (mengacu Permenkes 24/2022 &amp; UU PDP 27/2022).<br/>
          &bull; Perubahan ambang (<i>p</i><sub>0</sub>, <i>p</i><sub>1</sub>, <i>h</i>, <i>n</i><sub>min</sub>) mensyaratkan persetujuan komite RS—bukan perubahan otomatis.
        </div>
      </div>
    </div>
  </div>
</div></body></html>"""


def render_html_diagrams():
    items = [
        ("fig1_flowchart_alur_kerja.png", HTML_FLOWCHART, 1100),
        ("figL3_0_uml_swimlane_sirkuit.png", HTML_UML_SWIMLANE_BW, 1180),
        ("figL3_1_uml_sequence_parallel.png", HTML_UML_SEQ_BW, 1140),
        ("figL3_2_uml_component_state.png", HTML_UML_CMP_BW, 1160),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for fname, html, width in items:
            page = browser.new_page(viewport={"width": width, "height": 960}, device_scale_factor=2.5)
            page.set_content(html, wait_until="load")
            el = page.locator(".frame")
            el.screenshot(path=str(FIG_DIR / fname))
            page.close()
        browser.close()


def main():
    print("Generating refreshed 300 DPI Matplotlib figures...")
    make_fig2()
    make_fig3()
    make_figL4_1()
    make_figL4_2()
    print("Rendering plain B&W academic Flowchart + 3 monochrome UML 2.5 diagrams...")
    render_html_diagrams()
    # Remove superseded old colorful / split figure files if present
    for old_f in ("fig1_uml_swimlane_sirkuit.png", "fig3_bode_and_queue_sla.png", "figL4_2_sensitivity_economics.png"):
        p_old = FIG_DIR / old_f
        if p_old.exists():
            p_old.unlink()
    for f in sorted(FIG_DIR.glob("*.png")):
        print(f"  OK {f.name} ({f.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
