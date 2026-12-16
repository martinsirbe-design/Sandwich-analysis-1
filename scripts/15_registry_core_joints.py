"""Vienreizējs papildinājums (2026-12-16) UZ VIETAS: serdes kubiņi nav salīmēti savā starpā; SW5, SW6 datu nav (lietotājs)."""
from copy import copy
from pathlib import Path

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
wb = openpyxl.load_workbook(OUT)
P, C, W = wb["Paraugi"], wb["Pārbaudes"], wb["Nākamie soļi"]
last = C.max_row
assert "kubiņi" not in str(C[f"C{last}"].value)
for vals in (("Visas sērijas", "Uzbūve", "Vai serdes kubiņi ir salīmēti savā starpā?", "Izpildīts",
              "Nē, tikai salikti blakus", "Ansys modelī šuves ir vaļējas (ansys/sandwich_4pt.inp, GLUED = 0)."),
             ("SW5-1…3, SW6-1…3", "Dati", "Sijas redzamas sabrukuma fotogrāfijās, bet testu datu nav.", "Zināšanai",
              "Datu pagaidām nav", "Nav iekļautas reģistrā un analīzē.")):
    r = C.max_row + 1
    for col, v in zip("ABCDEF", vals):
        C[f"{col}{r}"].value = v
        for a in ("font", "alignment", "fill", "border"):
            setattr(C[f"{col}{r}"], a, copy(getattr(C[f"{col}{last - 1}"], a)))
C.auto_filter.ref = f"A1:F{C.max_row}"
W["C2"].value = "IZDARĪTS: atbildēts par balstu attālumiem, līmēm, materiāliem un serdes kubiņiem."
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")
wb.save(OUT)
