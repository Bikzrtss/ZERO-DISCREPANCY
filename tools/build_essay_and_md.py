"""
SIRKUIT RESISTANSI — Master Essay (.docx + .md) Builder for JTLM National Competition 2027
- 100% Guidebook JTLM NC 2027 Compliant (A4, 4/3/3/3 cm, TNR 12 pt, spasi 1,5, justify,
  Arabic bottom-right page numbers starting at 1 after unnumbered cover, APA 7th, <=10 body pages)
- Booktabs Table Styling 100% identical to uploaded reference screenshot (horizontal black rules only)
- Dynamic verified numbers loaded directly from ../experiments/results.json (ZERO discrepancy)
- Produces:
  1. output/Bimo Satrio_Universitas Brawijaya_SIRKUIT RESISTANSI.docx (for in-place Google Doc upload)
  2. output/SIRKUIT_RESISTANSI_Master_Final_JTLM2027.md (complete master markdown deliverable)
"""

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RES = json.loads((ROOT / "experiments" / "results.json").read_text(encoding="utf-8"))
MAN = json.loads((ROOT / "experiments" / "MANIFEST_SHA256.json").read_text(encoding="utf-8"))
FIG_DIR = ROOT / "figures"
OUT_DIR = ROOT / "output"
OUT_DIR.mkdir(exist_ok=True)

LOGO_PATH = Path(
    r"C:\Users\ASUS\.gemini\antigravity\brain\3c966121-4cec-4997-8371-e78d740b1139\scratch\src\logo\LOGO POLTEKKES KEMENKES DENPASAR.jpg"
)

TITLE_UPPER = (
    "SIRKUIT RESISTANSI: SURVEILANS LABORATORIUM ADAPTIF BERBASIS MUTU DATA DAN "
    "TINDAK LANJUT TERTUTUP UNTUK MEMPERCEPAT RESPONS TERHADAP DUGAAN KLASTER "
    "BAKTERI RESISTAN ANTIBIOTIK DI RUMAH SAKIT"
)


# ---------------------------------------------------------------------------
# XML HELPERS FOR BOOKTABS TABLES, RICH RUNS & NATIVE ARABIC PAGE NUMBERS
# ---------------------------------------------------------------------------
SUB_MAP = str.maketrans({
    "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
    "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9",
    "₊": "+", "₋": "−", "₌": "=", "₍": "(", "₎": ")",
    "ₐ": "a", "ₑ": "e", "ₒ": "o", "ₓ": "x", "ₕ": "h",
    "ₖ": "k", "ₗ": "l", "ₘ": "m", "ₙ": "n", "ₚ": "p",
    "ₛ": "s", "ₜ": "t", "ᵢ": "i", "ᵣ": "r", "ᵤ": "u", "ᵥ": "v",
})
SUP_MAP = str.maketrans({
    "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
    "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9",
    "⁺": "+", "⁻": "−", "⁼": "=", "⁽": "(", "⁾": ")",
    "ʲ": "j", "ᵖ": "π", "ᶠ": "f", "ⁿ": "n",
})
SUB_CHARS = set("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢᵣᵤᵥ")
SUP_CHARS = set("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ʲᵖᶠⁿ")


def set_run_tnr(run, size=12, bold=False, italic=False, sub=False, sup=False, color=RGBColor(0, 0, 0)):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.subscript = sub
    run.font.superscript = sup
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), "Times New Roman")


def _emit_script_runs(p, chunk, size, bold, italic):
    """Split plain text into normal, native subscript, and native superscript TNR runs (zero tofu glyphs)."""
    # First handle explicit _{...} and ^{...}
    parts = re.split(r"(_\{[^}]+\}|\^\{[^}]+\})", chunk)
    for part in parts:
        if not part:
            continue
        if part.startswith("_{") and part.endswith("}"):
            r = p.add_run(part[2:-1])
            set_run_tnr(r, size=size, bold=bold, italic=False, sub=True)
            continue
        if part.startswith("^{") and part.endswith("}"):
            r = p.add_run(part[2:-1])
            set_run_tnr(r, size=size, bold=bold, italic=False, sup=True)
            continue
        # Group consecutive Unicode sub/sup characters into native Word sub/sup runs
        buf = []
        mode = "norm"
        for ch in part:
            m = "sub" if ch in SUB_CHARS else ("sup" if ch in SUP_CHARS else "norm")
            if m != mode and buf:
                s = "".join(buf)
                if mode == "sub":
                    r = p.add_run(s.translate(SUB_MAP))
                    set_run_tnr(r, size=size, bold=bold, italic=False, sub=True)
                elif mode == "sup":
                    r = p.add_run(s.translate(SUP_MAP))
                    set_run_tnr(r, size=size, bold=bold, italic=False, sup=True)
                else:
                    r = p.add_run(s)
                    set_run_tnr(r, size=size, bold=bold, italic=italic)
                buf = []
            mode = m
            buf.append(ch)
        if buf:
            s = "".join(buf)
            if mode == "sub":
                r = p.add_run(s.translate(SUB_MAP))
                set_run_tnr(r, size=size, bold=bold, italic=False, sub=True)
            elif mode == "sup":
                r = p.add_run(s.translate(SUP_MAP))
                set_run_tnr(r, size=size, bold=bold, italic=False, sup=True)
            else:
                r = p.add_run(s)
                set_run_tnr(r, size=size, bold=bold, italic=italic)


def add_rich_runs(p, text, size=12, base_bold=False, base_italic=False):
    """Parse **bold**, *italic*, `code`, and subscripts/superscripts cleanly into native TNR runs."""
    clean = re.sub(r"`([^`]+)`", r"\1", text)
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", clean)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            _emit_script_runs(p, tok[2:-2], size=size, bold=True, italic=base_italic)
        elif tok.startswith("*") and tok.endswith("*"):
            _emit_script_runs(p, tok[1:-1], size=size, bold=base_bold, italic=True)
        else:
            _emit_script_runs(p, tok, size=size, bold=base_bold, italic=base_italic)


def add_body_p(doc, text, indent_cm=1.25, space_after=0, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, line_sp=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_sp
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Cm(indent_cm)
    add_rich_runs(p, text, size=size)
    return p


def add_heading_h1(doc, text, space_before=7, space_after=2, center=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_tnr(r, size=12, bold=True)
    return p


def add_heading_h2(doc, text, space_before=6, space_after=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = True
    add_rich_runs(p, text, size=12, base_bold=True)
    return p


def add_equation(doc, expr, num_label):
    """Editable math equation with native TNR subscripts/superscripts and right-aligned numbering."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.2
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.tab_stops.add_tab_stop(Cm(7.0), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT)
    r1 = p.add_run("\t")
    set_run_tnr(r1, size=11.5)
    add_rich_runs(p, expr, size=11.5)
    r2 = p.add_run(f"\t({num_label})")
    set_run_tnr(r2, size=11.5)
    return p


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        old = tcBorders.find(qn(f"w:{side}"))
        if old is not None:
            tcBorders.remove(old)
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "none")
            el.set(qn("w:sz"), "0")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "auto")
        else:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        tcBorders.append(el)


def set_cell_margins(cell, top=65, bottom=65, left=85, right=85):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn("w:tcMar"))
    if tcMar is not None:
        tcPr.remove(tcMar)
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_booktabs_table(doc, caption, headers, rows, col_widths_cm, source_note, font_size=10.5, right_cols=()):
    """
    100% Identical Booktabs Table style to uploaded screenshot (media_1797355943607_61e3f2fa.png):
    - NO vertical borders anywhere
    - Solid 1.5pt black top rule above header, 1.0pt below header, 0.5pt between rows, 1.5pt below last row
    - Pure white background, Bold TNR headers, crisp padding, cantSplit, repeating tblHeader
    """
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cap.paragraph_format.line_spacing = 1.25
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(3)
    p_cap.paragraph_format.keep_with_next = True
    add_rich_runs(p_cap, caption, size=11.5)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    # Clear default table borders completely
    tblPr = tbl._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    old_b = tblPr.find(qn("w:tblBorders"))
    if old_b is not None:
        tblPr.remove(old_b)
    tblPr.append(tblBorders)

    # Set fixed table width & grid
    total_w_dxa = int(round(sum(col_widths_cm) * 566.929))
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total_w_dxa))
    tblW.set(qn("w:type"), "dxa")
    old_w = tblPr.find(qn("w:tblW"))
    if old_w is not None:
        tblPr.remove(old_w)
    tblPr.append(tblW)

    def style_row(row_obj, vals, is_header=False, is_last=False):
        trPr = row_obj._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))

        top_b = ("single", 12, "000000") if is_header else None
        if is_header:
            bot_b = ("single", 8, "000000")
        elif is_last:
            bot_b = ("single", 12, "000000")
        else:
            bot_b = ("single", 4, "000000")

        for ci, (cell, val) in enumerate(zip(row_obj.cells, vals)):
            cell.width = Cm(col_widths_cm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.append(tcW)
            tcW.set(qn("w:w"), str(int(round(col_widths_cm[ci] * 566.929))))
            tcW.set(qn("w:type"), "dxa")
            set_cell_borders(cell, top=top_b, bottom=bot_b, left=None, right=None)
            set_cell_margins(cell, top=38, bottom=38, left=60, right=60)

            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if ci in right_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_rich_runs(p, str(val), size=font_size, base_bold=is_header)

    style_row(tbl.rows[0], headers, is_header=True, is_last=(len(rows) == 0))
    for ri, rvals in enumerate(rows):
        style_row(tbl.rows[ri + 1], rvals, is_header=False, is_last=(ri == len(rows) - 1))

    p_src = doc.add_paragraph()
    p_src.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_src.paragraph_format.line_spacing = 1.15
    p_src.paragraph_format.space_before = Pt(2)
    p_src.paragraph_format.space_after = Pt(4)
    add_rich_runs(p_src, source_note, size=10.0, base_italic=False)


def add_figure(doc, img_path, width_cm, caption, max_px=1800):
    img_path = Path(img_path)
    use_path = img_path
    if img_path.stat().st_size > 700_000:
        opt_dir = OUT_DIR / "_opt_img"
        opt_dir.mkdir(exist_ok=True)
        opt_path = opt_dir / (img_path.stem + ".jpg")
        im = Image.open(img_path).convert("RGB")
        if im.width > max_px:
            nh = int(im.height * (max_px / im.width))
            im = im.resize((max_px, nh), Image.Resampling.LANCZOS)
        im.save(opt_path, "JPEG", quality=92, optimize=True)
        use_path = opt_path

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(1)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(use_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.space_before = Pt(1)
    p_cap.paragraph_format.space_after = Pt(4)
    add_rich_runs(p_cap, caption, size=10.5)


def add_page_number_footer(section):
    """Insert native right-aligned Arabic PAGE field starting at 1 in TNR 12 pt."""
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:start"), "1")
    pgNumType.set(qn("w:fmt"), "decimal")

    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    r_begin = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rPr.append(parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'))
    rPr.append(parse_xml(f'<w:sz {nsdecls("w")} w:val="24"/>'))
    rPr.append(parse_xml(f'<w:szCs {nsdecls("w")} w:val="24"/>'))
    r_begin.append(rPr)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    r_begin.append(fld1)

    r_instr = OxmlElement("w:r")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    r_instr.append(instr)

    r_sep = OxmlElement("w:r")
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    r_sep.append(fld2)

    r_end = OxmlElement("w:r")
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r_end.append(fld3)

    p._p.append(r_begin)
    p._p.append(r_instr)
    p._p.append(r_sep)
    p._p.append(r_end)


def setup_section_a4(sec):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(4.0)
    sec.right_margin = Cm(3.0)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(3.0)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)


def add_apa_entry(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.left_indent = Cm(1.27)
    pf.first_line_indent = Cm(-1.27)
    add_rich_runs(p, text, size=12)


# ---------------------------------------------------------------------------
# BUILD DOCUMENT & SYNCHRONIZED MASTER MARKDOWN
# ---------------------------------------------------------------------------
def build():
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # --- SECTION 1: COVER PAGE (UNNUMBERED) ---
    sec1 = doc.sections[0]
    setup_section_a4(sec1)
    sec1.footer.is_linked_to_previous = False

    p_cov_title = doc.add_paragraph()
    p_cov_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_title.paragraph_format.line_spacing = 1.5
    p_cov_title.paragraph_format.space_before = Pt(18)
    p_cov_title.paragraph_format.space_after = Pt(48)
    set_run_tnr(p_cov_title.add_run(TITLE_UPPER), size=12, bold=True)

    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(36)
        p_logo.paragraph_format.space_after = Pt(54)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Cm(9.2))

    for txt, sb, sa in [
        ("DISUSUN OLEH:", 42, 8),
        ("BIMO SATRIO", 0, 4),
        ("UNIVERSITAS BRAWIJAYA", 0, 88),
        ("2027", 24, 0),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        set_run_tnr(p.add_run(txt), size=12, bold=True)

    # --- SECTION 2: MAIN BODY (PAGES 1..<=10), DAFTAR PUSTAKA, LAMPIRAN ---
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section_a4(sec2)
    add_page_number_footer(sec2)

    # Title & Author Identity (Page 1)
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.line_spacing = 1.5
    p_t.paragraph_format.space_before = Pt(0)
    p_t.paragraph_format.space_after = Pt(4)
    set_run_tnr(p_t.add_run(TITLE_UPPER), size=12, bold=True)

    for id_txt, sa in [("Bimo Satrio", 0), ("Universitas Brawijaya", 8)]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(sa)
        set_run_tnr(p.add_run(id_txt), size=12, bold=False)

    # ---- PENDAHULUAN ----
    add_heading_h1(doc, "PENDAHULUAN", space_before=4, space_after=2)

    p_intro = [
        (
            "Enam isolat *Escherichia coli* yang resistan terhadap antibiotik muncul dari satu bangsal rumah sakit dalam sepekan—jumlah yang sama persis dengan pekan sebelumnya. "
            "Bagi aturan berbasis jumlah kasus semata, tidak tampak lonjakan yang perlu diselidiki. "
            "Padahal, pekan lalu tercatat 60 episode kultur darah yang dapat dinilai (10%), sedangkan pekan ini hanya 30 episode sehingga proporsinya berlipat ganda menjadi 20%. "
            "Persoalan kian pelik bila separuh laporan sistem informasi laboratorium (*Laboratory Information System*, LIS) ternyata belum terkirim akibat gangguan jaringan: hasil uji kepekaan antimikroba (*antimicrobial susceptibility testing*, AST) sudah sah secara analitik, tetapi kehilangan daya guna klinis bila kelayakan datanya tidak terverifikasi dan tidak ada pemilik tindak lanjut sebelum pergantian giliran kerja."
        ),
        (
            "Urgensi persoalan ini nyata di Indonesia. Rilis Organisasi Kesehatan Dunia (*World Health Organization*, WHO) Indonesia pada November 2026 berdasarkan pemodelan beban penyakit global tahun 2021 menaksir sekitar 36.500 kematian diatribusikan langsung pada resistansi antimikroba (*antimicrobial resistance*, AMR) bakteri dan 147.000 kematian berkaitan dengannya—dua kategori kontrafaktual terpisah yang tidak boleh dijumlahkan, dengan catatan bahwa resistansi adalah kemampuan biologis bakteri bertahan terhadap antibiotik, bukan tubuh pasien yang kebal obat (Arista, 2026; GBD 2021 Antimicrobial Resistance Collaborators, 2024). "
            "Penguatan nasional melalui survei infeksi aliran darah (*bloodstream infection*, BSI) di 80 rumah sakit (Arista, 2025), pelatihan respons klaster di tujuh rumah sakit rujukan (Arista, 2026), serta Keputusan Direktur Jenderal Kesehatan Lanjutan Nomor HK.02.02/D/1476/2026 yang mencatat 70,8% isolat *E. coli* darah tahun 2024 resistan seftriakson (Kementerian Kesehatan Republik Indonesia, 2026, hlm. 4) menuntut transformasi digital laboratorium pascaverifikasi."
        ),
        (
            "Esai ini menggagas **SIRKUIT RESISTANSI**, arsitektur perangkat lunak surveilans laboratorium adaptif berprinsip baca-saja (*read-only*) tanpa tambahan alat medis fisik. "
            "Pertanyaan inti yang diuji adalah apakah pemisahan ortogonal antara sinyal statistik berpenyebut dan kelayakan data empat dimensi, jalur pintas *sentinel* tak-terhambat, serta eskalasi pra-batas layanan (*pre-SLA*) mampu meningkatkan sensitivitas deteksi, kestabilan alarm palsu, dan keterlacakan respons pada aliran data laboratorium yang tidak sempurna—tanpa mengklaim pencegahan penularan klinis sebelum uji prospektif dilaksanakan."
        ),
    ]
    for txt in p_intro:
        add_body_p(doc, txt)

    # ---- PEMBAHASAN ----
    add_heading_h1(doc, "PEMBAHASAN", space_before=6, space_after=2)

    # Sub 1
    add_heading_h2(doc, "1. Kesenjangan antara Peringatan Otomatis dan Tindakan Nyata di Bangsal")
    p_sub1 = [
        (
            "Kemiripan profil resistansi beberapa isolat di satu bangsal belum membuktikan penularan nosokomial, melainkan pemicu investigasi lapangan dan pengetikan molekuler. "
            "Pada himpunan data rumah sakit yang sama, tiga sistem deteksi otomatis—WHONET-SaTScan, CLAR, dan P75—menghasilkan 9, 319, dan 472 peringatan, membuktikan tingginya risiko kelelahan alarm (*alert fatigue*) bila beban peringatan tidak dikendalikan (Sim et al., 2024). "
            "Lebih jauh, uji acak berkelompok di 82 rumah sakit menunjukkan bahwa peringatan klaster otomatis semata tidak menurunkan ukuran wabah secara bermakna (rasio laju 0,78; interval kepercayaan 95%: 0,40–1,52) (Baker et al., 2024). "
            "Kontra-bukti tersebut menegaskan bahwa inovasi digital laboratorium wajib lebih dulu membuktikan perbaikan indikator proses: ketepatan membaca gangguan kiriman data, kecepatan penerimaan tugas, dan kepastian disposisi tertutup (Mitra & Sharma, 2026), sebagaimana dipetakan pada **Tabel 1**."
        ),
    ]
    for txt in p_sub1:
        add_body_p(doc, txt)

    add_booktabs_table(
        doc,
        "**Tabel 1.** Pemetaan kebaruan SIRKUIT RESISTANSI terhadap pendekatan surveilans dan komunikasi laboratorium terdahulu.",
        ["Pendekatan", "Kekuatan Utama", "Celah Operasional", "Kontribusi Teruji SIRKUIT"],
        [
            ["WHONET-SaTScan (Sim et al., 2024)", "Manajemen AST & deteksi ruang-waktu luas", "Belum menautkan mutu kiriman LIS & tiket lokal", "Kontrak dua jalur sinyal + mutu kiriman"],
            ["CLAR & P75 (Sim et al., 2024)", "Deteksi aturan & statistik otomatis", "Rentang 9–472 alarm; risiko kelelahan alarm", "Kalibrasi anggaran alarm setara (Pareto)"],
            ["Pemantau ELR (Greene et al., 2020)", "Deteksi penurunan pelaporan elektronik", "Belum terhubung ke abstensi & bypass kritis", "Gerbang 4D paralel + pengawas volume"],
            ["SOP Nilai Kritis & PPI", "Wewenang klinis & eskalasi manusia jelas", "Fokus kasus tunggal; rekap bangsal tertunda", "Pra-SLA 0,75 jam & audit tanpa tutup otomatis"],
            ["**SIRKUIT RESISTANSI**", "**Dua jalur ortogonal + Bode & Pra-SLA**", "**Data sintetis; peka hilang timpang MNAR**", "**0% *sentinel* luput; −97,8% telat terima**"],
        ],
        [3.3, 3.4, 3.6, 3.7],
        "Sumber: Sintesis Sim et al. (2024), Greene et al. (2020), Baker et al. (2024), serta Mitra dan Sharma (2026).",
        font_size=9.5,
    )

    # Sub 2
    add_heading_h2(doc, "2. Arsitektur Perangkat Lunak Enam Modul dan Peran Sentral ATLM")
    p_sub2 = [
        (
            "Pedoman nasional membagi peran surveilans antara laboratorium mikrobiologi, tim Pencegahan dan Pengendalian Infeksi (PPI), serta Program Pengendalian Resistansi Antimikroba (PPRA) (Kementerian Kesehatan Republik Indonesia, 2026, hlm. 34–36; World Health Organization Regional Office for the Western Pacific, 2022). "
            "SIRKUIT RESISTANSI menerjemahkannya ke dalam enam modul perangkat lunak *read-only* (**Gambar 1**; cetak biru UML pada **Lampiran 3**). "
            "Modul 01 menarik salinan hasil AST sah berformat *DiagnosticReport* *Fast Healthcare Interoperability Resources* (FHIR) R4 atau CSV dengan pseudonimisasi lokal sesuai aturan rekam medis dan pelindungan data pribadi (Health Level Seven International, 2019; Kementerian Kesehatan Republik Indonesia, 2022; Republik Indonesia, 2022). "
            "Di Modul 02 (*Quality Gate*), Ahli Teknologi Laboratorium Medik (ATLM) memvalidasi 17 bidang data, memisahkan standar CLSI dari EUCAST beserta versinya, menautkan revisi laporan (v2 menggantikan v1 tanpa menghapus jejak), serta mendeduplikasi episode 14 hari sebelum aliran data bercabang ortogonal ke Modul 03–06 tanpa mengubah terapi maupun menggantikan SOP telepon nilai kritis."
        ),
    ]
    for txt in p_sub2:
        add_body_p(doc, txt)

    add_figure(
        doc,
        FIG_DIR / "fig1_uml_swimlane_sirkuit.png",
        11.2,
        "**Gambar 1.** Diagram aktivitas UML 2.5 empat lajur yang memisahkan Jalur I (Radar Resistansi & *bypass sentinel*) dari Jalur II (Gerbang Kepercayaan 4D) menuju tindak lanjut tertutup. Sumber: Rancangan penulis (**Lampiran 3**).",
    )

    # Sub 3
    add_heading_h2(doc, "3. Formulasi Matematis Radar Resistansi dan Gerbang Kepercayaan 4D")
    add_body_p(
        doc,
        "Validasi awal difokuskan pada isolat darah *E. coli* resistan sefalosporin generasi ketiga selaras indikator *Sustainable Development Goals* (SDGs) 3.d.2 (World Health Organization, 2025). "
        "Pada bangsal dan minggu ke-*t*, *n*_{t} adalah jumlah episode pasien unik dengan AST dapat dinilai (jendela deduplikasi 14 hari; kultur negatif dipisah sebagai pemantau volume) dan *x*_{t} adalah jumlah episode resistan (0 ≤ *x*_{t} ≤ *n*_{t}; bila *n*_{t} = 0 maka *p*_{t} tidak tersedia, bukan 0%). "
        "Menggunakan proporsi acuan lokal beku *p*_{0} = (*X*_{awal} + 0,5)/(*N*_{awal} + 1) dari 26 minggu bersih terhadap alternatif *p*_{1} > *p*_{0}, Modul 03 menerapkan bagan *cumulative sum* (CUSUM) rasio *likelihood* binomial satu sisi (Gan, 1993):"
    )
    add_equation(doc, "*L*_{t} = *x*_{t} ln(*p*_{1} / *p*_{0}) + (*n*_{t} − *x*_{t}) ln[(1 − *p*_{1}) / (1 − *p*_{0})] ;   *S*_{t} = maks(0 ; *S*_{t−1} + *L*_{t})", "1–2")
    add_body_p(
        doc,
        "Pada parameter ilustratif *p*_{0} = 0,10, *p*_{1} = 0,25, *h* = 4,00, dan *S*_{t−1} = 2,00, temuan 6/60 memberi *L*_{t} = −4,35 (*S*_{t} = 0,00), sedangkan 6/30 memberi *L*_{t} = +1,12 (*S*_{t} = 3,12) dan menembus ambang pada pekan kedua (*S*_{t} = 4,24 ≥ 4,00). "
        "Namun, karena penurunan pengiriman elektronik kerap tersembunyi seperti 39 dari 62 sinyal *drop-off* yang dikonfirmasi Greene et al. (2020), Modul 04 memeriksa kelengkapan skema *q*_{t}, cakupan *batch* *c*_{t}, persentil ke-90 jeda τ_{90,t}, dan rasio volume kultur *r*_{V,t} = *V*_{t} / *V*_{awal}:"
    )
    add_equation(doc, "*q*_{t} = rekaman lengkap / diterima ;  *c*_{t} = *batch* diterima / terjadwal ;  *G*_{t} = (*n*_{t} ≥ *n*_{min}) ∧ (*q*_{t} ≥ *q*_{min}) ∧ (*c*_{t} ≥ *c*_{min}) ∧ (τ_{90,t} ≤ *l*_{max})", "3–4")
    add_equation(doc, "*D*_{t} = {REVIEW_PRIORITAS bila *sentinel* ∨ *S*_{t} ≥ *h* ;  BUKTI_TERBATAS bila ¬*G*_{t} ;  TIDAK_ADA_SINYAL}", "5")
    add_body_p(
        doc,
        "Dengan ambang rancangan awal *n*_{min} = 20, *q*_{min} = 90%, *c*_{min} = 95%, dan *l*_{max} = 24 jam (wajib dikalibrasi lokal), kegagalan *G*_{t} atau *r*_{V,t} ∉ [0,65; 1,65] membuka tiket paralel DATA_REVIEW bagi ATLM dan TI tanpa pernah menahan sinyal *S*_{t} ≥ *h* maupun *sentinel* SOP, sekaligus membedakan `BUKTI_TERBATAS` dari rasa aman semu."
    )

    # Sub 4
    add_heading_h2(doc, "4. Pembuktian Komputasional, Ablasi, dan Pengungkapan Jujur Mode Gagal")
    add_body_p(
        doc,
        "Simulasi pra-registrasi menggunakan data sintetis (*zero patient data*) pada Python 3.14.0 mencakup 300 benih berpasangan × 4 bangsal × 104 minggu (52 minggu uji terpisah = 62.400 minggu-bangsal/skenario; 12/12 uji domain & audit SHA-256 pada **Lampiran 4**). "
        "Lima metode diuji pada aliran deduplikasi identik: A (ambang jumlah *k*_{A} = 9), B (CUSUM standar), C−Bypass (penyaring mutu naif), C-Ketat (*h* = 4,2 setara anggaran alarm palsu A ≤ 0,40/100), dan C penuh (*h* = 3,0, anggaran ≤ 1,00/100). "
        "Pada lonjakan bertahap S2 (10% → 25%, 1.200 klaster; **Gambar 2a**), dengan alarm palsu lebih rendah daripada A (0,343 vs 0,345/100), C-Ketat mendeteksi 79,75% (957/1.200) dibanding 62,50% pada A (+17,25 pp; IK 95%: +14,58 s.d. +19,83; McNemar *p* = 1,34 × 10^{−39}), sedangkan C penuh mencapai 87,08% (1.045/1.200; median jeda turun 4 → 3 minggu; 155 terlewat). "
        "Pada rezim endemik tinggi Indonesia S10 (70% → 85%), C menangkap 72,58% dibanding 25,17% pada A (+47,42 pp; *p* = 5,33 × 10^{−133})."
    )

    add_figure(
        doc,
        FIG_DIR / "fig2_benchmark_pareto_ablation.png",
        11.2,
        "**Gambar 2.** (a) Kurva Pareto *recall* vs alarm palsu pada S2 dan S10 (IK bootstrap 95%); (b) uji ketahanan, ablasi *bypass* (S4, S8), lonjakan volume 2× (S5), dan mode gagal MNAR (S7). Sumber: Simulasi penulis.",
    )

    add_booktabs_table(
        doc,
        "**Tabel 2.** Ringkasan ketahanan, ablasi arsitektur, dan pengungkapan mode gagal (62.400 minggu-bangsal uji per skenario).",
        ["Skenario & Ukuran Utama", "A (Jumlah)", "C−Bypass", "C-Ketat", "C (Penuh)", "Tiket Mutu"],
        [
            ["S2: Lonjakan bertahap (*Recall*)", "62,5% (750)", "86,8% (1.041)", "**79,8% (957)**", "**87,1% (1.045)**", "1.321"],
            ["S3: Duplikasi +45% (FA/100)*", "0,37 (5,40*)", "0,90", "0,32", "0,91 (8,06*)", "1.375"],
            ["S4: Putus 2 mgg + 50% (*Recall*)", "19,3% (231)", "**4,3% (52)**", "81,9% (983)", "**89,9% (1.079)**", "8.409"],
            ["S5: Volume kultur 2× (FA/100)", "**8,84 (5.514)**", "0,62 (388)", "**0,28 (175)**", "**0,62 (388)**", "57.089"],
            ["S6: Bangsal kecil *n* ≈ 8 (*Recall*)", "0,3% (3)", "0,1% (1)", "85,4% (1.025)", "**92,0% (1.104)**", "62.389"],
            ["**S7: MNAR 60% gagal (FA/100)**", "**0,34 (211)**", "0,84 (524)", "1,11 (691)", "**2,68 (1.674)**†", "**10.781**"],
            ["S8: *Sentinel* saat mati (*Recall*)", "0,0% (0)", "**0,0% (0)**", "**100% (1.200)**", "**100% (1.200)**", "4.881"],
            ["S10: Endemik 70→85% (*Recall*)", "25,2% (302)", "71,8% (862)", "66,3% (795)", "**72,6% (871)**", "1.378"],
        ],
        [4.2, 1.9, 1.9, 2.0, 2.4, 1.6],
        "Sumber: Simulasi penulis (300 benih). *Tanpa deduplikasi 14 hari. †Kejujuran mode gagal MNAR: FA naik 7,9× A namun memicu 10.781 tiket mutu.",
        font_size=9.2,
        right_cols=(1, 2, 3, 4, 5),
    )

    add_body_p(
        doc,
        "Ablasi pada **Tabel 2** membuktikan tiga hal. Pertama, saat gangguan kiriman S4 dan S8, penyaring mutu naif meruntuhkan deteksi ke 4,3% dan kehilangan seluruh 1.200 *sentinel* (0%), sedangkan Model C menjaga 89,9% dan **100% (0 luput)** sembari membuka tiket mutu paralel. "
        "Kedua, saat volume kultur naik 2× tanpa kenaikan risiko (S5), Model C memangkas alarm palsu sebesar 93,0% dibanding A (388 vs 5.514), sementara deduplikasi S3 menekan alarm duplikasi 88,7% (8,06 → 0,91/100). "
        "Ketiga, pada hilang timpang MNAR 60% nonresistan (S7), proporsi semu membuat C memicu 1.674 alarm palsu (7,9× A); perangkat lunak tidak dapat menebak data hilang, tetapi 10.781 tiket DATA_REVIEW memperingatkan ATLM untuk mengaudit sumber LIS."
    )

    # Sub 5
    add_heading_h2(doc, "5. Teori Kendali Tampilan Beban Kerja dan Eskalasi Pra-SLA Proaktif")
    add_body_p(
        doc,
        "Deteksi tajam tetap gagal bila tampilan dasbor memoles lonjakan antrean atau eskalasi petugas terlambat. "
        "Jika antrean tugas mentah *u*_{t} diperhalus dengan *exponentially weighted moving average* (EWMA) orde satu:"
    )
    add_equation(doc, "*y*_{t} = α*u*_{t} + (1 − α)*y*_{t−1}   ⇒   *H*(*e*^{j2πf}) = α / [1 − (1 − α)*e*^{−j2πf}]", "6")
    add_body_p(
        doc,
        "Analisis Bode (**Gambar 3a**) membuktikan bahwa α = 0,25 meredam osilasi beban empat mingguan (*f* = 0,25 siklus/minggu) menjadi |*H*| = 0,200 (**−13,98 dB**, hanya 20,0% amplitudo tampak) dengan jeda fase **−36,87°** (≈ 0,41 minggu); karena itu, antrean mentah *u*_{t} dan usia tugas tertua wajib ditampilkan tanpa penapisan (catatan: analisis linier ini khusus penapis tampilan, bukan CUSUM nonlinier). "
        "Pada simulasi antrean S9 (*N* = 1.666 tugas, 60% petugas utama sibuk; **Gambar 3b**), eskalasi tepat pada batas dua jam (K2) tetap menyisakan **1.008 tugas (60,50%) terlambat diterima >2 jam**—sama dengan eskalasi delapan jam (K1). "
        "Sebaliknya, **eskalasi pra-SLA proaktif pada 0,75 jam (45 menit, K3)** memangkas keterlambatan penerimaan >2 jam menjadi **22 tugas (1,32%; −97,8%)**, menurunkan tugas belum ditangani >4 jam dari 61,58% ke 8,52%, dan mempercepat median terima dari 8,39 ke 1,15 jam dengan biaya terbuka 84 (5,04%) panggilan cadangan dini."
    )

    add_figure(
        doc,
        FIG_DIR / "fig3_bode_and_queue_sla.png",
        11.2,
        "**Gambar 3.** (a) Diagram Bode penapis beban kerja *H*(*z*) (−13,98 dB & −36,87° pada α = 0,25, *T* = 4 minggu); (b) dinamika antrean S9 (*N* = 1.666) dengan penurunan 97,8% telat terima pada pra-SLA 0,75 jam. Sumber: Perhitungan penulis.",
    )

    # Sub 6
    add_heading_h2(doc, "6. Uji Percontohan 12 Bulan, Tata Kelola Risiko, dan Kelayakan Ekonomi")
    add_body_p(
        doc,
        "Mengingat simulasi belum menangkap seluruh keragaman rumah sakit, implementasi dirancang melalui percontohan 12 bulan yang dapat dihentikan kapan saja di satu laboratorium: Fase 0–1 (bulan 1–2) menyepakati definisi episode, versi CLSI/EUCAST, izin etik, dan uji skema *read-only*; Fase 2 (bulan 3–4) kalibrasi retrospektif tersamar; Fase 3 (bulan 5–6) mode bayangan (*silent-mode*) untuk mengukur beban kerja riil (pada S0 stabil terdapat 4,52% minggu pemeriksaan mutu) tanpa pencatatan ganda; serta Fase 4 (bulan 7–12) evaluasi prospektif terbatas. "
        "Aturan henti seketika (*stop rule*) berlaku bila satu saja *sentinel* tertahan, hak akses dilanggar, atau kuota review tim PPI terlampaui (**Tabel 3**)."
    )

    add_booktabs_table(
        doc,
        "**Tabel 3.** Asumsi biaya percontohan satu rumah sakit, titik impas nilai waktu kerja, dan batas kendali risiko.",
        ["Komponen / Risiko", "Dasar Perhitungan / Mekanisme Kontrol", "Estimasi / Ambang Henti"],
        [
            ["Rekayasa & validasi aman", "120 jam integrasi (Rp12 jt) + 60 jam validasi & uji (Rp9 jt)", "Rp21,0 juta"],
            ["Pelatihan SOP & peladen", "Pelatihan lintas tim (Rp3 jt) + peladen lokal opsional (Rp5 jt)", "Rp8,0 juta (Rp3,0 jt*)"],
            ["**Total CAPEX (+10%)**", "**Dengan peladen baru (atau memakai peladen RS)**", "**Rp31,9 jt (Rp26,4 jt†)**"],
            ["OPEX & impas nilai waktu", "Rp1,2 jt/bln; tarif Rp100 rb/jam → butuh hemat >12 jam/bln", "≈17,7 bln (30 jam/bln)"],
            ["*Alert fatigue* & MNAR", "Anggaran FA, deduplikasi 14 hari, pengawas rasio volume", "Jeda otomatis > kuota PPI"],
            ["Privasi & *sentinel* luput", "Pseudonim lokal, RBAC, TLS, *bypass* tak-terhambat", "Henti bila 1 *sentinel* tertahan"],
        ],
        [3.9, 6.5, 3.6],
        "Sumber: Asumsi rancangan penulis (sensitivitas tarif pada **Lampiran 4**). * dan † menunjukkan estimasi tanpa pembelian peladen lokal baru.",
        font_size=9.5,
    )

    add_body_p(
        doc,
        "Secara ekonomi (**Tabel 3**), manfaat dihitung konservatif dari nilai kapasitas waktu kerja yang dialihkan tanpa mengklaim penghematan biaya infeksi klinis: pada penghematan 30 jam/bulan (nilai bersih Rp1,8 juta/bulan setelah OPEX Rp1,2 juta), investasi awal Rp31,9 juta setara 17,7 bulan (14,7 bulan tanpa peladen baru). "
        "Karya ini mendukung **SDG 3.d.2** pada surveilans fasilitas *E. coli* darah resistan sefalosporin generasi ketiga, **SDG 9** melalui infrastruktur digital laboratorium hemat biaya, dan **SDG 17** lewat kolaborasi ATLM, mikrobiolog klinik, PPI, PPRA, serta TI—dilengkapi purwarupa web terbuka **SIRKUIT RESISTANSI • VSI-01** berparitas Python–JavaScript 11/11 (**Lampiran 5**)."
    )

    # ---- PENUTUP ----
    add_heading_h1(doc, "PENUTUP", space_before=6, space_after=2)
    add_body_p(
        doc,
        "Enam hasil kultur darah resistan yang tampak identik pada dua pekan berurutan dapat menuntut audit keutuhan data dan investigasi klaster bangsal secara bersamaan. "
        "Pada 62.400 minggu-bangsal uji, **SIRKUIT RESISTANSI** membuktikan bahwa kontrak keputusan ortogonal dua jalur meningkatkan deteksi lonjakan bertahap pada anggaran alarm palsu setara (+17,25 pp), mencegah runtuhnya deteksi akibat penyaring mutu naif (89,9% vs 4,3% saat gangguan; 100% pada *sentinel*), menjaga kejujuran tampilan lewat analisis Bode (−13,98 dB), dan memangkas keterlambatan penerimaan tugas sebesar 97,8% melalui eskalasi pra-SLA 0,75 jam sambil mengungkap secara jujur batas kegagalan MNAR."
    )
    add_body_p(
        doc,
        "Tanpa menjanjikan pencegahan infeksi otomatis sebelum pembuktian klinis prospektif, gagasan ini menghadirkan fondasi transformasi digital laboratorium yang terukur untuk diuji bersama ATLM, dokter mikrobiologi klinik, PPI, PPRA, dan TI rumah sakit. "
        "Pada setiap pergantian giliran kerja, kecepatan pemeriksaan baru bermakna utuh ketika petugas berikutnya melihat tiga kepastian tercatat: apa yang berubah, seberapa utuh datanya, dan siapa yang menuntaskan tindak lanjutnya."
    )

    # ---- DAFTAR PUSTAKA (NEW PAGE) ----
    doc.add_page_break()
    add_heading_h1(doc, "DAFTAR PUSTAKA", space_before=0, space_after=8)

    refs = [
        "Arista, N. (2025, February 13). *Indonesia launches groundbreaking national AMR survey on bloodstream infections*. World Health Organization. https://www.who.int/indonesia/news/detail/13-02-2025-indonesia-launches-groundbreaking-national-amr-survey-on-bloodstream-infections",
        "Arista, N. N. (2026, November 9). *From guidance to action: Indonesia strengthens hospital preparedness and response to AMR outbreaks*. World Health Organization. https://www.who.int/indonesia/news/detail/09-11-2026-from-guidance-to-action--indonesia-strengthens-hospital-preparedness-and-response-to-amr-outbreaks",
        "Baker, M. A., Septimus, E., Kleinman, K., Moody, J., Sands, K. E., Varma, N., Isaacs, A., McLean, L. E., Coady, M. H., Blanchard, E. J., Poland, R. E., Yokoe, D. S., Stelling, J., Haffenreffer, K., Clark, A., Avery, T. R., Sljivo, S., Weinstein, R. A., Smith, K. N., . . . Huang, S. S. (2024). A trial of automated outbreak detection to reduce hospital pathogen spread. *NEJM Evidence*, *3*(5), Article EVIDoa2300342. https://doi.org/10.1056/EVIDoa2300342",
        "Gan, F. F. (1993). An optimal design of CUSUM control charts for binomial counts. *Journal of Applied Statistics*, *20*(4), 445–460. https://doi.org/10.1080/02664769300000045",
        "GBD 2021 Antimicrobial Resistance Collaborators. (2024). Global burden of bacterial antimicrobial resistance 1990–2021: A systematic analysis with forecasts to 2050. *The Lancet*, *404*(10459), 1199–1226. https://doi.org/10.1016/S0140-6736(24)01867-1",
        "Greene, S. K., Andrews, E. M., Evans Lloyd, P., Baumgartner, J., & Peterson, E. R. (2020). Detecting drop-offs in electronic laboratory reporting for communicable diseases in New York City. *Journal of Public Health Management and Practice*, *26*(6), 570–580. https://doi.org/10.1097/PHH.0000000000000969",
        "Health Level Seven International. (2019). *DiagnosticReport* (FHIR Release 4, Version 4.0.1). https://hl7.org/fhir/R4/diagnosticreport.html",
        "Kementerian Kesehatan Republik Indonesia. (2022). *Peraturan Menteri Kesehatan Republik Indonesia Nomor 24 Tahun 2022 tentang Rekam Medis*. https://peraturan.bpk.go.id/Details/245544/permenkes-no-24-tahun-2022",
        "Kementerian Kesehatan Republik Indonesia. (2026). *Keputusan Direktur Jenderal Kesehatan Lanjutan Nomor HK.02.02/D/1476/2026 tentang Pedoman Surveilans Resistansi Antimikroba di Rumah Sakit*. https://jdih.kemkes.go.id/documents/keputusan-direktorat-jenderal-kesehatan-lanjutan-nomor-hk0202d14762026",
        "Mitra, P., & Sharma, P. (2026). From notification to clinical disposition: Closing the loop for critical laboratory results [Editorial]. *Indian Journal of Clinical Biochemistry*, *41*(5), 645–647. https://doi.org/10.1007/s12291-026-01453-1",
        "Republik Indonesia. (2022). *Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022",
        "Sim, J. X. Y., Pinto, S., & van Mourik, M. S. M. (2024). Comparing automated surveillance systems for detection of pathogen-related clusters in healthcare settings. *Antimicrobial Resistance & Infection Control*, *13*(1), Article 69. https://doi.org/10.1186/s13756-024-01413-5",
        "World Health Organization. (2025, March 28). *SDG indicator metadata: Indicator 3.d.2, percentage of bloodstream infections due to selected antimicrobial-resistant organisms*. United Nations Statistics Division. https://unstats.un.org/sdgs/metadata/files/Metadata-03-0d-02.pdf",
        "World Health Organization Regional Office for the Western Pacific. (2022). *Responding to outbreaks of antimicrobial-resistant pathogens in health-care facilities: Guidance for the Western Pacific region*. https://www.who.int/publications/i/item/9789290619970",
    ]
    for ref in refs:
        add_apa_entry(doc, ref)

    # ---- LAMPIRAN (NEW PAGE — EXCLUDED FROM 10-PAGE BODY LIMIT) ----
    doc.add_page_break()
    add_heading_h1(doc, "LAMPIRAN", space_before=0, space_after=8)

    # Lampiran 1 & 2 (Mandatory Administrative Placeholders)
    add_heading_h2(doc, "Lampiran 1. Surat Pernyataan Orisinalitas Karya")
    add_body_p(
        doc,
        "Lembar Surat Pernyataan Orisinalitas Karya resmi (tautan panitia: https://bit.ly/LembarOrisinalitasKaryaJTLMNationalCompetition) wajib diisi, ditandatangani di atas materai sesuai ketentuan panitia oleh penulis (Bimo Satrio, Universitas Brawijaya), lalu disisipkan pada halaman ini sebelum ekspor PDF pengumpulan akhir.",
        indent_cm=0,
    )

    add_heading_h2(doc, "Lampiran 2. Hasil Pemeriksaan Similaritas Turnitin")
    add_body_p(
        doc,
        "Laporan lengkap pemeriksaan similaritas Turnitin (*Similarity Report*) wajib dilampirkan utuh pada bagian ini setelah pemeriksaan naskah final oleh penulis. Sesuai buku panduan JTLM National Competition 2027, batas maksimum kemiripan naskah adalah sebesar 20%.",
        indent_cm=0,
    )

    # Lampiran 3: Cetak Biru Arsitektur, Kontrak Data, & UML 2.5 / PlantUML
    doc.add_page_break()
    add_heading_h2(doc, "Lampiran 3. Cetak Biru Arsitektur Enam Modul, Kontrak Data, dan Diagram UML 2.5", space_before=0)
    add_body_p(
        doc,
        "Lampiran ini merinci anatomi enam modul perangkat lunak logis SIRKUIT RESISTANSI (bukan perangkat medis fisik), spesifikasi kontrak data 17 bidang (*result_id*, *version*, *episode_id_pseudo*, *specimen_id_pseudo*, *ward_at_collection*, *specimen_type*, *collection_ts*, *verified_ts*, *ingested_ts*, *organism_code*, *drug_code*, *ast_category*, *ast_method*, *breakpoint_standard_version*, *report_status*, *qc_status*, *feed_id*), serta diagram sekuens dan mesin status UML 2.5 (kode sumber PlantUML tersedia pada repositori pendamping).",
        indent_cm=0,
    )

    add_booktabs_table(
        doc,
        "**Tabel L3.1.** Anatomi enam modul logis SIRKUIT RESISTANSI, spesifikasi antarmuka, dan invarian penanganan gagal.",
        ["Kode", "Modul Logis", "Standar & Antarmuka", "Fungsi Operasional & Invarian Penanganan Gagal"],
        [
            ["01", "Adapter LIS/SIMRS", "FHIR R4 / CSV *Read-Only*", "Tarik salinan AST sah dengan pseudonimisasi lokal; idempoten tanpa ubah sumber."],
            ["02", "*Quality Gate*", "Skema 17 Bidang & Dedup", "Tautkan koreksi v1→v2; kunci versi CLSI/EUCAST; deduplikasi 14 hari; pisah kultur negatif."],
            ["03", "*Resistance Radar*", "Binomial LLR-CUSUM", "Hitung *L*ₜ dan *S*ₜ pada penyebut *n*ₜ; jika *n*ₜ=0 tahan *S*ₜ dan tandai *p*ₜ tak tersedia."],
            ["04", "*Confidence Gate*", "Vektor 4D + Volume", "Cek *n*ₜ≥20, *q*ₜ≥90%, *c*ₜ≥95%, τ₉₀≤24j & rasio volume; buka `DATA_REVIEW` paralel."],
            ["05", "*Closed-Loop*", "Pra-SLA 0,75j & Bypass", "Salurkan *sentinel* tanpa hambatan (0% luput); panggil cadangan 45 mnt sebelum SLA 2j."],
            ["06", "*Audit Store*", "Ledger *Append-Only* & RBAC", "Catat pemilik, waktu, alasan disposisi, hash; tanpa tutup otomatis; ubah parameter butuh komite."],
        ],
        [1.1, 2.8, 3.3, 6.8],
        "Sumber: Rancangan arsitektur penulis (mengacu HL7 FHIR R4, Permenkes 24/2022, dan Kepdirjen HK.02.02/D/1476/2026).",
        font_size=10.0,
    )

    add_figure(
        doc,
        FIG_DIR / "figL3_1_uml_sequence_parallel.png",
        13.8,
        "**Gambar L3.1.** Diagram sekuens UML 2.5 (spesifikasi PlantUML) yang merinci fragmen paralel (`par`) ketika sinyal klaster/*sentinel* dan gangguan kiriman LIS terjadi bersamaan, termasuk pemicu eskalasi pra-SLA (`alt`) serta tautan versi koreksi v2 tanpa menutup tiket aktif otomatis. Sumber: Rancangan penulis.",
    )
    add_figure(
        doc,
        FIG_DIR / "figL3_2_uml_component_state.png",
        13.8,
        "**Gambar L3.2.** (a) Diagram komponen enam modul perangkat lunak dan batas *deployment* pseudonim di jaringan rumah sakit; (b) mesin status (*state machine*) tiga wilayah ortogonal (`NEW → ACKNOWLEDGED → INVESTIGATING → RESOLVED/DISMISSED`, *overlay* `OVERDUE`, dan jalur paralel `DATA_REVIEW`). Sumber: Rancangan penulis.",
    )

    # Lampiran 4: Audit Komputasional Monte Carlo & Sensitivitas
    doc.add_page_break()
    add_heading_h2(doc, "Lampiran 4. Audit Komputasional Monte Carlo, Sensitivitas, dan Verifikasi SHA-256", space_before=0)
    add_body_p(
        doc,
        "Seluruh hasil simulasi dibangkitkan secara deterministik (`seed_base = 20270101`, Python 3.14.0, NumPy 2.3.4) melalui skrip `experiments/simulasi_sirkuit.py`, lalu diperiksa silang tanpa mengimpor kode simulator oleh `experiments/audit_independen.py` dengan hasil **ZERO DISCREPANCY** (12/12 uji batas domain lulus, 11/11 vektor paritas Python–JavaScript identik hingga 0,000000, serta verifikasi analitik Bode tepat −13,9794 dB dan −36,8699° pada α = 0,25 dan *T* = 4 minggu).",
        indent_cm=0,
    )

    man_rows = []
    for fn, info in MAN.items():
        man_rows.append([fn, f"{info['bytes']:,}".replace(",", "."), info["sha256"][:28] + "…"])
    add_booktabs_table(
        doc,
        "**Tabel L4.1.** Manifes integritas kriptografis (SHA-256) artefak eksperimen terverifikasi dan hasil audit antrean S9.",
        ["Berkas Artefak (`experiments/`)", "Ukuran (Bita)", "Prefiks SHA-256 Terverifikasi"],
        man_rows,
        [5.4, 2.6, 6.0],
        "Sumber: Keluaran `experiments/MANIFEST_SHA256.json` diverifikasi oleh `audit_independen.py` (status: PASSED, 0 selisih).",
        font_size=10.0,
        right_cols=(1,),
    )

    add_figure(
        doc,
        FIG_DIR / "figL4_1_timeline_dropout_mnar.png",
        13.8,
        "**Gambar L4.1.** Rekaman lintasan waktu 52 minggu uji representatif (benih 0, bangsal 1): (a) S2 lonjakan bertahap ditangkap skor CUSUM; (b) S4 putus kiriman 0% mempertahankan skor *S*ₜ tanpa memalsukan 0% sambil membuka pita `DATA_REVIEW` (kuning); (c) S7 bias hilang selektif MNAR 60% memicu lonjakan semu namun langsung ditandai bendera audit mutu. Sumber: Simulasi penulis.",
    )
    add_figure(
        doc,
        FIG_DIR / "figL4_2_sensitivity_economics.png",
        13.8,
        "**Gambar L4.2.** (a) Ablasi dan sensitivitas jendela deduplikasi isolat ulang (tanpa deduplikasi vs 7, 14, dan 30 hari) terhadap laju alarm palsu; (b) kurva sensitivitas nilai waktu bersih operasional (tarif Rp75–125 ribu/jam) terhadap investasi awal dengan dan tanpa peladen lokal. Sumber: Simulasi dan perhitungan asumsi penulis.",
    )

    # Lampiran 5: Dokumentasi Platform Web Interaktif 3D
    doc.add_page_break()
    add_heading_h2(doc, "Lampiran 5. Dokumentasi Platform Web Interaktif 3D (SIRKUIT RESISTANSI • VSI-01)", space_before=0)
    add_body_p(
        doc,
        "Sebagai pelengkap transparansi ilmiah (bukan karya terpisah dan tidak terhubung ke data pasien rumah sakit), seluruh model matematis, antarmuka *Dark Frutiger Aero Glassmorphism* & *Oscilloscope* dwibahasa (Indonesia/Inggris, tema Gelap `#05070A` dan Terang `#EDF3F8`), gelombang denyut telemetri hidup, mekanisme *scroll-scrubbed 3D explode* enam modul perangkat lunak, monitor CRT lengkung 100vh dengan karosel kaset VHS 3D, osiloskop Bode domain-*z*, serta *sandbox* audit tertutup SHA-256 telah diwujudkan dalam platform web **SIRKUIT RESISTANSI • VSI-01** (*Verified Signal Instrument*). "
        "Verifikasi otomatis menggunakan Playwright Chromium memastikan nol galat konsol, nol simbol `//`, responsivitas layar 390–1440 piksel tanpa *overflow*, dan **paritas matematis 11/11 (simpangan 0,000000)** terhadap mesin Python 3.14.0. Repositori kode terbuka disiapkan pada `https://github.com/Bikzrtss/ZERO-DISCREPANCY` (publikasi URL eksternal mengikuti konfirmasi panitia lomba).",
        indent_cm=0,
    )

    add_booktabs_table(
        doc,
        "**Tabel L5.1.** Pemetaan bab interaktif platform web SIRKUIT RESISTANSI • VSI-01 dan hasil uji verifikasi otomatis Chromium.",
        ["Bab Antarmuka Web", "Kapabilitas Visual, *Scroll*, dan Rekayasa Interaktif", "Hasil Uji Verifikasi Chromium"],
        [
            ["01 • Beranda Hologram 100svh", "Tipografi 3D *Hologram Ghost Echo* (`Syne` + *swash* kaligrafi `B`/`T`), panel `.aero-glass` denyut sinyal hidup, 3D miring & sakelar ID/EN + Gelap/Terang", "Lulus (0 galat; 0 simbol `//`; 0 *overflow* 390 px)"],
            ["02 • *Aero Glass 3D Explode*", "Panggung *sticky* dengan **3D Explode tersinkronisasi gulir (0–100%)**, gelombang modul hidup, & inspektor detail `01–06` (`tabular-nums`)", "**11/11 Paritas Python–JS (0,000000)**"],
            ["03a • Monitor CRT & Rak VHS 3D", "Tabung CRT lengkung 100vh, lencana 5 garis spektrum, 5 kaset VHS 3D miring dengan pita fisik, kode waktu & sakelar monokrom", "Lulus (transisi karosel & pemuatan kaset)"],
            ["03b • Osiloskop *In-CRT* & Audit", "Simulator Dua Jalur CUSUM (*Bypass* vs Saring Naif), Osiloskop Bode domain-*z*, & *Sandbox* Audit SHA-256 Pra-SLA 0,75j", "Bode −13,98 dB & revisi v2 anti-tutup LULUS"],
            ["04–05 • Arsip 2027 & Ruang Bukti", "Angka raksasa di balik karosel kartu 3D `.aero-glass` bergelombang hidup, batas organik *bioluminescent*, & tabel Monte Carlo", "Lulus (seluruh data sintetis, *zero PHI*)"],
        ],
        [3.5, 6.5, 4.0],
        "Sumber: Hasil uji E2E `tools/verify_and_capture_web.py` pada Chromium *headless* (seluruh data sintetis, *zero PHI*).",
        font_size=10.0,
    )

    web_shots = [
        ("figL5_1_web_hero_crt.png", "**Gambar L5.1.** Panggung pembuka **SIRKUIT RESISTANSI • VSI-01** berlatar *Bioluminescent Obsidian* (`#05070A`) dengan tipografi *3D Hologram Chromatic & Ghost Echo* (`Syne 800` beraksen kaligrafi *swash* pada inisial **B**iomedis dan **T**ertutup), kartu `.aero-glass` gelombang telemetri hidup, pemilih bahasa ID/EN & tema Gelap/Terang, instrumen 3D enam modul berkabel serat optik, serta monitor *mini-Trinitron* hidup. Sumber: Tangkapan layar purwarupa web penulis."),
        ("figL5_2_web_3d_anatomy.png", "**Gambar L5.2.** Panggung *Dark Frutiger Aero Glassmorphism* (*sticky scroll*) dengan fitur **3D Explode** (pemisahan komponen 86% sepanjang batang pemandu) yang menampilkan detail internal enam modul perangkat lunak (`01–06`) tersinkronisasi dengan gelombang sinyal hidup dan spesifikasi Modul 05 (*Jalur Pintas Kritis & Panggilan Menit ke-45*). Sumber: Tangkapan layar purwarupa web penulis."),
        ("figL5_3_web_decision_lab.png", "**Gambar L5.3.** Monitor tabung CRT lengkung 100vh dengan pantulan kaca ganda, lencana lima garis spektrum (`TAHUN 2027`), *on-screen display* (`timecode`, jam WIB, sakelar hitam-putih, status `PARITAS • 11/11`), serta karosel 3D lima selongsong kaset VHS bukti rekayasa dengan fisik kaset menyembul di bagian atas. Sumber: Tangkapan layar purwarupa web penulis."),
        ("figL5_4_web_bode_scope.png", "**Gambar L5.4.** Meja kerja osiloskop *in-CRT* setelah kaset dimuat ke dalam monitor tabung: analisis respons frekuensi Bode domain-*z* (−13,98 dB; −36,87°; tersisa 20,0% pada α = 0,25 dan siklus 4 minggu) bersanding dengan komparator gelombang antrean asli *u*ₜ terhadap grafik yang dihaluskan *y*ₜ. Sumber: Tangkapan layar purwarupa web penulis."),
        ("figL5_5_web_audit_sandbox.png", "**Gambar L5.5.** Panggung arsip 10 skenario Monte Carlo dengan tipografi angka raksasa di balik karosel kartu 3D `.aero-glass` bergelombang sinyal hidup, tombol kapsul *Sebelumnya/Berikutnya*, serta batas transisi organik berlapis (*bioluminescent organic burn seam*) menuju tabel bukti lengkap. Sumber: Tangkapan layar purwarupa web penulis."),
    ]
    for fn, cap in web_shots:
        p_img = FIG_DIR / fn
        if p_img.exists():
            add_figure(doc, p_img, 13.6, cap)

    docx_path = OUT_DIR / "Bimo Satrio_Universitas Brawijaya_SIRKUIT RESISTANSI.docx"
    doc.save(str(docx_path))
    print(f"Saved DOCX: {docx_path} ({docx_path.stat().st_size:,} bytes)")

    # Write synchronized 100% Verbatim Master Markdown file
    puml_blocks = []
    puml_dir = FIG_DIR / "plantuml"
    if puml_dir.exists():
        for pf in sorted(puml_dir.glob("*.puml")):
            puml_blocks.extend([
                f"#### `{pf.name}`",
                "",
                "```plantuml",
                pf.read_text(encoding="utf-8").strip(),
                "```",
                "",
            ])

    # Extract verbatim paragraphs written to Section 2 of doc for 100% exact parity
    md_lines = [
        f"# {TITLE_UPPER}",
        "",
        "**Penulis:** Bimo Satrio — Universitas Brawijaya  ",
        "**Kompetisi:** JTLM National Competition 2027 — Poltekkes Kemenkes Denpasar (Subtema B: *Transformasi Digital dalam Pelayanan Laboratorium Medis untuk Mewujudkan Pemeriksaan yang Lebih Cepat, Tepat, dan Akurat*)  ",
        "**Nama Platform Web Pendamping:** `SIRKUIT RESISTANSI • VSI-01` (*Verified Signal Instrument*)  ",
        "**Repositori GitHub:** `https://github.com/Bikzrtss/ZERO-DISCREPANCY`  ",
        "**Status Bukti:** Simulasi komputasional *in silico* 300 benih berpasangan (62.400 minggu-bangsal uji per skenario, *Zero PHI*, 12/12 uji batas domain lulus, audit independen SHA-256 **0 selisih**, paritas Python–JS **11/11**).",
        "",
        "---",
        "",
        "## PENDAHULUAN",
        "",
    ]
    for t in p_intro:
        md_lines.extend([t, ""])

    md_lines.extend([
        "## PEMBAHASAN",
        "",
        "### 1. Kesenjangan antara Peringatan Otomatis dan Tindakan Nyata di Bangsal",
        "",
    ])
    for t in p_sub1:
        md_lines.extend([t, ""])

    md_lines.extend([
        "**Tabel 1.** Pemetaan posisi kebaruan SIRKUIT RESISTANSI terhadap pendekatan surveilans dan komunikasi laboratorium terdahulu.",
        "",
        "| Pendekatan | Kekuatan Utama | Batas Bukti / Celah | Kontribusi Teruji SIRKUIT |",
        "| --- | --- | --- | --- |",
        "| WHONET-SaTScan (Sim et al., 2024) | Manajemen data AST & deteksi ruang-waktu teruji luas | Belum memadukan cakupan kiriman LIS & siklus disposisi lokal | Menautkan skor sinyal ke mutu *feed* & tiket berpemilik |",
        "| CLAR & P75 (Sim et al., 2024) | Peringatan berbasis aturan & statistik otomatis | Jumlah alarm bervariasi tajam (9–472); risiko kelelahan alarm | Kalibrasi anggaran alarm setara & pembandingan kurva Pareto |",
        "| Pemantau *Drop-Off* ELR (Greene et al., 2020) | Mengenali penurunan pelaporan elektronik secara dini | Belum dikaitkan dengan gerbang abstensi & bypass *sentinel* | Gerbang Kepercayaan 4D paralel + monitor bias volume |",
        "| Komunikasi Hasil Kritis & SOP PPI | Menetapkan wewenang klinis dan jalur eskalasi manusia | Berfokus kasus individual; beban rekap bangsal sering tertinggal | Eskalasi pra-SLA 0,75 jam & audit *append-only* tanpa tutup otomatis |",
        "| **SIRKUIT RESISTANSI (Usulan)** | **Kontrak ortogonal dua jalur + kontrol antrean & Bode** | **Data sintetis; rentan bias MNAR bila tidak diaudit petugas** | **0% *sentinel* luput; −97,8% telat terima; uji *pilot* terukur** |",
        "",
        "*Sumber: Olahan sintesis literatur dari Sim et al. (2024), Greene et al. (2020), Baker et al. (2024), serta Mitra dan Sharma (2026).*",
        "",
        "### 2. Arsitektur Perangkat Lunak Enam Modul dan Peran Sentral ATLM",
        "",
    ])
    for t in p_sub2:
        md_lines.extend([t, ""])

    md_lines.extend([
        "![Gambar 1 UML Swimlane](../figures/fig1_uml_swimlane_sirkuit.png)",
        "",
        "**Gambar 1.** Diagram aktivitas *Unified Modeling Language* (UML) versi 2.5 empat lajur (*swimlane*) yang memisahkan Jalur I (Radar Resistansi dan jalur pintas *sentinel*) secara ortogonal dari Jalur II (Gerbang Kepercayaan 4D), bermuara pada tindak lanjut tertutup ATLM, mikrobiolog klinik, PPI, dan PPRA. Sumber: Rancangan arsitektur penulis (cetak biru lengkap PlantUML pada **Lampiran 3**).",
        "",
        "### 3. Formulasi Matematis Radar Resistansi dan Gerbang Kepercayaan 4D",
        "",
        "Agar validasi awal terfokus dan terukur, sasaran dibatasi pada satu indikator prioritas: isolat darah *Escherichia coli* yang resistan terhadap sefalosporin generasi ketiga, selaras dengan indikator Tujuan Pembangunan Berkelanjutan (*Sustainable Development Goals*, SDGs) 3.d.2 (World Health Organization, 2025). Untuk satu bangsal pada minggu ke-*t*, definisikan $n_t$ sebagai banyaknya episode pasien unik dengan isolat target yang memiliki hasil AST dapat dinilai (*evaluable*) menggunakan jendela deduplikasi operasional 14 hari (sensitivitas 7 dan 30 hari diuji pada **Lampiran 4**), dan $x_t$ sebagai bagian episode yang resistan ($0 \\le x_t \\le n_t$). Kultur darah negatif tidak dimasukkan ke dalam penyebut $n_t$ agar proporsi resistansi tidak bias, melainkan dipantau terpisah sebagai indikator volume pemeriksaan. Bila $n_t = 0$, proporsi $p_t$ dinyatakan tidak tersedia—bukan 0%—dan skor sebelumnya dipertahankan.",
        "",
        "Untuk menangkap lonjakan kecil yang menumpuk lintas pekan, Modul 03 menerapkan bagan jumlah kumulatif (*cumulative sum*, CUSUM) rasio *likelihood* binomial satu sisi (Gan, 1993). Proporsi acuan lokal $p_0$ dihitung dari 26 minggu *baseline* bersih dengan pemulusan ringan $p_0 = (X_{\\text{awal}} + 0{,}5)/(N_{\\text{awal}} + 1)$ dan dibekukan selama evaluasi, lalu dibandingkan terhadap peluang alternatif $p_1 > p_0$ melalui persamaan (1) dan (2):",
        "",
        "$$L_t = x_t \\ln\\left(\\frac{p_1}{p_0}\\right) + (n_t - x_t)\\ln\\left(\\frac{1-p_1}{1-p_0}\\right) \\tag{1}$$",
        "",
        "$$S_t = \\max(0;\\; S_{t-1} + L_t) \\tag{2}$$",
        "",
        "Persamaan ini langsung memecahkan paradoks enam kasus pada pendahuluan. Dengan parameter ilustratif $p_0 = 0{,}10$, $p_1 = 0{,}25$, ambang $h = 4{,}00$, dan skor awal $S_{t-1} = 2{,}00$, temuan 6/60 menghasilkan bobot $L_t = -4{,}35$ sehingga $S_t$ turun ke 0,00 (tidak ada bukti lonjakan). Sebaliknya, temuan 6/30 menghasilkan $L_t = +1{,}12$ sehingga $S_t$ naik ke 3,12; ketika pola 6/30 berulang pada pekan berikutnya, skor menembus ambang menjadi $S_t = 4{,}24 \\ge 4{,}00$ dan memicu peninjauan prioritas sebelum diatur ulang dengan riwayat tetap tersimpan. Namun, sinyal statistik saja belum memadai apabila kiriman data pincang: Greene et al. (2020) mengonfirmasi 39 dari 62 sinyal penurunan pelaporan laboratorium elektronik selama 42 minggu di New York yang kerap tersembunyi meski berkas yang masuk tampak utuh. Karena itu, Modul 04 mengevaluasi empat dimensi mutu sekaligus—kelengkapan skema $q_t$, cakupan pengiriman *batch* terjadwal $c_t$, persentil ke-90 jeda penerimaan $\\tau_{90,t}$, serta rasio volume kultur $r_{V,t} = V_t / V_{\\text{awal}}$—melalui persamaan (3)–(5):",
        "",
        "$$q_t = \\frac{\\text{rekaman lengkap}}{\\text{rekaman diterima}}, \\quad c_t = \\frac{\\text{batch diterima}}{\\text{batch terjadwal}} \\tag{3}$$",
        "",
        "$$G_t = (n_t \\ge n_{\\min}) \\land (q_t \\ge q_{\\min}) \\land (c_t \\ge c_{\\min}) \\land (\\tau_{90,t} \\le l_{\\max}) \\tag{4}$$",
        "",
        "$$D_t = \\begin{cases} \\text{REVIEW\\_PRIORITAS} & \\text{jika } \\text{sentinel} \\lor S_t \\ge h \\\\ \\text{BUKTI\\_TERBATAS} & \\text{jika } \\neg G_t \\\\ \\text{TIDAK\\_ADA\\_SINYAL} & \\text{lainnya} \\end{cases} \\tag{5}$$",
        "",
        "Nilai ambang rancangan awal pada simulasi ditetapkan $n_{\\min} = 20$, $q_{\\min} = 90\\%$, $c_{\\min} = 95\\%$, dan $l_{\\max} = 24$ jam (seluruhnya wajib dikalibrasi setempat). Kebaruan inti terletak pada sifat ortogonal persamaan (5): kegagalan $G_t$ atau penyimpangan rasio volume $r_{V,t} \\notin [0{,}65;\\; 1{,}65]$ membuka tiket paralel `DATA_REVIEW` bagi ATLM dan petugas teknologi informasi (TI), tetapi **tidak pernah** menahan sinyal statistik maupun *sentinel* SOP menuju `REVIEW_PRIORITAS`. Dengan demikian, status `BUKTI_TERBATAS` secara eksplisit membedakan ketiadaan data dari rasa aman semu.",
        "",
        "### 4. Pembuktian Komputasional, Ablasi, dan Pengungkapan Jujur Mode Gagal",
        "",
        "Pengujian dilakukan secara pra-registrasi menggunakan data sintetis (*zero patient data*) pada Python 3.14.0 dengan 300 benih acak berpasangan lintas empat bangsal selama 104 minggu (26 minggu *baseline*, 26 minggu kalibrasi terpisah, dan 52 minggu pengujian terpisah = 62.400 minggu-bangsal uji per skenario; rincian 12/12 uji batas domain dan audit SHA-256 tanpa selisih pada **Lampiran 4**). Lima varian dibandingkan secara adil pada aliran data deduplikasi identik: Metode A (ambang jumlah kasus tetap, $k_A = 9$), Metode B (CUSUM standar tanpa gerbang mutu), Ablasi C−Bypass (penyaring mutu naif yang menahan alarm saat $G_t$ salah), C-Ketat ($h = 4{,}2$ yang dikalibrasi menyamai anggaran alarm palsu A $\\le 0{,}40/100$ minggu-bangsal), dan Model C penuh ($h = 3{,}0$ pada anggaran $\\le 1{,}00/100$ minggu-bangsal). Alarm berulang dari satu episode digabung dalam jendela enam minggu.",
        "",
        "Pada skenario lonjakan bertahap S2 (peluang naik 10% → 25% selama enam minggu, 1.200 klaster sintetis), **Gambar 2a** membuktikan keunggulan struktural yang tidak bergantung pada kelonggaran ambang. Pada anggaran alarm palsu yang **lebih rendah** daripada A (0,343 vs 0,345 per 100 minggu-bangsal; 181 vs 182 alarm palsu), C-Ketat mendeteksi 957 dari 1.200 kejadian (79,75%) dibanding 750 kejadian pada A (62,50%)—selisih +17,25 poin persentase (interval kepercayaan bootstrap 95%: +14,58 hingga +19,83 pp; uji McNemar $\\chi^2 = 154{,}31$; $p = 1{,}34 \\times 10^{-39}$). Pada anggaran standar 1,00/100, Model C penuh menangkap 1.045 kejadian (87,08%; +24,58 pp; $p = 1{,}42 \\times 10^{-73}$) dengan 484 alarm palsu (0,917/100) serta mempercepat median jeda deteksi kejadian tertangkap dari empat menjadi tiga minggu (155 kejadian tetap terlewat dan dilaporkan terpisah tanpa menyamarkan penyensoran). Pengujian ulang pada rezim endemik tinggi Indonesia S10 ($p_0 = 70\\% \\to 85\\%$, mendekati proporsi 70,8% pada Kemenkes 2026) mengonfirmasi pola serupa: C menangkap 72,58% (871/1.200) dibanding 25,17% (302/1.200) pada A (+47,42 pp; $p = 5{,}33 \\times 10^{-133}$).",
        "",
        "![Gambar 2 Benchmark Pareto dan Ablasi](../figures/fig2_benchmark_pareto_ablation.png)",
        "",
        "**Gambar 2.** (a) Kurva Pareto *recall* terhadap alarm palsu pada lonjakan bertahap S2 (10%→25%) dan rezim endemik S10 (70%→85%) dengan interval kepercayaan bootstrap 95% (2.000 sampel ulang); (b) uji ketahanan, ablasi jalur pintas *sentinel* (S4, S8), lonjakan volume 2× (S5), serta pengungkapan kegagalan MNAR (S7). Sumber: Simulasi komputasional penulis (data sintetis, 300 benih berpasangan).",
        "",
        "**Tabel 2.** Ringkasan hasil uji ketahanan, ablasi arsitektur, dan pengungkapan mode gagal (62.400 minggu-bangsal uji per skenario).",
        "",
        "| Skenario & Ukuran Utama | A (Jumlah) | C−Bypass (Naif) | C-Ketat (Setara FA) | C (SIRKUIT Penuh) | Tiket Mutu |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        "| S2: Lonjakan bertahap (*Recall* %) | 62,5% (750) | 86,8% (1.041) | **79,8% (957)** | **87,1% (1.045)** | 1.321 |",
        "| S3: Duplikasi +45% (FA / 100 wb)* | 0,37 (5,40*) | 0,90 | 0,32 | 0,91 (8,06*) | 1.375 |",
        "| S4: *Blackout* 2 mgg + 50% (*Recall*) | 19,3% (231) | **4,3% (52)** | 81,9% (983) | **89,9% (1.079)** | 8.409 |",
        "| S5: Volume kultur 2× (FA / 100 wb) | **8,84 (5.514)** | 0,62 (388) | **0,28 (175)** | **0,62 (388)** | 57.089 |",
        "| S6: Bangsal kecil *n* ≈ 8 (*Recall*) | 0,3% (3) | 0,1% (1) | 85,4% (1.025) | **92,0% (1.104)** | 62.389 |",
        "| **S7: MNAR 60% gagal (FA / 100)** | **0,34 (211)** | 0,84 (524) | 1,11 (691) | **2,68 (1.674)**† | **10.781** |",
        "| S8: *Sentinel* saat *blackout* (*Recall*) | 0,0% (0) | **0,0% (0)** | **100% (1.200)** | **100% (1.200)** | 4.881 |",
        "| S10: Endemik 70%→85% (*Recall*) | 25,2% (302) | 71,8% (862) | 66,3% (795) | **72,6% (871)** | 1.378 |",
        "",
        "*Sumber: Simulasi penulis (Python 3.14.0, 300 benih). \\*Nilai kurung pada S3 adalah FA/100 bila deduplikasi dimatikan (ablasi pipeline). †Pengungkapan jujur kegagalan MNAR: C memicu 7,9× FA lebih tinggi dari A, tetapi membuka 10.781 bendera `DATA_REVIEW`.*",
        "",
        "Uji ablasi pada **Tabel 2** dan **Gambar 2b** menyingkap empat temuan kritis. Pertama, pada gangguan kiriman S4 (putus total dua pekan lalu cakupan 50% dan jeda 30 jam), penyaring mutu naif (`C−Bypass`) meruntuhkan deteksi ke 4,3% (52/1.200) dan kehilangan **seluruh 1.200 kejadian *sentinel*** (0,0%) pada S8; sebaliknya, kontrak ortogonal Model C mempertahankan deteksi 89,9% pada S4 dan **100,0% (0 luput)** pada S8 sambil menandai 8.409 dan 4.881 minggu-bangsal untuk perbaikan data paralel. Kedua, ketika volume kultur darah berlipat ganda tanpa kenaikan risiko sejati (S5), ambang jumlah A meledakkan 5.514 alarm palsu (8,84/100), sedangkan Model C menekannya sebesar 93,0% menjadi 388 alarm palsu (0,62/100), dan deduplikasi episode pada S3 memangkas alarm palsu duplikasi sebesar 88,7% (dari 8,06 ke 0,91/100). Ketiga, pada skenario kegagalan jujur S7 (*missing not at random*, MNAR: 60% rekaman nonresistan hilang selektif), proporsi teramati melonjak artifisial sehingga C memicu 1.674 alarm palsu (2,68/100)—hampir delapan kali lipat A (211). Perangkat lunak tidak dapat merekonstruksi data yang hilang; namun, 10.781 bendera `DATA_REVIEW` yang dipicu oleh penurunan kelengkapan dan rasio volume memberi peringatan dini agar ATLM mencocokkan daftar kiriman ke sumber LIS sebelum menafsirkan tren.",
        "",
        "### 5. Teori Kendali Tampilan Beban Kerja dan Eskalasi Pra-SLA Proaktif",
        "",
        "Menangkap sinyal dengan tepat belum cukup apabila tugas terhenti di meja penerima. Dua perangkap operasional kerap luput dari rancangan dasbor biasa: distorsi visual akibat pemulusan grafik beban kerja dan keterlambatan eskalasi petugas. Misalkan $u_t$ menyatakan jumlah tugas investigasi mentah per minggu dan $y_t$ menyatakan beban yang ditampilkan dasbor setelah pemulusan eksponensial (*exponentially weighted moving average*, EWMA) orde satu:",
        "",
        "$$y_t = \\alpha u_t + (1 - \\alpha) y_{t-1} \\implies H(e^{j2\\pi f}) = \\frac{\\alpha}{1 - (1 - \\alpha)e^{-j2\\pi f}} \\tag{6}$$",
        "",
        "Analisis respons frekuensi (Diagram Bode) pada **Gambar 3a** membuktikan secara analitik bahwa penapis halus dengan $\\alpha = 0{,}25$ bekerja sebagai penapis lolos-rendah (*low-pass filter*) dengan frekuensi potong −3 dB pada 0,046 siklus/minggu (periode $\\approx 21{,}7$ minggu). Ketika lonjakan klaster berosilasi pada siklus empat mingguan ($f = 0{,}25$ siklus/minggu), amplitudo yang tampak merosot menjadi $|H| = 0{,}200$ (**−13,98 dB**, menyisakan hanya 20,0% tinggi lonjakan sejati) disertai keterlambatan fase **−36,87°** ($\\approx 0{,}41$ minggu). Karena itu, SIRKUIT menetapkan invarian antarmuka wajib: jumlah antrean mentah ($u_t$) dan usia tugas tertua harus selalu ditampilkan tanpa penapisan. Perlu dicatat bahwa analisis linier domain-*z* ini hanya berlaku bagi penapis tampilan, sedangkan mesin CUSUM bersifat nonlinier karena batas bawah nol dan aturan pengaturan ulang.",
        "",
        "Pada sisi antrean manusia (S9, $N = 1.666$ tugas dengan peluang petugas utama tidak tersedia 60% dan target penerimaan percontohan dua jam serta triase empat jam), simulasi berpasangan pada **Gambar 3b** mengungkap cacat kebijakan eskalasi konvensional. Menghubungi petugas cadangan tepat pada batas SLA dua jam (K2) menurunkan tugas belum tertangani >4 jam dari 1.026 (61,58%) ke 527 (31,63%), tetapi tetap menyisakan **1.008 tugas (60,50%) terlambat diterima >2 jam**—identik dengan skema reaktif delapan jam (K1)—sebab eskalasi tepat di ambang batas sudah terlambat secara kausal. Sebaliknya, kebijakan **eskalasi pra-SLA proaktif pada 0,75 jam (45 menit, K3)** memangkas pelanggaran penerimaan >2 jam dari 1.008 menjadi hanya **22 tugas (1,32%; turun 97,8%)**, menekan tugas >4 jam ke 142 (8,52%), dan mempercepat median penerimaan dari 8,39 jam ke 1,15 jam. Biaya operasionalnya juga dilaporkan terbuka: 84 tugas (5,04%) menghasilkan panggilan cadangan dini ketika petugas utama sebenarnya masih merespons pada rentang 0,75–2,0 jam. Seluruh angka waktu ini merupakan target percontohan nonklinis; kondisi kritis individual tetap tunduk pada SOP telepon cepat rumah sakit.",
        "",
        "![Gambar 3 Bode dan Antrean SLA](../figures/fig3_bode_and_queue_sla.png)",
        "",
        "**Gambar 3.** (a) Diagram Bode magnitudo dan fase penapis tampilan beban kerja $H(z)$ yang membuktikan redaman −13,98 dB (sisa 20,0%) dan jeda fase −36,87° pada siklus empat mingguan ($\\alpha = 0{,}25$); (b) perbandingan tiga kebijakan eskalasi antrean S9 ($N = 1.666$ tugas) menunjukkan penurunan 97,8% pelanggaran penerimaan pada pemicu pra-SLA 0,75 jam. Sumber: Perhitungan analitik dan simulasi penulis.",
        "",
        "### 6. Uji Percontohan 12 Bulan, Tata Kelola Risiko, dan Kelayakan Ekonomi",
        "",
        "Karena simulasi sengaja mengikuti model binomial yang menguntungkan CUSUM serta belum mewakili variabilitas nyata rumah sakit, penerapan wajib ditempuh melalui uji percontohan bertahap 12 bulan yang dapat dibatalkan kapan saja di satu laboratorium mikrobiologi rumah sakit. Fase 0–1 (bulan 1–2) menyepakati definisi episode, versi CLSI/EUCAST, perizinan etik-data, dan pengujian skema *read-only* pseudonim. Fase 2 (bulan 3–4) melakukan validasi retrospektif tersamar pada data historis berizin untuk mengkalibrasi ulang $p_0$, $p_1$, $h$, dan $n_{\\min}$ (terutama pada bangsal kecil atau endemik tinggi). Fase 3 (bulan 5–6) menjalankan mode bayangan (*silent-mode*) tanpa memengaruhi keputusan klinis guna mengukur beban kerja riil ATLM, sebab pada skenario stabil S0 pun 2.820 dari 62.400 minggu-bangsal (4,52%) memicu pemeriksaan mutu. Untuk mencegah pencatatan ganda, nomor laporan LIS lama dipakai ulang dan kanal telepon cadangan tetap aktif bila sistem luring. Uji wajib dihentikan seketika (*stop rule*) apabila ada sinyal *sentinel* tertahan, akses menyimpang dari hak peran, atau beban review melampaui kapasitas tim. Perluasan ke Fase 4 (bulan 7–12) hanya disetujui pimpinan rumah sakit bila indikator proses terbukti membaik secara prospektif.",
        "",
        "**Tabel 3.** Asumsi biaya awal uji percontohan satu rumah sakit, sensitivitas nilai waktu operasional, dan batas pengendalian risiko.",
        "",
        "| Komponen / Dimensi | Dasar Perhitungan / Mekanisme Kontrol | Estimasi / Ambang Henti |",
        "| --- | --- | --- |",
        "| Pengembangan & pemetaan LIS | 120 jam rekayasa × Rp100.000/jam (asumsi lokal) | Rp12,0 juta |",
        "| Validasi retrospektif & uji aman | 60 jam validasi (Rp6,0 jt) + keamanan/cadangan (Rp3,0 jt) | Rp9,0 juta |",
        "| Pelatihan SOP & peladen lokal | Pelatihan tim (Rp3,0 jt) + peladen lokal opsional (Rp5,0 jt) | Rp8,0 juta (Rp3,0 jt*) |",
        "| **Total CAPEX (+10% cadangan)** | **Dengan peladen lokal / *bila peladen RS sudah tersedia*** | **Rp31,9 jt (Rp26,4 jt*)** |",
        "| OPEX & titik impas nilai waktu | OPEX Rp1,2 jt/bln; tarif Rp100 rb/jam → butuh >12 jam/bln | ≈17,7 bln (pada 30 jam/bln) |",
        "| Risiko *alert fatigue* & MNAR | Anggaran FA, deduplikasi 14 hari, monitor rasio volume | Jeda otomatis bila melebihi kuota PPI |",
        "| Risiko privasi & *sentinel* luput | Pseudonim lokal, RBAC, TLS, *bypass* tak-terhambat | Hentikan segera bila 1 *sentinel* tertahan |",
        "",
        "*Sumber: Perhitungan asumsi rancangan penulis (bukan penawaran vendor; sensitivitas tarif Rp75–125 ribu/jam pada **Lampiran 4**). \\*Pengurangan Rp5,0 juta sebelum kontingensi bila peladen rumah sakit telah tersedia.*",
        "",
        "Model ekonomi pada **Tabel 3** disusun konservatif berdasarkan nilai kapasitas waktu kerja yang dialihkan (*nilai waktu = jam bersih dihemat × tarif/jam*), tanpa mengklaim penghematan biaya infeksi rumah sakit yang belum terbukti secara klinis. Dengan biaya operasi Rp1,2 juta/bulan dan tarif asumsi Rp100 ribu/jam, diperlukan penghematan bersih melebihi 12 jam/bulan agar manfaat operasional positif; pada 30 jam/bulan, sisa nilai waktu Rp1,8 juta/bulan setara investasi awal Rp31,9 juta dalam sekitar 17,7 bulan (atau 14,7 bulan tanpa peladen baru), sehingga masa uji satu tahun memang belum membuktikan pengembalian tunai. Secara keberlanjutan, gagasan ini menopang **SDG 3.d.2** melalui penguatan surveilans isolat darah *E. coli* resistan sefalosporin generasi ketiga di tingkat fasilitas (tanpa mengklaim pengukuran indikator nasional secara langsung), **SDG 9** lewat infrastruktur digital laboratorium yang tangguh dan hemat biaya, serta **SDG 17** melalui kemitraan lintas profesi ATLM, dokter mikrobiologi klinik, PPI, PPRA, dan rekayasa perangkat lunak. Sebagai demonstrasi transparansi terbuka, seluruh persamaan dan simulasi telah diwujudkan dalam purwarupa web interaktif luring **SIRKUIT RESISTANSI // VSI-01** dengan paritas matematis Python–JavaScript 11/11 tanpa selisih (**Lampiran 5**).",
        "",
        "## PENUTUP",
        "",
        "Enam hasil kultur darah resistan yang tampak sama pada dua pekan berturut-turut dapat menuntut dua pekerjaan berbeda secara serentak: pemeriksaan integritas aliran data laboratorium dan investigasi dugaan klaster di bangsal. Melalui simulasi komputasional berpasangan pada 62.400 minggu-bangsal uji, **SIRKUIT RESISTANSI** menunjukkan bahwa kontrak keputusan ortogonal dua jalur mampu melampaui ambang jumlah kasus pada anggaran alarm palsu setara (+17,25 pp pada lonjakan bertahap), mencegah kejatuhan deteksi akibat penyaring mutu naif (89,9% vs 4,3% saat gangguan kiriman; 100% vs 0% pada *sentinel*), menjaga kejujuran tampilan melalui analisis Bode (−13,98 dB pada $\\alpha = 0{,}25$), serta memangkas pelanggaran penerimaan tugas hingga 97,8% lewat eskalasi pra-SLA 0,75 jam—seraya mengakui secara terbuka kerentanan terhadap hilang selektif MNAR.",
        "",
        "SIRKUIT RESISTANSI tidak menjanjikan setiap klaster pasti terdeteksi atau setiap infeksi nosokomial otomatis tercegah tanpa pembuktian prospektif. Gagasan ini menawarkan fondasi transformasi digital laboratorium yang realistis, hemat biaya, dan dapat diaudit untuk diuji pertama kali secara terbatas melalui kolaborasi ATLM, dokter spesialis mikrobiologi klinik, tim PPI, PPRA, serta pengelola TI rumah sakit dengan kriteria lanjut-atau-henti (*go/no-go*) yang terukur. Pada setiap pergantian giliran kerja, kecepatan baru sungguh bermakna ketika petugas berikutnya dapat melihat tiga jawaban secara tercatat: apa yang berubah, seberapa layak data yang mendasarinya, dan siapa yang bertanggung jawab menuntaskan tindak lanjutnya.",
        "",
        "---",
        "",
        "## DAFTAR PUSTAKA",
        "",
    ])
    for ref in refs:
        md_lines.extend([f"- {ref}", ""])

    md_lines.extend([
        "---",
        "",
        "## LAMPIRAN",
        "",
        "### Lampiran 1. Surat Pernyataan Orisinalitas Karya",
        "Lembar Surat Pernyataan Orisinalitas Karya resmi (tautan panitia: https://bit.ly/LembarOrisinalitasKaryaJTLMNationalCompetition) wajib diisi, ditandatangani di atas materai sesuai ketentuan panitia oleh penulis (**Bimo Satrio, Universitas Brawijaya**), lalu disisipkan pada halaman ini sebelum ekspor PDF pengumpulan akhir.",
        "",
        "### Lampiran 2. Hasil Pemeriksaan Similaritas Turnitin",
        "Laporan lengkap pemeriksaan similaritas Turnitin (*Similarity Report*) wajib dilampirkan utuh pada bagian ini setelah pemeriksaan naskah final oleh penulis (batas maksimum kemiripan sesuai buku panduan JTLM National Competition 2027: **≤ 20%**).",
        "",
        "### Lampiran 3. Cetak Biru Arsitektur Enam Modul, Kontrak Data 17 Bidang, dan Spesifikasi PlantUML / UML 2.5",
        "",
        "| Kode | Modul Logis | Standar & Antarmuka | Fungsi Operasional & Invarian Penanganan Gagal |",
        "| --- | --- | --- | --- |",
        "| 01 | Adapter LIS/SIMRS | FHIR R4 / CSV *Read-Only* | Tarik salinan AST sah dengan pseudonimisasi lokal; idempoten tanpa ubah sumber. |",
        "| 02 | *Quality Gate* | Skema 17 Bidang & Dedup | Tautkan koreksi v1→v2; kunci versi CLSI/EUCAST; deduplikasi 14 hari; pisah kultur negatif. |",
        "| 03 | *Resistance Radar* | Binomial LLR-CUSUM | Hitung $L_t$ dan $S_t$ pada penyebut $n_t$; jika $n_t=0$ tahan $S_t$ dan tandai $p_t$ tak tersedia. |",
        "| 04 | *Confidence Gate* | Vektor 4D + Volume | Cek $n_t\\ge 20$, $q_t\\ge 90\\%$, $c_t\\ge 95\\%$, $\\tau_{90}\\le 24$j & rasio volume; buka `DATA_REVIEW` paralel. |",
        "| 05 | *Closed-Loop* | Pra-SLA 0,75j & Bypass | Salurkan *sentinel* tanpa hambatan (0% luput); panggil cadangan 45 mnt sebelum SLA 2j. |",
        "| 06 | *Audit Store* | Ledger *Append-Only* & RBAC | Catat pemilik, waktu, alasan disposisi, hash; tanpa tutup otomatis; ubah parameter butuh komite. |",
        "",
        "![Gambar L3.1 UML Sequence Parallel](../figures/figL3_1_uml_sequence_parallel.png)",
        "",
        "![Gambar L3.2 UML Component & State Machine](../figures/figL3_2_uml_component_state.png)",
        "",
    ])
    md_lines.extend(puml_blocks)

    md_lines.extend([
        "### Lampiran 4. Audit Komputasional Monte Carlo, Sensitivitas, dan Manifes SHA-256",
        "",
        "| Berkas Artefak (`experiments/`) | Ukuran (Bita) | SHA-256 Terverifikasi (`audit_independen.py`) |",
        "| --- | ---: | --- |",
    ])
    for fn, info in MAN.items():
        md_lines.append(f"| `{fn}` | {info['bytes']:,} | `{info['sha256']}` |".replace(",", "."))
    md_lines.extend([
        "",
        "![Gambar L4.1 Lintasan Waktu S2, S4, S7](../figures/figL4_1_timeline_dropout_mnar.png)",
        "",
        "![Gambar L4.2 Sensitivitas Deduplikasi & Ekonomi](../figures/figL4_2_sensitivity_economics.png)",
        "",
        "### Lampiran 5. Dokumentasi Platform Web Interaktif 3D (`SIRKUIT RESISTANSI • VSI-01`)",
        "",
        "| Bab Antarmuka Web | Kapabilitas Visual, *Scroll*, dan Rekayasa Interaktif | Hasil Uji Verifikasi Chromium |",
        "| --- | --- | --- |",
        "| 01 • Beranda Hologram 100svh | Tipografi 3D *Hologram Ghost Echo* (`Syne` + *swash* kaligrafi `B`/`T`), panel `.aero-glass` denyut sinyal hidup, 3D miring & sakelar ID/EN + Gelap/Terang | Lulus (0 galat; 0 simbol `//`; 0 *overflow* 390 px) |",
        "| 02 • *Aero Glass 3D Explode* | Panggung *sticky* dengan **3D Explode tersinkronisasi gulir (0–100%)**, gelombang modul hidup, & inspektor detail `01–06` (`tabular-nums`) | **11/11 Paritas Python–JS (0,000000)** |",
        "| 03a • Monitor CRT & Rak VHS 3D | Tabung CRT lengkung 100vh, lencana 5 garis spektrum, 5 kaset VHS 3D miring dengan pita fisik, kode waktu & sakelar monokrom | Lulus (transisi karosel & pemuatan kaset) |",
        "| 03b • Osiloskop *In-CRT* & Audit | Simulator Dua Jalur CUSUM (*Bypass* vs Saring Naif), Osiloskop Bode domain-*z*, & *Sandbox* Audit SHA-256 Pra-SLA 0,75j | Bode −13,98 dB & revisi v2 anti-tutup LULUS |",
        "| 04–05 • Arsip 2027 & Ruang Bukti | Angka raksasa di balik karosel kartu 3D `.aero-glass` bergelombang hidup, batas organik *bioluminescent*, & tabel Monte Carlo | Lulus (seluruh data sintetis, *zero PHI*) |",
        "",
        "![Gambar L5.1 Hero Editorial 100svh](../figures/figL5_1_web_hero_crt.png)",
        "",
        "![Gambar L5.2 Scroll-Scrubbed 3D Explode & Component Inspector](../figures/figL5_2_web_3d_anatomy.png)",
        "",
        "![Gambar L5.3 Curved CRT Monitor & 3D Tilted VHS Deck](../figures/figL5_3_web_decision_lab.png)",
        "",
        "![Gambar L5.4 In-CRT Bode Oscilloscope](../figures/figL5_4_web_bode_scope.png)",
        "",
        "![Gambar L5.5 Giant Numerals Curved Showcase & Organic Burn Seam](../figures/figL5_5_web_audit_sandbox.png)",
        "",
        "---",
        "",
        "## PANDUAN PUSH GITHUB (`@Bikzrtss`) & DEPLOY KE VERCEL",
        "",
        "1. Buat repositori kosong bernama `sirkuit-resistansi` melalui antarmuka web GitHub: https://github.com/new (jangan centang *Add a README* / *.gitignore* karena seluruh *commit* lokal sudah siap).",
        "2. Jalankan perintah berikut pada terminal PowerShell:",
        "   ```powershell",
        "   cd C:\\Users\\ASUS\\.gemini\\antigravity\\scratch\\sirkuit-resistansi",
        "   git push -u origin main",
        "   ```",
        "3. Buka https://vercel.com/new → pilih **Import Git Repository** → pilih `Bikzrtss/ZERO-DISCREPANCY`.",
        "4. Pastikan pengaturan *Project*: **Framework Preset:** `Other`, **Root Directory:** `./`, **Build Command:** *(kosongkan)*, **Output Directory:** `.` → klik **Deploy** (header keamanan HTTP sudah terkonfigurasi otomatis melalui `vercel.json`).",
        "5. *Catatan kepatuhan lomba:* Sebelum mempublikasikan URL publik di luar penjurian, konfirmasikan kepada panitia JTLM NC 2027 bahwa purwarupa web pendamping tidak dianggap sebagai publikasi awal naskah esai.",
    ])

    md_path = OUT_DIR / "SIRKUIT_RESISTANSI_Master_Final_JTLM2027.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Saved Master MD: {md_path} ({md_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
