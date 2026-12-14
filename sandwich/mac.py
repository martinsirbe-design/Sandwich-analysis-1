"""Modal Assurance Criterion (MAC) un analītiskās modu formu veidnes.

MAC(a, b) = |a^H b|^2 / ((a^H a)(b^H b))  — 1 = identiskas formas, 0 = ortogonālas.

Veidnes brīvi-brīvi balstītai sijai/plātnei uz skenēšanas režģa (s — garums, w — platums, 0..1):
  B1..B4  — lieces formas pa garumu (Eulera–Bernulli, vienādas pa platumu)
  T1..T3  — vērpes formas: (w − 0.5) · cos(nπ s)
  W1      — liece pa platumu (plātnēm A/B; sijām nav izšķirama ar 3 punktiem)
Skenēšanas režģis nesniedzas līdz parauga galiem — malas atkāpe `margin` tiek pielāgota (0–0.1 L).
"""
from __future__ import annotations

import numpy as np

_BETA = {1: 4.730041, 2: 7.853205, 3: 10.995608, 4: 14.137165}


def mac(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, complex); b = np.asarray(b, complex)
    num = np.abs(np.vdot(a, b)) ** 2
    den = np.real(np.vdot(a, a) * np.vdot(b, b))
    return float(num / den) if den > 0 else np.nan


def mac_matrix(shapes: list[np.ndarray]) -> np.ndarray:
    n = len(shapes)
    return np.array([[mac(shapes[i], shapes[j]) for j in range(n)] for i in range(n)])


def ff_beam(n: int, x: np.ndarray) -> np.ndarray:
    """Brīvi-brīvi sijas n-tā lieces forma, x ∈ [0, 1]."""
    b = _BETA[n]
    sig = (np.cosh(b) - np.cos(b)) / (np.sinh(b) - np.sin(b))
    bx = b * x
    return np.cosh(bx) + np.cos(bx) - sig * (np.sinh(bx) + np.sin(bx))


def templates(sw: np.ndarray, margin: float = 0.0) -> dict[str, np.ndarray]:
    s = margin + sw[:, 0] * (1 - 2 * margin)
    w = sw[:, 1]
    out = {f"B{n}": ff_beam(n, s) for n in _BETA}
    for n in (1, 2, 3):
        out[f"T{n}"] = (w - 0.5) * np.cos(n * np.pi * s)
    if np.unique(np.round(w, 3)).size >= 4:          # plātnes režģis
        out["W1"] = ff_beam(1, 0.05 + 0.9 * w)
        out["B1W1"] = ff_beam(1, s) * ff_beam(1, 0.05 + 0.9 * w)
    return out


def classify(shape: np.ndarray, sw: np.ndarray) -> dict:
    """Labākā veidne un visas MAC vērtības (pie labākās malas atkāpes)."""
    best = None
    for margin in np.linspace(0.0, 0.10, 11):
        vals = {k: mac(shape, t) for k, t in templates(sw, margin).items()}
        top = max(vals, key=vals.get)
        if best is None or vals[top] > best[1][best[0]]:
            best = (top, vals, margin)
    top, vals, margin = best
    ranked = sorted(vals.values(), reverse=True)
    return {"best": top, "MAC_best": vals[top],
            "MAC_2nd": ranked[1] if len(ranked) > 1 else np.nan,
            "margin": margin, **{f"MAC_{k}": v for k, v in vals.items()}}


EXPECTED = {"x": "B1", "xx": "B2", "xxx": "B3", "xxxx": "B4",
            "v": "T1", "vv": "T2", "vvv": "T3"}


def expected_from_suffix(suffix: str | None) -> str | None:
    """Pēc lietotāja apraksta: x — 1. lieces moda, xx — 2., ...; v — vērpe; h — perpendikulārā liece."""
    if not suffix:
        return None
    s = suffix.rstrip("0123456789")
    if s.endswith("h"):
        return "perp:" + EXPECTED.get(s[:-1], "?")
    return EXPECTED.get(s)
