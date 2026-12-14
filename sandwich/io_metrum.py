"""I-Metrum (video ekstensometrs / DIC) CSV lasīšana un lieces stinguma aprēķins.

Python versija no RTU_Bending_Stiffness_2026_sandwich.m:
  M = F/2 * l1;  izliekums kx = 2*a no 2. kārtas polinoma w(x)=a x^2 + b x + c
  pa virtuālajiem LVDT punktiem starp slodzes punktiem (tīrās lieces zona).
  EI = dM/dkx (lineārā apgabalā), E = EI / I,  I = b t^3 / 12.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import L1_MM, L2_MM, FIT_LO, FIT_HI


def read(path: Path) -> pd.DataFrame:
    """Atgriež kolonnas load_N, time_s, LVDT 1..n (mm); rindas ar 'Invalid' izmestas."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    hdr = next(i for i, ln in enumerate(lines) if "LVDT 1" in ln)
    df = pd.read_csv(path, skiprows=hdr, header=0, encoding_errors="replace", low_memory=False)
    df = df.iloc[2:]                                  # 'Combined Displacement', 'Plane 1'
    df.columns = ["load_N", "time_s"] + [c.strip() for c in df.columns[2:]]
    df = df.loc[:, [c for c in df.columns if not c.startswith("Unnamed")]]
    df = df.apply(pd.to_numeric, errors="coerce").dropna()
    return df.reset_index(drop=True)


def pure_bending_lvdts(cols: list[str]) -> list[str]:
    """11 LVDT -> visi (tikai tīrās lieces zona, kā .m failā).
    31–33 LVDT (16.–18.02) -> vidējā trešdaļa: pārbaudīts, ka LVDT aptver visu laidumu
    (vidējie 11 dod E_DIC 3–5 % robežās no Excel vērtībām, r² ≥ 0.997)."""
    n = len(cols)
    return cols if n <= 13 else cols[n // 3: n - n // 3]


def curvature(df: pd.DataFrame, span_mm: float = L2_MM) -> np.ndarray:
    lv = df[pure_bending_lvdts([c for c in df.columns if c.startswith("LVDT")])].to_numpy()
    x = np.linspace(0.0, span_mm, lv.shape[1])       # 11 LVDT -> solis 6 mm (kā .m failā)
    coef = np.polyfit(x, lv.T, 2)                      # vektorizēti visām rindām
    return 2.0 * coef[0]


def bending_stiffness(df: pd.DataFrame, l1_mm: float = L1_MM, span_mm: float = L2_MM,
                      lo: float = FIT_LO, hi: float = FIT_HI) -> dict:
    """EI [N·mm²] no M–kx līknes lineārā apgabala (lo..hi × Fmax, līdz Fmax)."""
    F = df["load_N"].abs().to_numpy()
    kx = np.abs(curvature(df, span_mm))
    M = F / 2.0 * l1_mm
    i_max = int(np.argmax(F))
    Fmax = F[i_max]
    sel = np.zeros_like(F, dtype=bool)
    sel[: i_max + 1] = True
    sel &= (F >= lo * Fmax) & (F <= hi * Fmax)
    if sel.sum() < 5:
        return {"EI_Nmm2": np.nan, "r2": np.nan, "n_fit": int(sel.sum()), "Fmax_N": Fmax}
    p = np.polyfit(kx[sel], M[sel], 1)
    pred = np.polyval(p, kx[sel])
    ss_res = np.sum((M[sel] - pred) ** 2)
    ss_tot = np.sum((M[sel] - M[sel].mean()) ** 2)
    return {"EI_Nmm2": p[0], "r2": 1 - ss_res / ss_tot, "n_fit": int(sel.sum()),
            "Fmax_N": Fmax, "n_lvdt": sum(c.startswith("LVDT") for c in df.columns)}
