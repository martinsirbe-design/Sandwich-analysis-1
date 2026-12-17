"""16. solis: slāpēšana un dinamiskais stingums publikācijai -> report/data/paper/{damping_modes,dynamic_stiffness}.csv

- Zuduma koeficients η katrai formai no eksportētā |v| spektra: pusjaudas joslas platums (interpolēts) un pārbaudei
  viena brīvības pakāpes (SDOF) rezonanses līknes aproksimācija. Formas tips no MAC (svd_mac.csv) vai apstiprināta sufiksa.
- E_T un κG: brīvi-brīvas Timošenko sijas (Rica metode) atrisinājums, kas vienlaikus atbilst f1 un f2; E_EB — tikai f1 bez
  bīdes (salīdzinājumam). φ — bīdes deformācijas enerģijas daļa formā.
Palaišana: python scripts/16_damping.py   (balsas B1 spektri ir E: diskā)
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.polynomial import legendre as Lg
from scipy.linalg import eigh
from scipy.optimize import brentq, curve_fit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sandwich import naming  # noqa: E402
from sandwich.config import DATA_ROOT, OUTPUT_DIR  # noqa: E402
from sandwich.io_polytec import half_power, read_spectra  # noqa: E402

OUT = ROOT / "report" / "data" / "paper"
BALSA = Path("E:/Polytec/Sandwich/balsa 26.06.25/Dati.xlsx")
FFT = ["Sandwich/Aspen-sandwich-labots2.xlsx", "09.03.2026/11.02.2026/11.02.2026.xlsx", "16.02.2026/16.02.2026.xlsx",
       "17.02.2026/17.02.2026.xlsx", "18.02.2026/18.02.2026.xlsx", "23.02.2026/23.02.2026/23.02.2026.xlsx",
       "06.03.2026/06.03.2026.xlsx"]
MAC_MIN = 0.70
# (spektrs, f_min, f_max, forma, pamatojums) — ja MAC failā formas nav vai paneļa orientācija skenā ir pagriezta
MANUAL = {
    "P-Axx": ("B1", "skenā paneļa garums ir otrā virzienā: 762 Hz = liece pa L (P4 777 Hz)"),
    "P-Axxx": ("W1", "968 Hz = liece pa platumu (P4 2753 Hz · (132/228)² = 921 Hz)"),
    "2.2-A-7.5xxx": ("B1", "kā 2.3-A-7.5 962 Hz (MAC 0.998)"),
    "B1-x-01": ("B1", "f un f2/f1 kā SW paneļiem"), "B1-x-03": ("B2", "f un f2/f1 kā SW paneļiem"),
}
WINDOWS = [("2.4-B-7.5", 900, 1050, "B1"), ("2.2-A-5-5xx", 850, 960, "B1")]  # plaši spektri, joslā viena virsotne
SUF = {"x": "B1", "xx": "B2", "v": "T1"}


def sdof(f, f0, eta, a):
    return a * f / np.sqrt((f0**2 - f**2) ** 2 + (eta * f0**2) ** 2)


def fit_sdof(f, m, f0, eta) -> float:
    s = np.abs(f - f0) <= max(2.0 * eta * f0, 5 * (f[1] - f[0]))
    if s.sum() < 6:
        return np.nan
    try:
        p, _ = curve_fit(sdof, f[s], m[s], p0=[f0, eta, m[s].max() * eta * f0], maxfev=5000)
        return abs(p[1])
    except RuntimeError:
        return np.nan


def load_modes() -> pd.DataFrame:
    reg = pd.read_excel(ROOT / "registry/paraugu_registrs.xlsx", sheet_name="Paraugi").set_index("Parauga ID")
    mac = pd.read_csv(OUTPUT_DIR / "svd_mac.csv")
    mac = mac[mac["best"].notna()].copy()
    mac["stem"] = mac["file"].str.replace("\\", "/", regex=False).str.split("/").str[-1].str[:-4]
    rows = []
    src = [(DATA_ROOT / p, p) for p in FFT] + [(BALSA, "balsa 2025")]
    for path, tag in src:
        sp = read_spectra(path)
        jobs = [(n, None, None, None) for n in sp] + [(n, lo, hi, md) for n, lo, hi, md in WINDOWS if n in sp]
        for name, lo, hi, mode in jobs:
            f, m = sp[name]
            if "kopa" in name:
                continue
            h = half_power(f, m, lo, hi)
            f0, eta, how = h["f0_Hz"], h["eta"], "logs"
            if not np.isfinite(eta):
                continue
            macv = np.nan
            base, suf = naming.split_polytec_suffix(name)
            if mode is None:
                # tas pats paraugs, tā pati frekvence
                c = mac[mac["stem"].str.startswith(base) & ((mac["freq_Hz"] / f0 - 1).abs() < 0.004)]
                if tag.startswith("06.03"):
                    c = c[c["file"].str.startswith("06.03")]
                if name in MANUAL:
                    mode, how = MANUAL[name][0], "manuāli: " + MANUAL[name][1]
                elif len(c) and c["MAC_best"].max() >= MAC_MIN:
                    r = c.loc[c["MAC_best"].idxmax()]
                    mode, macv, how = r["best"], r["MAC_best"], "MAC"
                elif "2026" in tag and suf in SUF and "B1-" not in name:
                    mode, how = SUF[suf], "sufikss"
                else:
                    continue
            cid = ("Balsa-B1" if tag.startswith("balsa") else naming.canonical_id(
                base, "2026-03-06" if tag.startswith("06.03") else None)[0])
            if cid not in reg.index:
                print("nav reģistrā:", name, cid); continue
            g = reg.loc[cid]
            rows.append({"specimen": cid, "series": g["Sērija"], "spectrum": name, "mode": mode, "how": how, "MAC": macv,
                         "f_Hz": f0, "df_Hz": f[1] - f[0], "bins": h["n_bins_halfpower"], "eta": eta,
                         "eta_sdof": fit_sdof(f, m, f0, eta), "L": g["L, mm"], "b": g["b, mm"], "t": g["t, mm"],
                         "m": g["m, g"], "rho": g["ρ, kg/m³"], "session": tag})
    d = pd.DataFrame(rows)
    # vienai formai viens ieraksts — ar smalkāko frekvenču soli
    return d.sort_values("df_Hz").drop_duplicates(["specimen", "mode"]).sort_values(["series", "specimen", "mode"])


# --- Timošenko sija, brīvi gali: w un θ Ležandra polinomos uz x ∈ [-1, 1] -------------------------------------
N = 14


@lru_cache(None)
def _basis():
    x, wq = Lg.leggauss(40)
    P = np.array([Lg.legval(x, np.eye(N)[i]) for i in range(N)])
    D = np.array([Lg.legval(x, Lg.legder(np.eye(N)[i])) if i else 0 * x for i in range(N)])
    return (P * wq) @ P.T, (D * wq) @ D.T, (D * wq) @ P.T


def timoshenko(E, kG, L, b, t, m, n=3):
    """Frekvences [Hz] un bīdes enerģijas daļa formām 1..n; E, kG Pa; izmēri m, masa kg."""
    PP, DD, DP = _basis()
    I, A, mu = b * t**3 / 12, b * t, m / L
    J = L / 2
    Z = np.zeros((N, N))
    Ks = kG * A * np.block([[DD / J, -DP], [-DP.T, PP * J]])
    Kb = E * I * np.block([[Z, Z], [Z, DD / J]])
    M = np.block([[mu * PP * J, Z], [Z, mu * t**2 / 12 * PP * J]])
    w2, V = eigh(Ks + Kb, M)
    V, w2 = V[:, 2:2 + n], w2[2:2 + n]
    return np.sqrt(w2) / 2 / np.pi, np.array([v @ Ks @ v / (v @ (Ks + Kb) @ v) for v in V.T])


def identify(g, f1, f2):
    """E, κG [GPa], φ1, φ2 no f1 un f2."""
    L, b, t, m = g["L"] / 1e3, g["b"] / 1e3, g["t"] / 1e3, g["m"] / 1e3
    E_for = lambda r: (f1 / timoshenko(1e10, 1e10 * r, L, b, t, m)[0][0]) ** 2 * 1e10  # noqa: E731
    ratio = lambda lr: (lambda q: q[1] / q[0])(timoshenko(1e10, 1e10 * 10**lr, L, b, t, m)[0]) - f2 / f1  # noqa: E731
    try:
        r = 10 ** brentq(ratio, -3, 1)
    except ValueError:
        return [np.nan] * 4
    E = E_for(r)
    _, phi = timoshenko(E, E * r, L, b, t, m)
    return [E / 1e9, E * r / 1e9, phi[0], phi[1]]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = load_modes()
    d.round(6).to_csv(OUT / "damping_modes.csv", index=False)
    rows = []
    for spec, g in d.groupby("specimen"):
        q = g.set_index("mode")
        if "B1" not in q.index:
            continue
        r = q.loc["B1"]
        L, b, t, m = r["L"] / 1e3, r["b"] / 1e3, r["t"] / 1e3, r["m"] / 1e3
        eb = (r["f_Hz"] / timoshenko(1e10, 1e14, L, b, t, m)[0][0]) ** 2 * 10
        E, kG, p1, p2 = identify(r, r["f_Hz"], q.loc["B2", "f_Hz"]) if "B2" in q.index else [np.nan] * 4
        rows.append({"specimen": spec, "series": r["series"], "L_t": r["L"] / r["t"], "b": r["b"], "L": r["L"], "t": r["t"],
                     "rho": r["rho"], "f1": r["f_Hz"], "eta1": r["eta"], "eta1_sdof": r["eta_sdof"], "df1": r["df_Hz"],
                     "f2": q.loc["B2", "f_Hz"] if "B2" in q.index else np.nan,
                     "eta2": q.loc["B2", "eta"] if "B2" in q.index else np.nan,
                     "fT1": q.loc["T1", "f_Hz"] if "T1" in q.index else np.nan,
                     "etaT1": q.loc["T1", "eta"] if "T1" in q.index else np.nan,
                     "E_EB": eb, "E_T": E, "kG": kG, "phi1": p1, "phi2": p2})
    pd.DataFrame(rows).round(5).to_csv(OUT / "dynamic_stiffness.csv", index=False)


if __name__ == "__main__":
    main()
