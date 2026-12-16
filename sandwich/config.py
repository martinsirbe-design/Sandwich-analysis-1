"""Projekta konfigurācija: ceļš uz neapstrādātajiem datiem (OneDrive) un izvades mapi.

Neapstrādātie dati netiek kopēti repozitorijā. Ceļu var pārdefinēt ar vides mainīgo
SANDWICH_DATA_ROOT.
"""
from __future__ import annotations

import os
from pathlib import Path

DEFAULT_DATA_ROOT = Path.home() / "OneDrive - Rīgas Tehniskā Universitāte" / "Dati 2026" / "Sandwich tests"

DATA_ROOT = Path(os.environ.get("SANDWICH_DATA_ROOT", DEFAULT_DATA_ROOT))
REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = REPO_ROOT / "outputs"

# 4-punktu lieces ģeometrija (EN 408 pielāgota), mm — kā RTU_Bending_Stiffness_2026_sandwich.m
L1_MM = 60.0   # attālums starp balstu un slodzes punktu
L2_MM = 60.0   # attālums starp slodzes punktiem (Metrum LVDT zona)

# Balstu attālums; visur slodzes punkti ir laiduma trešdaļās (L/3 + L/3 + L/3). Instron un 02_static_bending.py
# rēķina ar 180 mm, tāpēc sesijām ar citu laidumu R_m jāreizina ar L/180, bet E un EI ar (L/180)^3.
SPAN_MM = 180.0
SESSION_SPAN_MM = {"2026-02-16": 150.0}   # SW, P, M (lietotāja norāde); trešdaļas apstiprina Metrum izlieces forma

SPECIMEN_SPAN_MM = {"2.2-E-10-1": 150.0, "2.2-E-10-2": 150.0, "2.4-E-10-2": 150.0}    # 17.–18.02 (lietotāja norāde)
# 2.4-E-10-2: ar 150 mm E_DIC = 5.4 GPa, bet dinamiskais 8.8 un pārējām sijām ~9 -> līdz apstiprināšanai ārpus vidējiem
UNCONFIRMED = {"2.4-E-10-2"}

# Lineārā apgabala robežas moduļa aprēķinam (kā Excel lapās: 0.1–0.4 Fmax)
FIT_LO, FIT_HI = 0.10, 0.40


def ensure_output() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR
