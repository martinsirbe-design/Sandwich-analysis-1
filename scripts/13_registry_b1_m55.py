"""Vienreizējs papildinājums (2026-12-16) UZ VIETAS: Balsa-B1 = SW materiāls, M55 = M5 (lietotāja apstiprinājums)."""
from pathlib import Path

import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
OK = PatternFill("solid", fgColor="E2EFDA")
wb = openpyxl.load_workbook(OUT)
P, C = wb["Paraugi"], wb["Pārbaudes"]
n = 0
for r in range(2, C.max_row + 1):
    a = str(C[f"A{r}"].value)
    ans = ("Jā, M55 ir M5", "Apstiprināts.") if a == "M5" and "M55" in str(C[f"C{r}"].value) else \
        ("Balsa-B1 ir tas pats materiāls", "Balsa-B1 un SW2–SW4: viens materiāls, dinamiku un statiku var salīdzināt.") \
        if a.startswith("SW2–SW4, SW3.x") else None
    if ans:
        for col, v in (("D", "Izpildīts"), ("E", ans[0]), ("F", ans[1])):
            C[f"{col}{r}"].value = v
        C[f"D{r}"].fill = C[f"E{r}"].fill = OK
        n += 1
assert n == 2, n
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")
wb.save(OUT)
