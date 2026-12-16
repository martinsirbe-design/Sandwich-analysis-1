"""Sendviča slāņu modelis saplākšņa sērijām (katrai sijai, 4-punktu liece, slodze trešdaļās).

Slāņi no ārpuses: finieris 0° | papīrs | finieris 90° | papīrs | serde (šķiedras t virzienā), simetriski.
EI: no E_DIC. E0 atpakaļ no EI. Spriegumi pie Fmax: sigma = M z E0 / EI, M = F L / 6; tau = V ES(z) / (EI b), V = F / 2.
Pieņemtās konstantes un to robežas ir CONST; E0 = 18 GPa, E90 = 0 ir RigaWood rokasgrāmatas (4.1. nod.) pieņēmums.
Vienības: N, mm, MPa.
"""
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONST = dict(E90=700.0, Ec=300.0, Ep=3000.0)          # finieris šķērsām, serde gar siju, līmes papīrs
BOUNDS = dict(E90=(0.0, 1000.0), Ec=(100.0, 900.0), Ep=(0.0, 8000.0))   # jutībai


def layers(row):
    """[(biezums, veids)] no ārpuses līdz sijas vidum; mērogots ar k = t / t_nom tieši šai sijai."""
    v, p = row["v"], row["p"]
    half = [(v, "E0"), (p * row["n1"], "Ep"), (v, "E90"), (p * row["n2"], "Ep"), (row["core"] / 2, "Ec")]
    k = row["t"] / (2 * sum(h for h, _ in half))
    return [(h * k, m) for h, m in half]


def solve(row, EI, c):
    """E0 un spriegumi; EI uz platuma vienību (N·mm)."""
    z, I, S, pos = row["t"] / 2, {}, {}, {}
    for h, m in layers(row):
        pos.setdefault(m, []).append((z, z - h))
        I[m] = I.get(m, 0) + 2 * (z**3 - (z - h) ** 3) / 3
        z -= h
    E0 = (EI - sum(c[m] * I.get(m, 0) for m in c)) / I["E0"]
    E = dict(c, E0=E0)
    acc, tau = 0.0, {}
    for h, m in layers(row):                             # statiskais moments no ārpuses uz iekšu
        top = row["t"] / 2 - sum(x for x, _ in layers(row)[: len(tau)])
        acc += E[m] * (top**2 - (top - h) ** 2) / 2
        tau[len(tau)] = acc
    V, M = row["F"] / 2 / row["b"], row["F"] * row["L"] / 6 / row["b"]
    return dict(E0=E0 / 1e3, sig0=M * row["t"] / 2 * E0 / EI, tau90=V * tau[2] / EI, tauc=V * tau[4] / EI)


def main():
    wb = openpyxl.load_workbook(ROOT / "registry" / "paraugu_registrs.xlsx", data_only=True)
    ser = {r[0]: r for r in wb["Sērijas"].iter_rows(min_row=2, values_only=True) if r[18]}
    df = pd.DataFrame([dict(id=r[0], s=r[1], L=r[3], F=r[4], b=r[5], t=r[6], ES=r[13], EDIC=r[14])
                       for r in wb["Statika"].iter_rows(min_row=2, values_only=True) if r[1] in ser and r[15] == "derīgs"])
    for name, i in dict(core=3, v=18, p=20, n1=21, n2=22).items():
        df[name] = df["s"].map(lambda s, i=i: ser[s][i]).astype(float)
    df["EDIC"] = pd.to_numeric(df["EDIC"], errors="coerce")
    df["EDIC_used"] = df["EDIC"].fillna(df.groupby("s")["EDIC"].transform("mean"))   # bez DIC: sērijas vidējais
    out = [solve(r, r["EDIC_used"] * 1e3 * r["t"] ** 3 / 12, CONST) for _, r in df.iterrows()]
    df = pd.concat([df, pd.DataFrame(out)], axis=1)
    df.loc[df["EDIC"].isna(), "E0"] = np.nan
    df["Rm"] = df["F"] * df["L"] / (df["b"] * df["t"] ** 2)
    df.to_csv(ROOT / "outputs" / "layer_model.csv", index=False)
    g = df.groupby("s")
    print(g.size().to_string())
    print(g[["Rm", "E0", "sig0", "tau90", "tauc"]].agg(["mean", "std"]).round(2).to_string())
    print("\nJutība: sērijas vidējā vērtība pie konstantu robežām")
    for s, d in g:
        r = d.mean(numeric_only=True); EI = r["EDIC_used"] * 1e3 * r["t"] ** 3 / 12
        res = []
        for k, (lo, hi) in BOUNDS.items():
            a, b = (solve(r, EI, dict(CONST, **{k: x})) for x in (lo, hi))
            res.append(f"{k}: " + ", ".join(f"{q} {a[q]:.1f}…{b[q]:.1f}" for q in ("E0", "sig0", "tauc")))
        print(s, "|", " | ".join(res))


if __name__ == "__main__":
    main()
