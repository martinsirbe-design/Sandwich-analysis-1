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

# Iepriekšējais rezultātu apkopojums (K. maģistra darbs): apraksts .docx un skaitļi .xlsx
KAT_DIR = Path.home() / "Documents" / "RTU" / "Bakalaura darbi 2026" / "Katrīna MA"
KAT_XLSX = KAT_DIR / "Rezultātu grafiki.xlsx"
KAT_DOCX = "Sendvičpaneļu eksperimentālo datu rezultāti un analīze.docx"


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


# ----------------------------------------------------------------------------- iepriekšējie rezultāti
RES_FIELDS = ["rho", "ED", "ED6874", "GD", "etaf", "etat", "EDIC", "ES", "Rm"]


def collect_katrina(instron_mor):
    """Rezultāti no 'Rezultātu grafiki.xlsx'.

    Lapa1 kopsavilkums (1. grupa A3:J10, 2. grupa M3:X14) ir korelāciju un attēlu pamatā — tas ir primārais
    paneļu avots. Lapa2 67.–122. rinda dod sijas (E_DIC, E_S, R_m) un paneļus, kuru nav Lapa1.
    Sijas nosaukumu pārbauda pēc R_m pret Instron izejas failu; ja R_m sakrīt ar cita parauga failu,
    rinda tiek piesaistīta tam (ar piezīmi). Atgriež (rindas, pārbaudes).
    """
    if not KAT_XLSX.exists():
        print(f"[brīdinājums] nav {KAT_XLSX} — lapa 'Rezultāti' būs tukša")
        return [], []
    wb = openpyxl.load_workbook(KAT_XLSX, data_only=True)
    l1, l2 = wb["Lapa1"], wb["Lapa2"]
    v = lambda ws, ref: (ws[ref].value if isinstance(ws[ref].value, (int, float)) else None)  # noqa: E731
    rows, checks, seen = [], [], set()

    def add(raw, kind, group, src, note="", **vals):
        cid = naming.canonical_id(raw)[0]
        rows.append(dict(id=cid, raw=raw, kind=kind, group=group, src=src, note=note,
                         **{f: vals.get(f) for f in RES_FIELDS}))
        seen.add(cid)

    for r in range(3, 11):   # 1. grupa: lieces paraugi (E)
        add(l1[f"A{r}"].value, "mātes paraugs (sijām vid.)", "1 — liece (C–F)", f"Lapa1!A{r}:J{r}",
            rho=v(l1, f"D{r}"), ED=v(l1, f"E{r}"), ED6874=v(l1, f"F{r}"), EDIC=v(l1, f"G{r}"),
            ES=v(l1, f"H{r}"), Rm=v(l1, f"I{r}"), etaf=v(l1, f"J{r}"))
    for r in range(3, 15):   # 2. grupa: vērpes paneļi (A, B) + salīdzinājums
        add(l1[f"M{r}"].value, "mātes paraugs (sijām vid.)", "2 — vērpe (A, B)", f"Lapa1!M{r}:X{r}",
            rho=v(l1, f"P{r}"), ED=v(l1, f"Q{r}"), ED6874=v(l1, f"R{r}"), EDIC=v(l1, f"S{r}"),
            ES=v(l1, f"T{r}"), Rm=v(l1, f"U{r}"), GD=v(l1, f"V{r}"), etaf=v(l1, f"W{r}"), etat=v(l1, f"X{r}"))

    # η un ρ/E_D papildu paneļiem (Lapa2 palīgtabulas)
    rhoE = {l2[f"AC{r}"].value: (v(l2, f"AD{r}"), v(l2, f"AE{r}")) for r in range(3, 14) if l2[f"AC{r}"].value}
    etaf = {l2[f"AC{r}"].value: (v(l2, f"AE{r}"), f"Lapa2!AE{r}") for r in range(46, 76) if l2[f"AC{r}"].value}
    etat = {l2[f"AC{r}"].value: (v(l2, f"AE{r}"), f"Lapa2!AE{r}") for r in range(77, 93) if l2[f"AC{r}"].value}

    for r in range(67, 123):
        raw = l2[f"E{r}"].value
        if not raw or not isinstance(raw, str):
            continue
        cid = naming.canonical_id(raw)[0]
        if v(l2, f"K{r}") is not None:          # panelis ar Polytec rezultātiem
            if cid not in seen:
                add(raw, "panelis", "—", f"Lapa2!E{r}:O{r}", rho=v(l2, f"J{r}"), ED=v(l2, f"K{r}"),
                    ED6874=v(l2, f"L{r}"), GD=v(l2, f"M{r}"), etaf=v(l2, f"N{r}"), etat=v(l2, f"O{r}"))
            continue
        if v(l2, f"U{r}") is None and v(l2, f"S{r}") is None:
            continue
        rm, note = v(l2, f"U{r}"), ""
        mor = instron_mor.get(cid)
        if rm is not None and mor is not None and abs(rm - mor) > 0.05:
            other = [c for c, x in instron_mor.items() if abs(x - rm) < 0.006 and c != cid]
            if len(other) == 1:
                note = (f"Katrīnas tabulā nosaukts '{raw}', bet R_m = {rm:.2f} sakrīt ar Instron failu "
                        f"{other[0]} (savam paraugam Instron R_m = {mor:.2f}) — piesaistīts {other[0]}")
                checks.append((f"{cid} ↔ {other[0]}", "Rezultāti",
                               f"'{KAT_XLSX.name}' Lapa2 E{r}: {note}. Kopsavilkuma tabula (Lapa1, korelācijas, "
                               f"attēli) ir pareiza; samainītas tikai detalizētās rindas un to paneļa vidējie "
                               f"Lapa2 S–U kolonnās.", "Jāpārbauda"))
                cid = other[0]
        rows.append(dict(id=cid, raw=raw, kind="sija", group="sija", src=f"Lapa2!E{r};J{r};S{r}:U{r}",
                         note=note, rho=v(l2, f"J{r}"), ED=None, ED6874=None, GD=None, etaf=None, etat=None,
                         EDIC=v(l2, f"S{r}"), ES=v(l2, f"T{r}"), Rm=rm))
        seen.add(cid)

    for name, (rho, ed) in rhoE.items():
        cid = naming.canonical_id(name)[0]
        if cid not in seen:
            add(name, "panelis", "1 — liece (C–F)", "Lapa2!AC3:AE13", rho=rho, ED=ed)
    by = {r["id"]: r for r in rows}
    for d, f in ((etaf, "etaf"), (etat, "etat")):
        for name, (x, src) in d.items():
            r = by.get(naming.canonical_id(name)[0])
            if r is not None and r[f] is None and x is not None:
                r[f] = x
                r["src"] += f"; {src}"
    return rows, checks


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
    return {"M": "M", "SW": "SW", "P": "P-A"}.get(s.family, cid)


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
    "SW": ("Balsas serde?", 6, "SW2–SW4 paneļi; SW3.x, SW4.x no tiem izgrieztas sijas. Katrīnas tabulā SW3.x, "
                               "SW4.x ir zem 'Bt-7mm' (balsa); ρ≈410 un t≈11.8 kā Balsa-B1 — apstiprināt"),
    "P-A": ("Papeles serde", 7, "Excel 'Pt-7mm'. 2025. g. torx panelis b=228; no tā izgrieztas P1–P3 (b≈31) "
                                "un P4 (b≈132): 3·31+132+zāģējumi ≈ 228"),
    "Balsa-B1": ("Balsas serde", 6, "Excel 'Bt-7mm'; t=12.1 → serde ≈6 mm, ja segums ≈3 mm. Polytec "
                                    "E:\\Polytec\\Sandwich\\balsa 26.06.25"),
    "Ozols": ("Ozols (salīdzinājumam)", None, "viens bloks 354×171×39 mm; Polytec faili ozols-1…6"),
}

# Materiālu apraksts no Katrīnas .docx (nodaļa "Metodika"). Atslēgas = Sērijas lapas kolonnas.
_ASPEN = {
    "Serdes suga": "Hibrīdapse",
    "Serdes šķiedru virziens": "parauga biezuma (t) virzienā; kubiņi 40×40 mm",
    "Segums: materiāls": "Latvijas bērza saplāksnis, 2 šķērsslāņi (0°, 90°)",
    "Uzbūve (slāņi no augšas)": "0° (gar L, ārējais) / 90° / līme / serde / līme / 90° / 0°",
    "Līme": "fenola līmes piesūcināts papīrs",
    "Presēšana (p, T, laiks)": "135 °C, 20 bar, 8.5 min",
    "Izgatavotājs / avots": "Latvijas Finiera eksperimentālā rūpnīca, termoprese",
    "Apraksts": "1. grupa: C–F lieces sijas (L ≥ 20t, b ≈ 40 mm); 2. grupa: A, B paneļi (b:L ≈ 2:3, vērpe)",
}
SERIES_MATERIAL = {
    "2.x-5": {**_ASPEN, "Presēšana (p, T, laiks)": "135 °C, 19 bar, 7 min"},
    "2.x-7.5": _ASPEN,
    "2.x-10": _ASPEN,
    "1.x-FF-10": {**_ASPEN, "Līme": "fenola līmes papīrs, 3 kārtas (FF)",
                  "Apraksts": "līmes daudzuma ietekme: vairāk līmes slāņu"},
    "1.x-X-10": {**_ASPEN, "Līme": "šķidrā līme (X)", "Apraksts": "līmes veida ietekme: šķidrā līme"},
    "P-A": {"Serdes suga": "Ātraudzīgā papele",
            "Apraksts": "salīdzinājumam; konstrukcija kā apses sērijām? Serde 6 vai 7 mm — sk. Pārbaudes"},
    "Balsa-B1": {"Serdes suga": "Balsa",
                 "Apraksts": "salīdzinājumam; konstrukcija kā apses sērijām? Serde 6 vai 7 mm — sk. Pārbaudes"},
    "SW": {"Serdes suga": "Balsa",
           "Apraksts": "Katrīnas 'Balsa' R_m un E_S = SW3.1–SW4.3 vidējie → balsas sendviča sijas"},
}
MAT_SRC = f"Katrīna, '{KAT_DOCX}', nodaļa 'Metodika'"

CODES = [
    ("E", "2.x-E-… (2025 garās sijas L≈470, no tām 2026 sijas L≈232–237)",
     "Apraksts: lokācija nesazāģētajā panelī (1. att.). C, D, E, F — lieces paraugi, L ≥ 20t, b ≈ 40 mm "
     "(viens serdes kubiņš) — 1. grupa"),
    ("A", "2.x-A-… (2025 torx paneļi b≈98–117, no tiem 22.01 sijas)",
     "Apraksts: A, B — paneļi ar b:L ≈ 2:3 vērpes formas ierosināšanai — 2. grupa"),
    ("B", "2.4-B-7.5, 2.3-B3-10", "Apraksts: kā A (2. grupa, vērpe)"),
    ("C, D, F", "failos nav atrasti", "Apraksts: lieces paraugi kā E (1. grupa)"),
    ("cipars pēc A/B (A5, B3)", "2.2-A5-5, 2.4-A5-5, 2.3-B3-10 (failos A-5-5, B-3-10)",
     "aprakstā nav minēts — paneļa daļa / atkārtojums?"),
    ("X (XX)", "1.x-X-10 — Excel 'X', Polytec faili 'XX'", "Apraksts: šķidrā līme (nevis līmes papīrs)"),
    ("FF", "1.x-FF-10", "Apraksts: 3 kārtas fenola līmes piesūcināta papīra"),
    ("1. cipars (1.x / 2.x)", "dēlis / paneļu partija", "Apraksts: dēļa Nr. baļķī, no kura izgatavota serde"),
    ("2. cipars (x.2 / x.3 / x.4)", "plāksne dēļa ietvaros", "Apraksts: parauga (paneļa) Nr."),
    ("pēdējais skaitlis (5, 7.5, 10)", "2.x-E-5, 2.x-A-7.5 …", "Apraksts: serdes biezums, mm"),
    ("At-/Pt-/Bt-/FFt-/Xt- …mm", "Katrīnas 'Rezultātu grafiki.xlsx'", "apses torx, papele, balsa, FF, X + serde"),
    ("L (1L10, UK-L)", "1L10-n, UK-L-5-n, UK-L-7.5-n", ""),
    ("UK", "UK-L-…", ""),
    ("P-5 / P-7.5", "24.03 paraugi", "papele?"),
    ("P1–P4", "11.–16.02 paraugi", "izgriezti no P-A (papeles serde, 'Pt-7mm')"),
    ("SW2–SW4", "11.–16.02 paraugi", "balsas serde (Katrīnas 'Balsa' rezultāti = SW3.x, SW4.x vidējie)"),
    ("M1–M6", "11.–16.02 paraugi", ""),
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
    if OUT.exists():     # reģistrā ir lietotāja dati — vienmēr saglabā kopiju
        bak = OUT.with_name(f"{OUT.stem}_{dt.datetime.now():%Y%m%d_%H%M%S}.bak.xlsx")
        bak.write_bytes(OUT.read_bytes())
        print(f"[brīdinājums] esošais reģistrs saglabāts kā {bak.name}")
    dims, checks = collect_dimensions()
    tests, aliases = collect_tests()
    ins = pd.read_csv(OUTPUT_DIR / "instron_results.csv")
    ins["cid"] = [naming.canonical_id(x)[0] for x in ins.specimen_id.astype(str)]
    instron_mor = ins.groupby("cid").MOR_MPa.first().to_dict()
    kat, kat_checks = collect_katrina(instron_mor)

    ids = set(dims.id) | set(tests) | {r["id"] for r in kat}
    ids = sorted(ids, key=lambda s: (series_for(s), s))

    # paneļa / sijas tips un mātes panelis
    bmed = dims[(dims.qty == "b") & (dims.include == "jā")].groupby("id").value.median()
    def kind(cid):
        if cid in bmed.index:
            return "panelis" if bmed[cid] > 60 else "sija"
        return "sija" if naming.parse_canonical(cid).rep else "panelis"
    def parent(cid):
        if re.fullmatch(r"P[1-4]", cid):
            return "P-A"
        m = re.match(r"^(.*)-\d+$", cid) if re.match(r"^\d\.\d-", cid) else re.match(r"^(SW\d)\.\d$", cid)
        if m and m[1] in ids:
            return m[1]
        return ""

    wb = openpyxl.Workbook()
    readme = wb.active
    readme.title = "Lasīt mani"

    # --- Paraugi
    ws = wb.create_sheet("Paraugi")
    H = ["Parauga ID", "Tips", "Mātes panelis", "Sērija", "Dēlis", "Paneļa Nr.", "Lokācija",
         "Serde nom., mm", "Atkārt.", "Serdes suga", "Līme", "L, mm", "b, mm", "t, mm", "m, g",
         "ρ, kg/m³", "n (L/b/t/m)", "Polytec", "Instron", "Metrum", "Izmēru avots",
         "E_DIC, GPa", "E_S, GPa", "R_m, MPa", "η_f1", "η_t1",
         "Vieta panelī / izgriešanas shēma", "Orientācija (šķiedras, augšpuse)", "Mitrums, %",
         "Testa statuss", "Bojājuma veids", "Piezīmes"]
    K = ["auto", "prop", "prop", "prop", "auto", "auto", "auto", "auto", "auto", "calc", "calc",
         "calc", "calc", "calc", "calc", "calc", "calc", "auto", "auto", "auto", "auto",
         "calc", "calc", "calc", "calc", "calc",
         "fill", "fill", "fill", "fill", "fill", "fill"]
    W = [16, 9, 13, 11, 6, 7, 8, 8, 7, 14, 14, 8, 8, 7, 8, 8, 10, 22, 11, 11, 30, 8, 8, 8, 8, 8,
         22, 20, 9, 12, 16, 30]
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
        for col in ("N", "O", "P", "L", "M"):   # E_DIC, E_S, R_m, η_f1, η_t1 no lapas 'Rezultāti'
            row.append(f"=IFERROR(1/(1/INDEX('Rezultāti'!${col}$2:${col}$400,MATCH($A{i},'Rezultāti'!$A$2:$A$400,0))),\"\")")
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
        "E_DIC, GPa": "No lapas 'Rezultāti' (Katrīnas apkopojums). Panelim — vidējais no sijām.",
        "R_m, MPa": "No lapas 'Rezultāti'. Panelim — vidējais no sijām.",
        "η_f1": "1. lieces modas slāpēšana (Polytec), no lapas 'Rezultāti'.",
        "η_t1": "1. vērpes modas slāpēšana (Polytec), no lapas 'Rezultāti'.",
    })
    for r in range(2, N + 1):
        for c in (12, 13, 14, 15):
            ws.cell(r, c).number_format = "0.00"
        ws.cell(r, 16).number_format = "0"
        ws.cell(r, 8).number_format = "0.0"
        for c in (22, 23, 24):
            ws.cell(r, c).number_format = "0.00"
        for c in (25, 26):
            ws.cell(r, c).number_format = "0.0000"
    dv = DataValidation(type="list", formula1='"sija,panelis"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"B2:B{N}")
    dv2 = DataValidation(type="list", formula1='"derīgs,daļēji derīgs,nederīgs,netestēts"', allow_blank=True)
    ws.add_data_validation(dv2); dv2.add(f"AD2:AD{N}")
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
        mat = SERIES_MATERIAL.get(s, {})
        mrow = [mat.get(h, "") for h in HS[2:14]]
        mrow[1] = core
        if s in ("2.x-5", "2.x-7.5", "2.x-10", "1.x-FF-10", "1.x-X-10", "P-A", "Balsa-B1", "SW"):
            mrow[4] = f"=IFERROR(ROUND((R{i}-D{i})/2,2),\"\")"
        ss.append([s, f"=COUNTIF(Paraugi!$D$2:$D${N},A{i})"] + mrow + [grp, hint,
                   f"=IFERROR(AVERAGEIFS(Paraugi!$P$2:$P${N},Paraugi!$D$2:$D${N},A{i},Paraugi!$B$2:$B${N},\"sija\"),\"\")",
                   f"=IFERROR(AVERAGEIFS(Paraugi!$N$2:$N${N},Paraugi!$D$2:$D${N},A{i}),\"\")"])
    style_sheet(ss, HS, KS, WS, comments={
        "Grupa (pagaidu)": "Pagaidu nosaukums atskaitei — aizstāt ar īsto.",
        "Ko liecina dati": "Atrastais failos; nav apstiprināts.",
        "Seguma biezums, mm": "Aprēķins: (vid. t − serde)/2 — novērtējums, ja nav zināms nominālais.",
        "Serdes suga": f"Zilās šūnas aizpildītas no apraksta: {MAT_SRC}. Pārbaudīt.",
    })
    for r in range(2, ss.max_row + 1):    # aprakstā dotās vērtības — zilas (priekšlikums)
        for c in range(3, 15):
            if ss.cell(r, c).value not in (None, ""):
                ss.cell(r, c).fill = F_PROP
    for r in range(2, ss.max_row + 1):
        ss.cell(r, 17).number_format = "0"
        ss.cell(r, 18).number_format = "0.00"
        for c in range(1, 19):
            ss.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")

    # --- Rezultāti (Katrīnas apkopojums)
    wr = wb.create_sheet("Rezultāti")
    HR = ["Parauga ID", "Nosaukums failā", "Tips", "Mātes panelis", "Grupa", "ρ (Katrīna), kg/m³",
          "ρ reģistrā, kg/m³", "Δρ, %", "E_D (E1876)*, GPa", "E_D (D6874)*, GPa", "G_D (E1876)*, GPa",
          "η_f1", "η_t1", "E_DIC, GPa", "E_S, GPa", "R_m, MPa", "R_m Instron izejas fails, MPa",
          "ΔR_m, MPa", "Avots (Rezultātu grafiki.xlsx)", "Piezīme"]
    wr.append(HR)
    children = defaultdict(list)
    for c in ids:
        if parent(c):
            children[parent(c)].append(c)
    order = {"sija": 1}
    for i, r in enumerate(sorted(kat, key=lambda r: (series_for(r["id"]), parent(r["id"]) or r["id"], order.get(r["kind"], 0), r["id"])),
                          start=2):
        cid = r["id"]
        if r["kind"] == "sija":
            q, qn = instron_mor.get(cid), ""
        else:
            ch = [instron_mor[c] for c in children.get(cid, []) if c in instron_mor]
            q = round(sum(ch) / len(ch), 3) if ch else None
            qn = f"Instron: vid. no {len(ch)} sijām" if ch else ""
        note = "; ".join(x for x in (r["note"], qn) if x)
        wr.append([cid, r["raw"], r["kind"],
                   f"=IFERROR(INDEX(Paraugi!$C$2:$C${N},MATCH($A{i},Paraugi!$A$2:$A${N},0))&\"\",\"\")",
                   r["group"], r["rho"],
                   f"=IFERROR(1/(1/INDEX(Paraugi!$P$2:$P${N},MATCH($A{i},Paraugi!$A$2:$A${N},0))),\"\")",
                   f"=IF(AND(ISNUMBER(F{i}),ISNUMBER(G{i})),(F{i}-G{i})/G{i}*100,\"\")",
                   r["ED"], r["ED6874"], r["GD"], r["etaf"], r["etat"], r["EDIC"], r["ES"], r["Rm"], q,
                   f"=IF(AND(ISNUMBER(P{i}),ISNUMBER(Q{i})),P{i}-Q{i},\"\")", r["src"], note])
    KR = ["auto"] * 6 + ["calc", "calc"] + ["auto"] * 9 + ["calc", "auto", "auto"]
    style_sheet(wr, HR, KR, [15, 15, 16, 12, 15, 9, 9, 7, 9, 9, 9, 8, 8, 8, 8, 8, 10, 8, 30, 60], comments={
        "E_D (E1876)*, GPa": "ASTM E1876 pieņem viendabīgu materiālu — sendvičam tas NAV korekts modulis "
                              "(neievēro bīdes deformāciju serdē). Lietot tikai salīdzināšanai.",
        "G_D (E1876)*, GPa": "Kā E_D: no 1. vērpes modas pēc ASTM E1876 — sendvičam tikai salīdzinošs rādītājs.",
        "Tips": "mātes paraugs (sijām vid.) — panelis vai 2025. g. garā sija; E_DIC, E_S, R_m ir vidējie no tā izgrieztajām sijām.",
        "Δρ, %": "(ρ Katrīna − ρ reģistrā)/ρ reģistrā. Atšķirība > 2 % iekrāsota.",
        "ΔR_m, MPa": "Katrīnas R_m − Instron izejas faila MOR (panelim — sijām vidēji). ≠ 0 iekrāsots.",
        "Grupa": "1 — lieces paraugi C–F (L ≥ 20t); 2 — vērpes paneļi A, B (b:L ≈ 2:3), pēc Katrīnas apraksta.",
    })
    for r in range(2, wr.max_row + 1):
        for c, f in ((6, "0"), (7, "0"), (8, "0.0"), (9, "0.00"), (10, "0.00"), (11, "0.000"), (12, "0.0000"),
                     (13, "0.0000"), (14, "0.00"), (15, "0.00"), (16, "0.00"), (17, "0.00"), (18, "0.00")):
            wr.cell(r, c).number_format = f
        if wr.cell(r, 20).value:
            wr.cell(r, 20).alignment = Alignment(wrap_text=True, vertical="top")
    from openpyxl.formatting.rule import FormulaRule
    last = wr.max_row
    wr.conditional_formatting.add(f"H2:H{last}", FormulaRule(formula=["AND(ISNUMBER(H2),ABS(H2)>2)"], fill=F_BAD))
    wr.conditional_formatting.add(f"R2:R{last}", FormulaRule(formula=["AND(ISNUMBER(R2),ABS(R2)>0.05)"],
                                                              fill=F_BAD))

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
         f"{tmed.get('P-5-5', float('nan')):.2f} mm (kā P-7.5 sijām); arī garums: P-7.5-5 L ≈ 276 (kā P-5 "
         f"sijām), P-5-5 L ≈ 244 (P-7.5 sijas L ≈ 239) — paneļu nosaukumi samainīti?", "Jāpārbauda"),
        ("1.4-FF-10, 1.4-X-10", "Masa", "Masa failā '506++' / '500++' — virs svaru diapazona? Ievadīt, ja zināma.",
         "Jāievada"),
    ]
    items += kat_checks
    bP3 = dims[(dims.id == "P3") & (dims.qty == "b") & (dims.include == "jā")].value.median()
    items += [
        ("P3", "Rezultāti",
         f"Instron failā b = 91.11 mm (izmērīts {bP3:.2f}) → R_m = 13.72 MPa un E = 5.94 GPa par zemu. Ar pareizo "
         f"b: R_m ≈ {13.72 * 91.11 / bP3:.1f} MPa. Katrīnas Lapa2 U100 (P-A = 40.20) to jau ievēro, bet Lapa1 U11 "
         f"(P-A = 31.37, korelācijās un 6. att.) nē.", "Jālabo"),
        ("P-A, Balsa-B1", "Sērijas",
         "Aprakstā: 'papeles un balsas ... serdes augstumu 6 un 7 mm' (secībā papele 6, balsa 7). Excel: 'Pt-7mm' un "
         "'Bt-7mm'. Pēc biezuma (seg. ≈ 3 mm): P-A t = 13.23 → serde ≈ 7; Balsa t = 12.14 → serde ≈ 6. "
         "Reģistrā pieņemts papele 7, balsa 6.", "Jāpārbauda"),
        ("SW2–SW4, SW3.x, SW4.x", "Sērijas",
         "Katrīnas tabulā SW3.x/SW4.x ir zem 'Bt-7mm' (balsa), un 'Balsa' R_m = 56.59 un E_S = 5.61 ir tieši "
         "SW3.1–SW4.3 vidējie; ρ ≈ 410, t ≈ 11.8 kā Balsa-B1 → pieņemts balsas serde. Vai Balsa-B1 (Polytec 2025) "
         "ir tas pats materiāls kā SW2–SW4 paneļi? SW4 sijām E_DIC izkliede 0.9–23.7 GPa (Lapa2 S108–S110) — DIC rezultāts neticams.", "Jāpārbauda"),
        ("1L10, UK-L, P-5, P-7.5, M", "Sērijas",
         "Katrīnas aprakstā šīs sērijas nav — materiāls jāaizpilda lapā 'Sērijas'.", "Jāievada"),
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
        ("Rezultāti", f"{len(kat)} rindas no Katrīnas apkopojuma ('{KAT_XLSX.name}'): ρ, E_D, G_D, η_f1, "
                      "η_t1, E_DIC, E_S, R_m. Δρ un ΔR_m automātiski salīdzina ar reģistra izmēriem un Instron "
                      "izejas failiem. Vērtības arī lapā 'Paraugi'. * E_D un G_D pēc ASTM E1876 sendvičiem nav "
                      "korekti — tikai salīdzināšanai.", None),
        ("Pārbaudes", "Aizdomīgi izmēri, neskaidri nosaukumi un trūkstoši dati — vajag jūsu lēmumu.", None),
        ("Kodi", "Ko nozīmē burti un cipari nosaukumos (E, A, B, X, FF …).", None),
        ("Avoti", f"Materiālu apraksts un kodi: {MAT_SRC}. Rezultāti: Documents\\RTU\\Bakalaura darbi 2026\\Katrīna MA\\{KAT_XLSX.name}.", None),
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
