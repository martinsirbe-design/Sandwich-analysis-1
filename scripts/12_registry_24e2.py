"""Vienreizējs labojums (2026-12-16) UZ VIETAS: 2.4-E-10-2 balstu attālums ir 180 mm (lietotāja apstiprinājums)."""
from pathlib import Path

import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
OK, AUTO = PatternFill("solid", fgColor="E2EFDA"), PatternFill("solid", fgColor="F2F2F2")
wb = openpyxl.load_workbook(OUT)
P, T, G, C, W = (wb[n] for n in ("Paraugi", "Statika", "Statika pa sērijām", "Pārbaudes", "Nākamie soļi"))


def put(ws, ref, v, f):
    ws[ref].value, ws[ref].fill = v, f


n = 0
for r in range(2, T.max_row + 1):
    if T[f"A{r}"].value == "2.4-E-10-2":
        put(T, f"D{r}", 180, AUTO); put(T, f"P{r}", "derīgs", OK); n += 1
for r in range(2, G.max_row + 1):
    if G[f"A{r}"].value == "2.x-10":
        G[f"J{r}"].value = "2.2-E-10-1 un -2 laidums 150 mm, pārējiem 180 mm."; n += 1
for r in range(2, C.max_row + 1):
    if str(C[f"A{r}"].value).startswith("2.4-E-10-2 (2.4E-2)"):
        put(C, f"D{r}", "Izpildīts", OK); put(C, f"E{r}", "Balstu attālums ir 180 mm", OK)
        C[f"F{r}"].value = "Ievadīts lapā 'Statika', iekļauts vidējos."; n += 1
assert n == 3, n
open_ = [C[f"A{r}"].value for r in range(2, C.max_row + 1) if C[f"D{r}"].value in ("Jāapstiprina", "Jāpārbauda", "Jāievada")]
put(W, "E2", "IZDARĪTS", OK)
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")
wb.save(OUT)
print("saglabāts; vēl atvērts:", open_)
