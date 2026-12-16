"""Vienreizēja izmaiņa (2026-12-16) UZ VIETAS: UK-L sērija izslēgta no analīzes (izcelsme nav droši zināma).

Izņem 07. skripta minējumus par UK-L materiālu un atjauno lietotāja ierakstīto.   python scripts/09_registry_exclude_ukl.py
"""
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
RED, OK = PatternFill("solid", fgColor="F8CBAD"), PatternFill("solid", fgColor="E2EFDA")
NOTE = "IZSLĒGTS no analīzes: sērijas izcelsme un materiāls nav droši zināmi (lietotāja lēmums 2026-12-16)"
UKL = ("UK-L-5", "UK-L-7.5")

wb = openpyxl.load_workbook(OUT)
P, S, C, W, K = (wb[n] for n in ("Paraugi", "Sērijas", "Pārbaudes", "Nākamie soļi", "Kodi"))


def put(ws, ref, v, f=None):
    c = ws[ref]
    c.value, c.comment = v, None
    c.font = Font(name="Arial", size=10)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if f:
        c.fill = f


rows = [r for r in range(2, S.max_row + 1) if S[f"A{r}"].value in UKL]
if len(rows) != 2 or NOTE in str(S[f"N{rows[0]}"].value):
    sys.exit("Jau izdarīts vai UK-L rindas nav atrastas.")
for r in rows:
    for col, v in {"C": None, "F": "kaņepju šķiedras audums", "G": None, "I": None, "J": None,
                   "K": "20 °C,  salīmēšanas spēks nav zināms, 24h", "M": "RTU laboratorija",
                   "N": NOTE, "O": "UK-L sērija"}.items():
        put(S, f"{col}{r}", v, RED)
    S[f"A{r}"].fill = RED
heads = {c.value: c.column_letter for c in P[1]}
for r in range(2, P.max_row + 1):
    if P[f"D{r}"].value in UKL:
        assert P[f"{heads['Testa statuss']}{r}"].value is None
        put(P, f"{heads['Testa statuss']}{r}", "izslēgts no analīzes", RED)
        P[f"A{r}"].fill = RED
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")

for r in range(2, K.max_row + 1):
    if K[f"A{r}"].value in ("UK", "L (1L10, UK-L)"):
        put(K, f"C{r}", "nozīme nav droši zināma; UK-L izslēgts no analīzes" if K[f"A{r}"].value == "UK"
            else "nozīme nav droši zināma")
n = 0
for r in range(2, C.max_row + 1):
    t = str(C[f"C{r}"].value)
    if t.startswith("Vai UK-L ir Veselova"):
        put(C, f"D{r}", "Izpildīts", OK); put(C, f"E{r}", "Nav pārliecības — datus neapskatām", OK)
        put(C, f"F{r}", "UK-L izslēgts no analīzes un atskaites; minējumi par materiālu izņemti."); n += 1
    elif t.startswith("Auduma slāņu skaits"):
        put(C, f"A{r}", "P-5, P-7.5")
        put(C, f"C{r}", "Auduma slāņu skaits: darbā aprakstīta viena loksne katrā pusē (izmērītais segums ≈ 0.5 mm). "
                        "Vai tā ir?"); n += 1
    elif t.startswith("Pret P-7.5 P-5"):
        put(C, f"A{r}", "P-5-1…4"); put(C, f"C{r}", t.replace("; tas pats UK-L sijām", "")); n += 1
    elif t.startswith("Darbā (4.3.1.)"):
        put(C, f"A{r}", "P-5, P-7.5"); n += 1
    elif t.startswith("Trūkst: P-5"):
        put(C, f"F{r}", "P-5 un P-7.5 aizpildīti no Veselova darba; UK-L izslēgts. 1L10 līme vēl trūkst."); n += 1
    elif t.startswith("Nav masas 11"):
        put(C, f"A{r}", "P-5-5, P-7.5-5")
        put(C, f"C{r}", "Nav masas 2 paneļiem — blīvumu nevar aprēķināt. (UK-L izslēgts no analīzes.)"); n += 1
assert n == 6, n
put(W, "C2", str(W["C2"].value).replace("vai UK-L ir Veselova 2. mēģinājums, auduma slāņu skaits",
                                          "auduma slāņu skaits P-5 un P-7.5"))
put(W, "C3", "Masa 2 paneļiem (P-5-5, P-7.5-5) un 1L10 līme.")
assert "UK-L" not in W["C2"].value
wb.save(OUT)
print("saglabāts")
