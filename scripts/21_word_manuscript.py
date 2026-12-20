"""21. solis: Claude dokumenta XML eksports (prose view) -> Word manuskripts report/manuscript/*.docx.
Apakšraksts pēc '_' (E_dyn -> E + dyn), arī tabulās; vienādojumi kā Word formulas (OMML); Open points sadaļa izlaista.
Lieto: python scripts/21_word_manuscript.py <doc.xml> <out.docx>"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Cm, Pt, RGBColor

REPO = Path(r"C:/Sendwichs_Claude")
PAPER = REPO / "report/data/paper"
MEDIA = {"blob/cafe8920-0563": REPO / "References/Fig._sandwich_shematic_&_sample.png",
         "blob/b2fca34e-88dc": PAPER / "core_thickness_eta_phi.png",
         "blob/ef1b6e68-a3dc": PAPER / "core_thickness_corr.png"}
EMBED = {"node/6046cca6-b31c": PAPER / "fig2_eta_phi.png", "node/4e6faa37-daa5": PAPER / "fig3_dyn_static.png"}
WIDTH = {"blob/cafe8920-0563": 16.0, "blob/ef1b6e68-a3dc": 15.0}
SKIP_IDS = {".106"}                 # melnraksta rinda (datums, autors)
FONT = "Times New Roman"

# ---------- teksts ar apakšrakstiem ----------
URL = re.compile(r"https?://\S+")
SUB = re.compile(r"(?<=[A-Za-zα-ωΑ-Ωκηφ\)])_([A-Za-z0-9]+)")


def pieces(text):
    """[(teksts, apakšraksts?)] — URL nemaina."""
    out, pos = [], 0
    for m in URL.finditer(text):
        out += _subs(text[pos:m.start()]); out.append((m.group(0), False)); pos = m.end()
    return out + _subs(text[pos:])


def _subs(t):
    out, pos = [], 0
    for m in SUB.finditer(t):
        out.append((t[pos:m.start()], False)); out.append((m.group(1), True)); pos = m.end()
    out.append((t[pos:], False))
    return [p for p in out if p[0]]


def add_runs(par, segs, size=None, prev_letter=[""]):
    for text, it, bd in segs:
        # '_dyn' palaides sākumā pēc kursīvā E (iepriekšējā palaidē)
        if text.startswith("_") and prev_letter[0] and re.match(r"_[A-Za-z0-9]+", text):
            m = re.match(r"_([A-Za-z0-9]+)", text)
            r = par.add_run(m.group(1)); r.font.subscript = True; r.italic = it; r.bold = bd
            _font(r, size); text = text[m.end():]
        for t, sub in pieces(text):
            r = par.add_run(t); r.italic = it; r.bold = bd; r.font.subscript = sub or None; _font(r, size)
        if text:
            prev_letter[0] = text[-1] if text[-1].isalpha() else ""


def _font(r, size):
    r.font.name = FONT
    if size:
        r.font.size = Pt(size)


def segments(el, it=False, bd=False, links=None):
    """Elementa teksts kā [(teksts, kursīvs, trekns)]; saites href savāc links sarakstā."""
    out = []
    if el.text and el.tag in ("text", "italic", "bold", "link"):
        out.append((el.text, it, bd))
    for ch in el:
        if ch.tag in ("text", "italic", "bold", "link"):
            out += segments(ch, it or ch.tag == "italic", bd or ch.tag == "bold", links)
            if ch.tag == "link" and links is not None:
                links.append(ch.get("href"))
        if ch.tail:
            out.append((ch.tail, it, bd))
    return out


# ---------- OMML vienādojumi ----------
M = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


def r(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    return f'<m:r>{sty}<m:t xml:space="preserve">{t}</m:t></m:r>'


def sub(base, s, plain_sub=True):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{r(s, plain_sub)}</m:sub></m:sSub>"


def frac(n, d):
    return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"


def paren(x, l="(", rr=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{l}"/><m:endChr m:val="{rr}"/></m:dPr><m:e>{x}</m:e></m:d>'


def sup(base, s):
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{r(s, True)}</m:sup></m:sSup>"


def sqrt(x):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{x}</m:e></m:rad>'


EQ = {
    "eta": r("η=") + frac(sub(r("f"), "b") + r("−", True) + sub(r("f"), "a"), sub(r("f"), "n")) + r(",    ", True)
    + paren(r("v") + paren(sub(r("f"), "a")), "|", "|") + r("=") + paren(r("v") + paren(sub(r("f"), "b")), "|", "|")
    + r("=") + frac(sub(r("v"), "max"), sqrt(r("2", True))),
    "mse": sub(r("η"), "n") + r("=") + paren(r("1", True) + r("−", True) + sub(r("φ"), "n")) + sub(r("η"), "b")
    + r("+", True) + sub(r("φ"), "n") + sub(r("η"), "s"),
    "es": sub(r("E"), "S") + r("=") + frac(sub(r("E"), "dyn"), r("1", True) + r("+", True) + r("0.783", True)
    + frac(sub(r("E"), "dyn"), r("κG")) + sup(paren(frac(r("t"), r("L"))), "2")),
}


def equation(doc, key, num):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p._p.append(parse_xml(f"<m:oMathPara {M}><m:oMath>{EQ[key]}</m:oMath></m:oMathPara>"))
    q = doc.paragraphs[-1]
    rr = q.add_run(f"    ({num})"); _font(rr, None)


# ---------- dokuments ----------
def setup():
    d = Document()
    s = d.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, side, Cm(2.5))
    st = d.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format; pf.line_spacing = 1.0; pf.space_before = Pt(0); pf.space_after = Pt(6)
    lb = d.styles["List Bullet"].paragraph_format; lb.line_spacing = 1.0; lb.space_before = Pt(0); lb.space_after = Pt(6)
    # lappušu numuri
    fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        run = fp.add_run()
        if kind:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); run._r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
    return d


def set_cell_border(table):
    tbl = table._tbl
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
        borders.append(e)
    tbl.tblPr.append(borders)


def para(doc, el, style=None, size=None, align=None, prefix=None, keep_next=False):
    links = []
    segs = segments(el, links=links)
    p = doc.add_paragraph(style=style)
    if prefix:
        add_runs(p, [(prefix, False, False)], size)
    add_runs(p, segs, size, prev_letter=[""])
    if links and style == "REF":
        pass
    if align is not None:
        p.alignment = align
    if keep_next:
        p.paragraph_format.keep_with_next = True
    return p, links


def table(doc, el):
    rows = el.findall("row")
    ncol = len(rows[0].findall("cell"))
    t = doc.add_table(rows=len(rows), cols=ncol); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_cell_border(t)
    t.autofit = False
    def txt(cell):
        return " ".join("".join(x[0] for x in segments(pe)) for pe in cell.findall("paragraph"))
    cols = [[txt(row.findall("cell")[j]) for row in rows] for j in range(ncol)]
    # minimālais platums = garākais vārds (~0,21 cm uz zīmi pie 11 pt); atlikums pēc datu teksta garuma
    minw = [0.235 * max(len(w) for c in col for w in (re.split(r"[\s\-–]+", c) or [""])) + 0.35 for col in cols]   # Word pārnes arī pie defises
    extra = [sum(len(c) for c in col[1:]) / max(len(col) - 1, 1) for col in cols]          # vidējais datu teksta garums
    W = 16.0; rest = max(W - sum(minw), 0)
    widths = [Cm(m + rest * e / sum(extra)) for m, e in zip(minw, extra)]
    for j, col in enumerate(t.columns):
        col.width = widths[j]
    for row in t.rows:
        for j, c in enumerate(row.cells):
            c.width = widths[j]
    for i, row in enumerate(rows):
        for j, cell in enumerate(row.findall("cell")):
            c = t.cell(i, j); c.paragraphs[0].text = ""
            first = True
            for pe in cell.findall("paragraph"):
                p = c.paragraphs[0] if first else c.add_paragraph(); first = False
                p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
                add_runs(p, segments(pe), None, prev_letter=[""])
                if cell.get("header") == "true":
                    for rn in p.runs:
                        rn.bold = True
    sp = doc.add_paragraph().paragraph_format; sp.space_after = Pt(0); sp.line_spacing = Pt(6)   # 6 pt atstarpe pēc tabulas


def picture(doc, path, width_cm):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(str(path), width=Cm(width_cm))


def caption(doc, text_or_el):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
    segs = [(text_or_el, False, False)] if isinstance(text_or_el, str) else segments(text_or_el)
    # "Figure N." trekns
    full = "".join(s[0] for s in segs)
    m = re.match(r"(Figure S?\d+\.|Table \d+\.)", full)
    if m:
        add_runs(p, [(m.group(1), False, True)], None); rest = full[m.end():]
        add_runs(p, [(rest, False, False)], None, prev_letter=[""])
    else:
        add_runs(p, segs, None, prev_letter=[""])
    return p


def build(xml_path, out):
    root = ET.parse(xml_path).getroot()
    doc = setup()
    eq_no = 0; skip_section = False; ref_no = 0
    for el in root:
        eid = el.get("id", "")
        if el.tag == "paragraph" and el.get("heading"):
            lvl = int(el.get("heading")); text = "".join(s[0] for s in segments(el))
            if lvl == 2:
                skip_section = text.startswith("Open points")
                if text.startswith("Supplementary"):
                    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            if skip_section:
                continue
            # virsraksti kā parasta rindkopa (bez Heading stiliem): treknraksts, 6 pt pirms un pēc
            p = doc.add_paragraph(); add_runs(p, segments(el), None, prev_letter=[""])
            for rn in p.runs:
                rn.bold = True; rn.italic = lvl == 3
            pf = p.paragraph_format; pf.space_before = Pt(6); pf.space_after = Pt(6); pf.keep_with_next = True
            if lvl == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue
        if skip_section or eid in SKIP_IDS:
            continue
        if el.tag == "paragraph":
            text = "".join(s[0] for s in segments(el))
            if text.startswith("To be submitted as a separate file"):
                continue
            if re.match(r"Table \d+\.", text):
                p = caption(doc, el); p.paragraph_format.keep_with_next = True; continue
            if eid in (".31574",):
                para(doc, el, align=WD_ALIGN_PARAGRAPH.CENTER); continue
            if eid in (".31603", ".31643") or text.startswith("ORCID"):
                para(doc, el, align=WD_ALIGN_PARAGRAPH.CENTER); continue
            if not text.strip() and not len(el):
                continue
            para(doc, el, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        elif el.tag == "codeBlock":
            eq_no += 1; equation(doc, ["eta", "mse", "es"][eq_no - 1], eq_no)
        elif el.tag == "table":
            table(doc, el)
        elif el.tag == "figure":
            ps = el.findall("paragraph")
            media = ps[0].find("media")
            picture(doc, MEDIA[media.get("blob")], WIDTH.get(media.get("blob"), 9.0))
            for cp in ps[1:]:
                caption(doc, cp)
        elif el.tag == "embed":
            picture(doc, EMBED[el.get("ref")], 9.0); caption(doc, el.get("caption"))
        elif el.tag == "list":
            kind = el.get("kind"); refs = el.get("id") == ".23916"
            for n, li in enumerate(el.findall("listItem"), 1):
                for k, pe in enumerate(li.findall("paragraph")):
                    if refs:
                        ref_no += 1
                        p, links = para(doc, pe, prefix=f"[{n}] ")
                        p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)
                        full = "".join(s[0] for s in segments(pe))
                        for h in dict.fromkeys(links):
                            if h and h not in full and "doi.org" in h:
                                add_runs(p, [(" " + h, False, False)], None)
                    elif kind == "ordered":
                        p, _ = para(doc, pe, prefix=f"{n}. " if k == 0 else None, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                        p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.75)
                    else:
                        p, _ = para(doc, pe, style="List Bullet", align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    doc.save(out)
    print("saglabāts", out, "vienādojumi", eq_no)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
