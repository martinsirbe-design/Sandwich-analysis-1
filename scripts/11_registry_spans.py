"""Vienreizējs papildinājums (2026-12-16) UZ VIETAS: 17.–18.02 balstu attālumi un M sērijas līme (lietotāja atbildes)."""
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
OK, RED, FILL, AUTO = (PatternFill("solid", fgColor=c) for c in ("E2EFDA", "F8CBAD", "FFF2CC", "F2F2F2"))
wb = openpyxl.load_workbook(OUT)
P, S, T, G, C, W = (wb[n] for n in ("Paraugi", "Sērijas", "Statika", "Statika pa sērijām", "Pārbaudes", "Nākamie soļi"))


def put(ws, ref, v, f=None):
    c = ws[ref]
    nf = c.number_format
    c.value, c.font = v, Font(name="Arial", size=10)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    c.number_format = nf
    if f:
        c.fill = f


rows = {T[f"A{r}"].value: r for r in range(2, T.max_row + 1)}
if T[f"D{rows['2.2-E-10-1']}"].value == 150:
    sys.exit("Jau izdarīts.")
for s, q in (("2.2-E-10-1", "derīgs"), ("2.2-E-10-2", "derīgs"), ("2.4-E-10-2", "jāpārbauda")):
    put(T, f"D{rows[s]}", 150, OK)
    put(T, f"P{rows[s]}", q, OK if q == "derīgs" else RED)
for r in rows.values():      # E_DIC tikai tad, ja DIC līkne ir lineāra
    put(T, f"O{r}", f'=IF(AND(ISNUMBER(K{r}),N(L{r})>=0.99),12*K{r}/(F{r}*G{r}^3)/1000*(D{r}/180)^3,"")')
for r in range(2, G.max_row + 1):
    if G[f"A{r}"].value == "2.x-10":
        put(G, f"J{r}", "2.2-E-10-1 un -2 laidums 150 mm, pārējiem 180 mm. Bez 2.4-E-10-2 (jāapstiprina laidums).")
for r in range(2, S.max_row + 1):
    if S[f"A{r}"].value == "M":
        put(S, f"I{r}", "epoksīda sveķi, kā Veselova darbā", OK)
n = 0
for r in range(2, C.max_row + 1):
    t = str(C[f"C{r}"].value)
    if t.startswith("17.02. testos E un R_m"):
        put(C, f"D{r}", "Izpildīts", OK)
        put(C, f"E{r}", "2.2E-1, 2.2E-2 un 2.4E-2: 150 mm; 2.3E-1, 2.3E-2, 2.4E-1: 180 mm", OK)
        put(C, f"F{r}", "Ievadīts lapā 'Statika'."); n += 1
    elif t.startswith("Vai M sērijas līme"):
        put(C, f"D{r}", "Izpildīts", OK); put(C, f"E{r}", "Epoksīds", OK); put(C, f"F{r}", "Ievadīts."); n += 1
    elif "1L10 un M: linu audums" in str(C[f"F{r}"].value):
        put(C, f"F{r}", "1L10 un M: linu audums un epoksīds."); n += 1
assert n == 3, n
r = C.max_row + 1
for col, v in zip("ABCDEF", (
        "2.4-E-10-2 (2.4E-2)", "Rezultāts", "Norādīts 150 mm laidums, bet tad E_DIC = 5.4 un E_S = 4.4 GPa, kamēr dinamiskais ir "
        "8.8 un pārējām sērijas sijām ≈ 9 GPa. Ar 180 mm: E_DIC 9.3, E_S 7.6 GPa — sakrīt. Excel aprēķinā šai sijai "
        "arī ir 180 mm (2.2E-2 — 150). Vai tomēr bija 180 mm?", "Jāapstiprina", None, "Līdz atbildei ārpus vidējiem.")):
    put(C, f"{col}{r}", v, FILL if col == "E" else AUTO)
C.auto_filter.ref = f"A1:F{r}"
put(W, "C2", "Lapa 'Pārbaudes', statuss 'Jāapstiprina': balstu attālums sijai 2.4-E-10-2 (2.4E-2).")
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")
wb.save(OUT)
print("saglabāts")
