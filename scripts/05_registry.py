"""Izveido paraugu reģistra sākumversiju: registry/paraugu_registrs.xlsx.

Vienreizējs sākuma solis: savāc visus paraugu nosaukumus (Polytec, Instron, Metrum, izmēru faili),
saskaņo tos (naming.canonical_id), ievieto visus atsevišķos izmēru mērījumus un izveido tukšas
kolonnas, kas jāaizpilda lietotājam. Kad reģistrs ir aizpildīts, tas ir avots — skripts to
nepārraksta (tikai ar --force).

    python scripts/05_registry.py [--force]
"""
from __future__ import annotations

import datetime as dt
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sandwich import naming  # noqa: E402
from sandwich.config import DATA_ROOT, OUTPUT_DIR  # noqa: E402

warnings.filterwarnings("ignore")
REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "registry" / "paraugu_registrs.xlsx"

# Izmēru avoti: (fails, lapa, izkārtojums). Secība = prioritāte, ja paraugs ir vairākos failos.
DIM_SOURCES = [
    ("06.03.2026/06.03.2026 izmeri.xlsx", None, "session"),
    ("09.03.2026/11.02.2026/11.02.2026 izmēri.xlsx", None, "session"),
    ("16.03.2026/izmēri 16.03.2026.xlsx", None, "session"),
    ("17.02.2026/17.02.2026 izmēri.xlsx", None, "session"),
    ("18.02.2026/11.02.2026 izmēri.xlsx", None, "session"),
    ("23.02.2026/paraugu izmēri 23.02.2026.xlsx", None, "session"),
    ("24.03.2026/izmēri 24.03.2026.xlsx", None, "session"),
    ("Sandwich/sagriestie paraugi.xlsx", None, "cut"),
    ("Sandwich data all.xlsx", "Sandwich-ply+Aspen", "panel"),
    ("Sandwich data all.xlsx", "Torx", "panel"),
    ("Sandwich data all.xlsx", "Balsa", "panel"),
    ("Ozols/ozols tabula.xlsx", "Torx", "panel"),
]
# Pieļaujamā novirze no parauga mediānas: max(mm, daļa). Lielāka -> izslēgts, jāpārbauda.
TOL = {"L": (1.5, 0.03), "b": (1.5, 0.03), "t": (0.6, 0.05)}


# ----------------------------------------------------------------------------- nolasīšana
def _num(v):
    """Skaitlis vai (skaitlis, piezīme) no teksta ar drukas kļūdu; None, ja nav."""
    if v is None or isinstance(v, (dt.datetime, dt.time)):
        return None, ""
    if isinstance(v, (int, float)):
        return float(v), ""
    s = str(v).strip().replace(",", ".")
    if not s or s.startswith("#"):
        return None, ""
    fixed = re.sub(r"\.{2,}", ".", s)
    try:
        return float(fixed), (f"failā '{s}'" if fixed != s else "")
    except ValueError:
        return None, f"failā '{s}' (nav skaitlis)"


def _date(v):
    if isinstance(v, dt.datetime):
        d = v.date()
        # Excel '07.01.2026' nolasīts kā 1. jūlijs -> apmainām dienu ar mēnesi
        if d.year == 2026 and d.day == 1 and d.month > 3:
            d = dt.date(d.year, 1, d.month)
        return d
    if isinstance(v, str):
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d.%m.%Y"):
            try:
                return dt.datetime.strptime(v.strip(), fmt).date()
            except ValueError:
                pass
    return None


_NAME_OK = re.compile(r"^(?:\d[.\dA-Za-z-]*-[\w.-]+|ozols|Balsa|P-A|P-[\d.]+-\d+|SW\d.*|M\d+|P\d+|UK-.*|1L.*)$")


def read_blocks(rel, sheet, layout):
    """Atgriež sarakstu ar blokiem: {raw, date, rows:[(qty, value, note, cell)]}."""
    wb = openpyxl.load_workbook(DATA_ROOT / rel, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    blocks, cur, date = [], None, None
    cols = {"session": dict(name=1, L=2, b=3, t=4, m=5),
            "cut": dict(name=1, m=3, L=4, b=5, t=6),
            "panel": dict(name=0, L=1, b=2, t=3, m=4)}[layout]
    for r_i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        row = list(row) + [None] * 8
        first = row[0]
        if layout == "panel" and _date(first):
            date, cur = _date(first), None
            continue
        if any(isinstance(x, str) and x.strip() == "RH" for x in row[:4]):
            continue                      # gaisa mitruma / temperatūras rinda
        if layout == "panel" and cur is not None and first is None and row[4] is None \
                and isinstance(row[5], (int, float)) and isinstance(row[1], (int, float)):
            # nenosaukta kopsavilkuma rinda (vidējie); masa no tās, ja blokam nav m0
            if not any(x[0] == "m" for x in cur["rows"]):
                cur["rows"].append(("m", float(row[5]), "no kopsavilkuma rindas (mend_D)", f"F{r_i}"))
            cur = None
            continue
        name = row[cols["name"]]
        name = name.strip() if isinstance(name, str) else name
        end_marker = (row[2] if layout == "cut" else row[cols["name"]])
        if isinstance(end_marker, str) and end_marker.strip().lower() in ("vid", "aver"):
            cur = None
            continue
        if isinstance(name, str) and name not in ("No", "L - length") and _NAME_OK.match(name):
            if sheet == "Balsa":
                name = "Balsa"            # lapa veidota no 2.4-E-5 veidnes, nosaukums nav mainīts
            cur = dict(raw=name, date=date, rows=[], src=f"{rel}" + (f" [{sheet}]" if sheet else ""))
            blocks.append(cur)
        elif isinstance(name, str) and name.strip() and layout != "panel":
            cur = None
        if cur is None:
            continue
        for q in ("L", "b", "t", "m"):
            raw_v = row[cols[q]]
            if q == "m" and cur["rows"] and any(x[0] == "m" for x in cur["rows"]):
                continue
            val, note = _num(raw_v)
            if val is None and not note:
                continue
            cell = f"{get_column_letter(cols[q] + 1)}{r_i}"
            cur["rows"].append((q, val, note, cell))
    return blocks


def collect_dimensions():
    recs, seen, checks = [], {}, []
    for rel, sheet, layout in DIM_SOURCES:
        for b in read_blocks(rel, sheet, layout):
            cid, why, chk = naming.canonical_id(b["raw"])
            vals = tuple((q, v) for q, v, _, _ in b["rows"])
            if cid in seen:
                if seen[cid] != vals:
                    checks.append((cid, "Izmēri", f"Vairāki atšķirīgi izmēru bloki; izmantots pirmais. "
                                                  f"Otrs: {b['src']}", "Jāpārbauda"))
                continue
            seen[cid] = vals
            for q, v, note, cell in b["rows"]:
                recs.append(dict(id=cid, qty=q, value=v, note=note, src=b["src"], cell=cell,
                                 raw=b["raw"], date=b["date"]))
    df = pd.DataFrame(recs)
    # novirzes no mediānas
    df["include"] = "jā"
    for (cid, q), g in df[df.qty.isin(["L", "b", "t"])].groupby(["id", "qty"]):
        med = g.value.median()
        mm, frac = TOL[q]
        bad = (g.value - med).abs() > max(mm, frac * med)
        for i in g.index[bad]:
            df.loc[i, "include"] = "nē"
            df.loc[i, "note"] = (df.loc[i, "note"] + "; " if df.loc[i, "note"] else "") + \
                f"novirze no mediānas {med:.2f} ({df.loc[i, 'value'] - med:+.2f} mm)"
    df.loc[df.value.isna(), "include"] = "nē"
    return df, checks


# ----------------------------------------------------------------------------- testu datumi
def collect_tests():
    tests = defaultdict(lambda: defaultdict(set))   # cid -> metode -> {datumi}
    aliases = []                                     # (raw, cid, metode, sesija, avots, iemesls, check)

    def add(raw, method, session, src):
        session = session if isinstance(session, str) else None
        cid, why, chk = naming.canonical_id(raw, session)
        tests[cid][method].add(session or "")
        if cid != raw or chk:
            aliases.append((raw, cid, method, session or "", src, why, chk))

    inv = pd.read_csv(OUTPUT_DIR / "inventory.csv")
    sess = dict(zip(inv.rel_path.str.replace("/", "\\"), inv.session))
    svd = pd.read_csv(OUTPUT_DIR / "svd_mac.csv")
    for _, r in svd.iterrows():
        rel = str(r.file).replace("/", "\\")
        s = sess.get(rel) if "E:" not in str(r.root) else None
        src = ("E:\\Polytec\\Sandwich\\" if "E:" in str(r.root) else "") + rel.rsplit("\\", 1)[0]
        add(str(r.specimen), "Polytec", s if isinstance(s, str) else None, src)
    ins = pd.read_csv(OUTPUT_DIR / "instron_results.csv")
    for _, r in ins[ins.specimen.notna()].iterrows():
        add(str(r.specimen), "Instron", r.session, Path(str(r.source)).name)
    met = pd.read_csv(OUTPUT_DIR / "metrum_EI.csv")
    for _, r in met.iterrows():
        add(Path(str(r.file)).stem, "Metrum", r.session, Path(str(r.file)).parent.name)
    return tests, aliases


# ----------------------------------------------------------------------------- sērijas
def series_for(cid):
    s = naming.parse_canonical(cid)
    if m := re.match(r"^(\d)\.\d-([A-Z]+)\d?-(\d+(?:\.\d+)?)", cid):
        board, loc, core = m.groups()
        if board == "1":
            return f"1.x-{loc}-{core}"
        return f"2.x-{core}"
    if s.family == "L_series":
        return f"1L{s.core_mm:g}"
    if s.family == "UK_L":
        return f"UK-L-{s.core_mm:g}"
    if s.family == "poplar":
        return f"P-{s.core_mm:g}"
    return {"M": "M", "SW": "SW", "P": "P1–P4"}.get(s.family, cid)


SERIES_HINTS = {
    "1.x-FF-10": ("Apses sendvičs", 10, "FF — 3× līmes papīrs (no 'Sendvičpaneļu ... analīze.docx')"),
    "1.x-X-10": ("Apses sendvičs", 10, "X/XX — šķidrā līme (no 'Sendvičpaneļu ... analīze.docx'); Polytec faili 'XX'"),
    "2.x-5": ("Apses sendvičs", 5, "Excel: 'A-5mm', 'At-5mm'; serdes biezums no nosaukuma"),
    "2.x-7.5": ("Apses sendvičs", 7.5, "Excel: 'A-7.5mm', 'At-7.5mm'"),
    "2.x-10": ("Apses sendvičs", 10, "Excel: 'A-10mm', 'At-10mm'; 2.xE-n paraugi (17.–18.02) ar t≈16 mm"),
    "1L10": ("L sērija", 10, "1L10-5 ir panelis (b≈155 mm)"),
    "UK-L-5": ("UK-L sērija", 5, "nav statisko testu; nav masas"),
    "UK-L-7.5": ("UK-L sērija", 7.5, "nav statisko testu; nav masas"),
    "P-5": ("Papeles serde?", 5, "t≈6.0 mm; P-5-5 panelim t=8.5 mm — sk. Pārbaudes"),
    "P-7.5": ("Papeles serde?", 7.5, "t≈8.5 mm; P-7.5-5 panelim t=6.1 mm — sk. Pārbaudes"),
    "M": ("M sērija", None, "M5, M6 — paneļi; M1–M4 sijas (L≈198)"),
    "SW": ("SW sērija", None, "SW2–SW4 paneļi; SW3.x, SW4.x no tiem izgrieztas sijas"),
    "P1–P4": ("P sērija (P1–P4)", None, "P4 panelis (b≈132), P1–P3 sijas (b≈31)"),
    "P-A": ("Excel 'Pt-7mm'", None, "2025. g. torx panelis"),
    "Balsa-B1": ("Balsa (2025)", None, "tikai Polytec, E:\\Polytec\\Sandwich\\balsa 26.06.25"),
    "Ozols": ("Ozols (salīdzinājumam)", None, "viens bloks 354×171×39 mm; Polytec faili ozols-1…6"),
}

CODES = [
    ("E", "2.x-E-… (2025 garās sijas L≈470, no tām 2026 sijas L≈232–237)", ""),
    ("A", "2.x-A-… (2025 torx paneļi b≈98–117, no tiem 22.01 sijas)", ""),
    ("B", "2.4-B-7.5, 2.3-B-3-10", ""),
    ("cipars pēc A/B (A5, B3)", "2.2-A5-5, 2.4-A5-5, 2.3-B3-10 (failos A-5-5, B-3-10)", ""),
    ("X (XX)", "1.x-X-10 — Excel 'X', Polytec faili 'XX'", "šķidrā līme? (no .docx)"),
    ("FF", "1.x-FF-10", "3× līmes papīrs? (no .docx)"),
    ("1. cipars (1.x / 2.x)", "dēlis / paneļu partija", ""),
    ("2. cipars (x.2 / x.3 / x.4)", "plāksne dēļa ietvaros", ""),
    ("L (1L10, UK-L)", "1L10-n, UK-L-5-n, UK-L-7.5-n", ""),
    ("UK", "UK-L-…", ""),
    ("P-5 / P-7.5", "24.03 paraugi", "papele?"),
    ("P1–P4, M1–M6, SW2–SW4", "11.–16.02 paraugi", ""),
    ("Polytec x, xx, xxx…", "faila sufikss", "1., 2., 3. lieces moda (pārbaudīts ar MAC)"),
    ("Polytec v, vv…", "faila sufikss", "1., 2. vērpes moda"),
    ("Polytec h", "faila sufikss", "liece perpendikulārā virzienā (MAC: W1)"),
]


# ----------------------------------------------------------------------------- Excel
FONT = "Arial"
F_AUTO = PatternFill("solid", fgColor="F2F2F2")     # no datiem — nemainīt
F_PROP = PatternFill("solid", fgColor="DDEBF7")     # priekšlikums — pārbaudīt
F_FILL = PatternFill("solid", fgColor="FFF2CC")     # jāaizpilda
F_BAD = PatternFill("solid", fgColor="F8CBAD")      # izslēgts mērījums
F_HEAD = PatternFill("solid", fgColor="D9D9D9")
THIN = Side(style="thin", color="BFBFBF")


def style_sheet(ws, headers, kinds, widths, comments=None):
    """headers: kolonnu nosaukumi; kinds: 'auto' | 'prop' | 'fill' | 'calc' katrai kolonnai."""
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(name=FONT, bold=True, size=10)
        cell.fill = {"fill": F_FILL, "prop": F_PROP}.get(kinds[c - 1], F_HEAD)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.border = Border(bottom=Side(style="medium", color="808080"))
        ws.column_dimensions[get_column_letter(c)].width = widths[c - 1]
        if comments and comments.get(h):
            cell.comment = Comment(comments[h], "reģistrs")
    ws.row_dimensions[1].height = 42
    ws.freeze_panes = "B2"
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            k = kinds[cell.column - 1]
            cell.font = Font(name=FONT, size=10)
            cell.fill = {"auto": F_AUTO, "prop": F_PROP, "fill": F_FILL}.get(k, PatternFill())
            cell.border = Border(bottom=THIN)
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{ws.max_row}"


def build(force=False):
    if OUT.exists() and not force:
        sys.exit(f"{OUT} jau eksistē — tas var saturēt aizpildītus datus. Lietot --force, lai pārrakstītu.")
    dims, checks = collect_dimensions()
    tests, aliases = collect_tests()

    ids = set(dims.id) | set(tests)
    ids = sorted(ids, key=lambda s: (series_for(s), s))

    # paneļa / sijas tips un mātes panelis
    bmed = dims[(dims.qty == "b") & (dims.include == "jā")].groupby("id").value.median()
    def kind(cid):
        if cid in bmed.index:
            return "panelis" if bmed[cid] > 60 else "sija"
        return "sija" if naming.parse_canonical(cid).rep else "panelis"
    def parent(cid):
        m = re.match(r"^(.*)-\d+$", cid) if re.match(r"^\d\.\d-", cid) else re.match(r"^(SW\d)\.\d$", cid)
        if m and m[1] in ids:
            return m[1]
        return ""

    wb = openpyxl.Workbook()
    readme = wb.active
    readme.title = "Lasīt mani"

    # --- Paraugi
    ws = wb.create_sheet("Paraugi")
    H = ["Parauga ID", "Tips", "Mātes panelis", "Sērija", "Dēlis", "Plāksne", "Lokācija",
         "Serde nom., mm", "Atkārt.", "Serdes suga", "Līme", "L, mm", "b, mm", "t, mm", "m, g",
         "ρ, kg/m³", "n (L/b/t/m)", "Polytec", "Instron", "Metrum", "Izmēru avots",
         "Vieta panelī / izgriešanas shēma", "Orientācija (šķiedras, augšpuse)", "Mitrums, %",
         "Testa statuss", "Bojājuma veids", "Piezīmes"]
    K = ["auto", "prop", "prop", "prop", "auto", "auto", "auto", "auto", "auto", "calc", "calc",
         "calc", "calc", "calc", "calc", "calc", "calc", "auto", "auto", "auto", "auto",
         "fill", "fill", "fill", "fill", "fill", "fill"]
    W = [16, 9, 13, 11, 6, 7, 8, 8, 7, 14, 14, 8, 8, 7, 8, 8, 10, 22, 11, 11, 30, 22, 20, 9, 12, 16, 30]
    src_of = dims.groupby("id").src.first()
    N = len(ids) + 1
    ws.append(H)
    for i, cid in enumerate(ids, start=2):
        p = naming.parse_canonical(cid)
        t = tests.get(cid, {})
        row = [cid, kind(cid), parent(cid), series_for(cid), p.board, p.plank,
               ((p.location or "") + (p.extra or "") if p.family == "aspen_sandwich" else ""),
               p.core_mm, p.rep if p.family not in ("SW",) else (p.rep or ""),
               f"=IFERROR(INDEX('Sērijas'!$C$2:$C$60,MATCH($D{i},'Sērijas'!$A$2:$A$60,0))&\"\",\"\")",
               f"=IFERROR(INDEX('Sērijas'!$I$2:$I$60,MATCH($D{i},'Sērijas'!$A$2:$A$60,0))&\"\",\"\")"]
        for q in ("L", "b", "t", "m"):
            row.append(f"=IFERROR(AVERAGEIFS('Izmēri'!$C$2:$C$3000,'Izmēri'!$A$2:$A$3000,$A{i},"
                       f"'Izmēri'!$B$2:$B$3000,\"{q}\",'Izmēri'!$D$2:$D$3000,\"jā\"),\"\")")
        row.append(f"=IF(COUNT(L{i}:O{i})=4,O{i}/(L{i}*M{i}*N{i})*10^6,\"\")")
        row.append("=" + "&\"/\"&".join(
            f"COUNTIFS('Izmēri'!$A$2:$A$3000,$A{i},'Izmēri'!$B$2:$B$3000,\"{q}\",'Izmēri'!$D$2:$D$3000,\"jā\")"
            for q in ("L", "b", "t", "m")))
        for meth in ("Polytec", "Instron", "Metrum"):
            ds = sorted(d for d in t.get(meth, set()) if d)
            row.append("; ".join(ds) if ds else ("jā (datums?)" if meth in t else ""))
        row.append(src_of.get(cid, ""))
        row += [""] * 6
        ws.append(row)
    # Polytec datumi 2025. g. paneļiem no "Sandwich data all.xlsx"
    pdates = dims.dropna(subset=["date"]).groupby("id").date.first()
    for r in range(2, N + 1):
        cid = ws.cell(r, 1).value
        c = ws.cell(r, 18)
        if c.value == "jā (datums?)" and cid in pdates.index:
            c.value = f"{pdates[cid]:%Y-%m-%d} (Excel)"
    style_sheet(ws, H, K, W, comments={
        "Tips": "panelis: b > 60 mm; sija: šaurs paraugs. Pārbaudīt.",
        "Mātes panelis": "Panelis, no kura sija izgriezta (pēc nosaukuma un garuma). Aizpildīt, ja zināms.",
        "Sērija": "Materiāla uzbūves grupa; definīcija lapā 'Sērijas'. Var mainīt.",
        "ρ, kg/m³": "m / (L·b·t) · 10⁶ — tikai, ja zināmi visi četri lielumi.",
        "n (L/b/t/m)": "Iekļauto mērījumu skaits lapā 'Izmēri'.",
        "Polytec": "Sesiju datumi no mapju nosaukumiem; '(Excel)' — no 'Sandwich data all.xlsx'.",
        "Testa statuss": "derīgs / daļēji derīgs / nederīgs / netestēts",
    })
    for r in range(2, N + 1):
        for c in (12, 13, 14, 15):
            ws.cell(r, c).number_format = "0.00"
        ws.cell(r, 16).number_format = "0"
        ws.cell(r, 8).number_format = "0.0"
    dv = DataValidation(type="list", formula1='"sija,panelis"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"B2:B{N}")
    dv2 = DataValidation(type="list", formula1='"derīgs,daļēji derīgs,nederīgs,netestēts"', allow_blank=True)
    ws.add_data_validation(dv2); dv2.add(f"Y2:Y{N}")
    dv3 = DataValidation(type="list", formula1=f"='Sērijas'!$A$2:$A$60", allow_blank=True)
    ws.add_data_validation(dv3); dv3.add(f"D2:D{N}")

    # --- Sērijas
    ss = wb.create_sheet("Sērijas")
    series = sorted({series_for(c) for c in ids}, key=lambda s: list(SERIES_HINTS).index(s)
                    if s in SERIES_HINTS else 99)
    HS = ["Sērija", "Paraugu skaits", "Serdes suga", "Serdes biezums nom., mm",
          "Serdes šķiedru virziens", "Segums: materiāls", "Seguma biezums, mm",
          "Uzbūve (slāņi no augšas)", "Līme", "Līmes daudzums, g/m²", "Presēšana (p, T, laiks)",
          "Izgatavošanas datums", "Izgatavotājs / avots", "Apraksts", "Grupa (pagaidu)",
          "Ko liecina dati", "vid. ρ sijām, kg/m³", "vid. t, mm"]
    KS = ["auto", "calc", "fill", "prop", "fill", "fill", "fill", "fill", "fill", "fill", "fill",
          "fill", "fill", "fill", "prop", "auto", "calc", "calc"]
    WS = [12, 9, 16, 11, 14, 16, 10, 24, 18, 10, 18, 12, 16, 30, 18, 46, 10, 8]
    ss.append(HS)
    for i, s in enumerate(series, start=2):
        grp, core, hint = SERIES_HINTS.get(s, ("", None, ""))
        ss.append([s, f"=COUNTIF(Paraugi!$D$2:$D${N},A{i})", "", core, "", "", "", "", "", "", "",
                   "", "", "", grp, hint,
                   f"=IFERROR(AVERAGEIFS(Paraugi!$P$2:$P${N},Paraugi!$D$2:$D${N},A{i},Paraugi!$B$2:$B${N},\"sija\"),\"\")",
                   f"=IFERROR(AVERAGEIFS(Paraugi!$N$2:$N${N},Paraugi!$D$2:$D${N},A{i}),\"\")"])
    style_sheet(ss, HS, KS, WS, comments={
        "Grupa (pagaidu)": "Pagaidu nosaukums atskaitei — aizstāt ar īsto.",
        "Ko liecina dati": "Atrastais failos; nav apstiprināts.",
    })
    for r in range(2, ss.max_row + 1):
        ss.cell(r, 17).number_format = "0"
        ss.cell(r, 18).number_format = "0.00"
        for c in range(1, 19):
            ss.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")

    # --- Izmēri (garais formāts)
    wi = wb.create_sheet("Izmēri")
    HI = ["Parauga ID", "Lielums", "Vērtība", "Iekļaut", "Piezīme", "Avota fails", "Šūna",
          "Nosaukums failā"]
    wi.append(HI)
    rows = dims.sort_values(["id", "qty"], key=lambda c: c.map({"L": 0, "b": 1, "t": 2, "m": 3})
                            if c.name == "qty" else c, kind="stable")
    for r in rows.itertuples():
        wi.append([r.id, r.qty, r.value, r.include, r.note, r.src, r.cell, r.raw])
    # trūkstošie lielumi -> tukšas rindas aizpildīšanai
    have = set(zip(dims[dims.include == "jā"].id, dims[dims.include == "jā"].qty))
    n_missing = 0
    for cid in ids:
        for q in ("L", "b", "t", "m"):
            if (cid, q) not in have:
                wi.append([cid, q, None, "jā", "JĀIEVADA — nav datu", "", "", ""])
                n_missing += 1
    KI = ["auto", "auto", "auto", "prop", "auto", "auto", "auto", "auto"]
    style_sheet(wi, HI, KI, [16, 8, 9, 8, 46, 44, 7, 16], comments={
        "Iekļaut": "jā/nē — vai mērījums tiek iekļauts vidējā vērtībā lapā 'Paraugi'.",
        "Lielums": "L, b, t — mm; m — masa g (pirms testa).",
    })
    for r in range(2, wi.max_row + 1):
        wi.cell(r, 3).number_format = "0.00"
        if wi.cell(r, 4).value == "nē":
            for c in range(1, 9):
                wi.cell(r, c).fill = F_BAD
        if wi.cell(r, 5).value == "JĀIEVADA — nav datu":
            for c in (3, 5):
                wi.cell(r, c).fill = F_FILL
    dv4 = DataValidation(type="list", formula1='"jā,nē"', allow_blank=False)
    wi.add_data_validation(dv4); dv4.add(f"D2:D{wi.max_row + 500}")
    dv5 = DataValidation(type="list", formula1='"L,b,t,m"', allow_blank=False)
    wi.add_data_validation(dv5); dv5.add(f"B2:B{wi.max_row + 500}")

    # --- Aizstājvārdi
    wa = wb.create_sheet("Aizstājvārdi")
    HA = ["Nosaukums failā", "Parauga ID", "Metode", "Sesija", "Avots", "Iemesls",
          "Statuss", "Apstiprināts / labots ID"]
    wa.append(HA)
    al = pd.DataFrame(aliases, columns=["raw", "cid", "m", "s", "src", "why", "chk"])
    al = al.groupby(["raw", "cid", "m", "s"], as_index=False).agg(
        src=("src", "first"), why=("why", "first"), chk=("chk", "max"))
    # izmēru failu nosaukumi
    dn = dims[dims.raw != dims.id].groupby(["raw", "id"], as_index=False).src.first()
    for r in dn.itertuples():
        why = naming.canonical_id(r.raw)[1]
        al.loc[len(al)] = [r.raw, r.id, "Izmēri", "", r.src, why, False]
    al = al.sort_values(["cid", "m", "raw"])
    for r in al.itertuples():
        wa.append([r.raw, r.cid, r.m, r.s, r.src, r.why, "jāpārbauda" if r.chk else "automātiski", ""])
    style_sheet(wa, HA, ["auto", "prop", "auto", "auto", "auto", "auto", "auto", "fill"],
                [20, 16, 9, 11, 36, 52, 12, 18], comments={
                    "Apstiprināts / labots ID": "Atstāt tukšu, ja ID pareizs; ierakstīt pareizo ID, ja nē.",
                })
    for r in range(2, wa.max_row + 1):
        if wa.cell(r, 7).value == "jāpārbauda":
            wa.cell(r, 7).fill = F_BAD

    # --- Pārbaudes
    wc = wb.create_sheet("Pārbaudes")
    wc.append(["Paraugs", "Joma", "Apraksts", "Statuss", "Lēmums / labojums"])
    bad = dims[dims.include == "nē"]
    items = [(r.id, "Izmēri", f"{r.qty} = {r.value if pd.notna(r.value) else '—'}: {r.note} "
                              f"({r.src}, {r.cell})", "Jāpārbauda") for r in bad.itertuples()]
    items += checks
    for r in al[al.chk].itertuples():
        items.append((r.cid, "Nosaukums", f"'{r.raw}' ({r.m}, {r.s}) → {r.cid}: {r.why}", "Jāpārbauda"))
    tmed = dims[(dims.qty == "t") & (dims.include == "jā")].groupby("id").value.median()
    items += [
        ("P-7.5-5 / P-5-5", "Izmēri",
         f"P-7.5-5 t = {tmed.get('P-7.5-5', float('nan')):.2f} mm (kā P-5 sijām), P-5-5 t = "
         f"{tmed.get('P-5-5', float('nan')):.2f} mm (kā P-7.5 sijām) — paneļu nosaukumi samainīti?", "Jāpārbauda"),
        ("1.4-FF-10, 1.4-X-10", "Masa", "Masa failā '506++' / '500++' — virs svaru diapazona? Ievadīt, ja zināma.",
         "Jāievada"),
    ]
    nomass = [c for c in ids if (c, "m") not in have]
    items.append((", ".join(nomass), "Masa", f"Nav masas {len(nomass)} paraugiem — blīvumu nevar aprēķināt.",
                  "Jāievada"))
    for it in items:
        wc.append(list(it) + [""])
    style_sheet(wc, ["Paraugs", "Joma", "Apraksts", "Statuss", "Lēmums / labojums"],
                ["auto", "auto", "auto", "auto", "fill"], [22, 10, 100, 11, 30])
    for r in range(2, wc.max_row + 1):
        wc.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")

    # --- Kodi
    wk = wb.create_sheet("Kodi")
    wk.append(["Kods nosaukumā", "Kur lietots", "Pieņēmums no datiem", "Nozīme (apstiprināt / aizpildīt)"])
    for c in CODES:
        wk.append([c[0], c[1], c[2], ""])
    style_sheet(wk, ["Kods nosaukumā", "Kur lietots", "Pieņēmums no datiem", "Nozīme (apstiprināt / aizpildīt)"],
                ["auto", "auto", "prop", "fill"], [26, 56, 40, 40])

    # --- Lasīt mani
    rd = readme
    rd.column_dimensions["A"].width = 26
    rd.column_dimensions["B"].width = 100
    lines = [
        ("Paraugu reģistrs — sendvičpaneļu testi 2025–2026", None),
        (f"Izveidots {dt.date.today():%Y-%m-%d} ar scripts/05_registry.py no OneDrive datiem un "
         f"apstrādes rezultātiem. Avota faili nav mainīti.", None),
        ("", None),
        ("Krāsas", None),
        ("pelēks", "No datiem vai formula — nemainīt (formulas pārrēķinās pašas).", F_AUTO),
        ("zils", "Mans priekšlikums no nosaukumiem un failiem — pārbaudīt un labot, ja nepareizi.", F_PROP),
        ("dzeltens", "Jāaizpilda jums.", F_FILL),
        ("sarkanīgs", "Izslēgts mērījums vai neskaidrs nosaukums — sk. lapu 'Pārbaudes'.", F_BAD),
        ("", None),
        ("Lapas", None),
        ("Sērijas", "Materiāla apraksts vienai sērijai: serde, segums, līme, izgatavošana. Šeit aizpildīt "
                    "galveno — tas parādās arī lapā 'Paraugi'.", None),
        ("Paraugi", f"{len(ids)} paraugi (sijas un paneļi), viena rinda katram. L, b, t, m ir vidējie no "
                    "lapas 'Izmēri'; ρ = m/(L·b·t). Datumi rāda, ar kurām metodēm paraugs testēts.", None),
        ("Izmēri", "Katrs atsevišķais mērījums no izmēru failiem. 'Iekļaut' = nē izslēdz vērtību no vidējā. "
                   f"Dzeltenās rindas ({n_missing}) — trūkstošie lielumi; ierakstiet vērtību kolonnā 'Vērtība'. "
                   "Papildu mērījumus var pievienot jaunās rindās.", None),
        ("Aizstājvārdi", "Visi nosaukumi, kas failos atšķiras no Parauga ID. Apstrādes kods tos lietos, "
                         "lai sasaistītu Polytec, Instron un Metrum datus.", None),
        ("Pārbaudes", "Aizdomīgi izmēri, neskaidri nosaukumi un trūkstoši dati — vajag jūsu lēmumu.", None),
        ("Kodi", "Ko nozīmē burti un cipari nosaukumos (E, A, B, X, FF …).", None),
        ("", None),
        ("Parauga ID forma", "<dēlis>.<plāksne>-<lokācija>[<papildu cipars>]-<serde, mm>[-<atkārtojums>], "
                             "piem. 2.2-E-5-1, 2.3-B3-10-2, 2.2-A5-5-1 (failos 2.3.B-3-10-2, 2.2-A-5-5-1). Panelim nav atkārtojuma (2.2-E-5); no tā izgrieztās "
                             "sijas ir 2.2-E-5-1, 2.2-E-5-2. Citas sērijas paliek kā failos (1L10-1, P-5-1, SW3.1).",
         None),
        ("", None),
        ("Piemērs (Sērijas)", "Serdes suga: Apse | Serdes biezums: 5 | Šķiedru virziens: gareniski | Segums: "
                              "bērza finieris | Seguma biezums: 3 | Uzbūve: finieris / līme / apse / līme / finieris "
                              "| Līme: PVA | 180 g/m² | 0.8 MPa, 20 °C, 2 h | 2025-08 | RTU", None),
        ("Piemērs (Paraugi)", "Vieta panelī: 2. josla no malas | Orientācija: šķiedras gar L | Mitrums: 9.5 | "
                              "Statuss: derīgs | Bojājums: seguma plīsums spiedes pusē", None),
    ]
    for i, (a, b, *f) in enumerate(lines, start=1):
        ca, cb = rd.cell(i, 1, a), rd.cell(i, 2, b)
        ca.font = Font(name=FONT, size=14 if i == 1 else 10, bold=(i == 1 or b is None or a in
                                                                    ("Krāsas", "Lapas")))
        cb.font = Font(name=FONT, size=10)
        cb.alignment = Alignment(wrap_text=True, vertical="top")
        if f and f[0]:
            ca.fill = f[0]
    rd.merge_cells("A2:B2")

    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print(f"{OUT}: {len(ids)} paraugi, {len(series)} sērijas, {len(dims)} mērījumi "
          f"({(dims.include == 'nē').sum()} izslēgti), {n_missing} trūkstoši, {len(al)} aizstājvārdi, "
          f"{len(items)} pārbaudes")


if __name__ == "__main__":
    build(force="--force" in sys.argv)
