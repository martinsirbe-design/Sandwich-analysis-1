"""22. solis: publikācijas datu eksports deponēšanai (DataverseLV).

Divi CSV faili mapē report/export_reports/:
  static_bending_results.csv  — mehāniskie testi (4 punktu liece, Instron 3000 + iMetrum DIC)
  dynamic_LDV_results.csv     — dinamiskie testi (LDV, brīvi–brīvi)

Tikai publikācijā iekļautās sērijas: A5, A7.5, A10, A10-FF, A10-X, Balsa, Poplar.
Neiekļauj: UK-L, linšķiedru sērijas (1L10, M), P-5/P-7.5 (indikatīvi), E_S.

Lieto: python scripts/22_export_reports.py  (pēc 16_damping.py un 10/02 statikas soļiem)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "export_reports"

STATIC_SERIES = {
    "Apse 5 mm": "A5", "Apse 7.5 mm": "A7.5", "Apse 10 mm": "A10",
    "Apse 10 mm · 3× līmes papīrs (FF)": "A10-FF", "Apse 10 mm · šķidrā līme (X)": "A10-X",
    "Balsa 6 mm (SW)": "Balsa", "Papele 7 mm (P1–P4)": "Poplar",
}
DYN_SERIES = {
    "2.x-5": "A5", "2.x-7.5": "A7.5", "2.x-10": "A10", "1.x-FF-10": "A10-FF",
    "1.x-X-10": "A10-X", "SW": "Balsa", "Balsa-B1": "Balsa", "P-A": "Poplar",
}
ORDER = ["A5", "A7.5", "A10", "A10-FF", "A10-X", "Balsa", "Poplar"]


def static() -> pd.DataFrame:
    s = pd.read_csv(ROOT / "outputs/report/static_bending.csv")
    dims = pd.read_csv(ROOT / "outputs/static_inputs.csv")[["session", "specimen", "b_mm", "t_mm"]]
    s = s[s["series"].isin(STATIC_SERIES)].merge(dims, on=["session", "specimen"], how="left",
                                                    validate="one_to_one")
    assert s[["b_mm", "t_mm"]].notna().all().all()
    d = pd.DataFrame({
        "specimen": s["specimen"],
        "series": s["series"].map(STATIC_SERIES),
        "test_date": s["session"],
        "span_mm": s["span_mm"],
        "width_b_mm": s["b_mm"].round(2),
        "thickness_t_mm": s["t_mm"].round(2),
        "F_max_N": s["Fmax_N"].round(1),
        "R_m_MPa": s["MOR_MPa"].round(2),
        "E_DIC_GPa": s["E_DIC_GPa"].round(2),
        "r2_moment_curvature": s["r2"].round(4),
    })
    return _sort(d)


def dynamic() -> pd.DataFrame:
    p = pd.read_csv(ROOT / "report/data/paper/specimens.csv")
    p = p[p["series"].isin(DYN_SERIES)].copy()
    pct = lambda c, ok: np.where(p[ok], (100 * p[c]).round(3), np.nan)  # noqa: E731
    d = pd.DataFrame({
        "specimen": p["specimen"],
        "series": p["series"].map(DYN_SERIES),
        "specimen_type": np.where(p["b"] > 60, "panel", "beam"),
        "length_L_mm": p["L"].round(2),
        "width_b_mm": p["b"].round(2),
        "thickness_t_mm": p["t"].round(2),
        "L_over_t": p["L_t"].round(2),
        "mass_g": p["m"].round(2),
        "density_kg_m3": p["rho"].round(1),
        "f_B1_Hz": p["f1"].round(2),
        "eta_B1_pct": pct("eta1", "eta1_ok"),
        "f_B2_Hz": p["f2"].round(2),
        "eta_B2_pct": pct("eta2", "eta2_ok"),
        "f_T1_Hz": p["fT1"].round(2),
        "eta_T1_pct": pct("etaT1", "etaT1_ok"),
        "E_dyn_GPa": p["E_dyn"].round(3),
        "kappaG_GPa": p["kG"].round(3),
        "kappaG_source": p["kG_src"].map({"f1+f2": "identified from f_B1 and f_B2"}).fillna("not identified; series median used for E_dyn and phi"),
        "phi_B1_pct": (100 * p["phi1"]).round(2),
        "phi_B2_pct": (100 * p["phi2"]).round(2),
    })
    return _sort(d)


def _sort(d: pd.DataFrame) -> pd.DataFrame:
    d["_o"] = d["series"].map(ORDER.index)
    return d.sort_values(["_o", "specimen"]).drop(columns="_o").reset_index(drop=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    st, dy = static(), dynamic()
    st.to_csv(OUT / "static_bending_results.csv", index=False, encoding="utf-8")
    dy.to_csv(OUT / "dynamic_LDV_results.csv", index=False, encoding="utf-8")
    print("statika:", st.groupby("series", sort=False).size().to_dict())
    print("dinamika:", dy.groupby("series", sort=False).size().to_dict())


if __name__ == "__main__":
    main()
