"""Polytec vibrometra FFT eksportu (Excel) lasīšana un modālo parametru aprēķins.

Excel eksportā katram mērījumam ir kolonnu pāris: 'Source File Name: <nosaukums>' /
'Signal: FFT - Vib Velocity' / 'Frequency | Magnitude'. Slāpēšanu nosaka ar pusjaudas
(-3 dB, v_max/√2) metodi: eta = (f2 - f1) / f0 — tāpat kā '... politek.xlsx' lapās.
Moduļi pēc ASTM E1876 (brīvi balstīta sija, 1. lieces un 1. vērpes forma).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import openpyxl


def read_spectra(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """{mērījuma nosaukums: (f, |v|)} no visām darbgrāmatas lapām (kolonnu pāri)."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        head = rows[0]
        for j, v in enumerate(head):
            if v == "Source File Name:" and j + 1 < len(head) and head[j + 1] is not None:
                name = str(head[j + 1]).strip()
                f, m = [], []
                for r in rows[3:]:
                    if j + 1 >= len(r) or r[j] is None or r[j + 1] is None:
                        continue
                    try:
                        f.append(float(r[j])); m.append(float(r[j + 1]))
                    except (TypeError, ValueError):
                        continue
                if f and name not in out:
                    out[name] = (np.asarray(f), np.asarray(m))
    wb.close()
    return out


def half_power(f: np.ndarray, mag: np.ndarray, f_lo: float | None = None,
               f_hi: float | None = None) -> dict:
    """Maksimuma frekvence un pusjaudas slāpēšana ar lineāru interpolāciju."""
    sel = np.ones_like(f, dtype=bool)
    if f_lo is not None:
        sel &= f >= f_lo
    if f_hi is not None:
        sel &= f <= f_hi
    idx = np.flatnonzero(sel)
    if idx.size < 3:
        return {"f0_Hz": np.nan, "eta": np.nan}
    k = idx[np.argmax(mag[idx])]
    vmax = mag[k]; lvl = vmax / math.sqrt(2)
    i = k
    while i > 0 and mag[i] > lvl:
        i -= 1
    j = k
    while j < len(mag) - 1 and mag[j] > lvl:
        j += 1
    f1 = np.interp(lvl, [mag[i], mag[i + 1]], [f[i], f[i + 1]]) if i < k else np.nan
    f2 = np.interp(lvl, [mag[j], mag[j - 1]], [f[j], f[j - 1]]) if j > k else np.nan
    return {"f0_Hz": f[k], "f1_Hz": f1, "f2_Hz": f2, "vmax": vmax,
            "eta": (f2 - f1) / f[k], "n_bins_halfpower": j - i}


def E_flexural_astm(f_Hz: float, m_g: float, L_mm: float, b_mm: float, t_mm: float,
                    nu: float = 0.3) -> float:
    """ASTM E1876 1. lieces forma, E [GPa] (T1 korekcija pilnā formā)."""
    m, L, b, t = m_g / 1e3, L_mm / 1e3, b_mm / 1e3, t_mm / 1e3
    r = t / L
    T1 = 1 + 6.585 * (1 + 0.0752 * nu + 0.8109 * nu**2) * r**2 - 0.868 * r**4 \
        - (8.340 * (1 + 0.2023 * nu + 2.173 * nu**2) * r**4) / (1 + 6.338 * (1 + 0.1408 * nu + 1.536 * nu**2) * r**2)
    return 0.9465 * (m * f_Hz**2 / b) * (L**3 / t**3) * T1 / 1e9


def G_torsional_astm(f_Hz: float, m_g: float, L_mm: float, b_mm: float, t_mm: float) -> float:
    """ASTM E1876 1. vērpes forma, G [GPa] (taisnstūra šķērsgriezums)."""
    m, L, b, t = m_g / 1e3, L_mm / 1e3, b_mm / 1e3, t_mm / 1e3
    B = (b / t + t / b) / (4 * t / b - 2.52 * (t / b) ** 2 + 0.21 * (t / b) ** 6)
    A = (0.5062 - 0.8776 * (b / t) + 0.3504 * (b / t) ** 2 - 0.0078 * (b / t) ** 3) / \
        (12.03 * (b / t) + 9.892 * (b / t) ** 2)
    return (4 * L * m * f_Hz**2 / (b * t)) * (B / (1 + A)) / 1e9
