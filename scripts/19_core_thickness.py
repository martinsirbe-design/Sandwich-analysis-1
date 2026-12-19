"""19. solis: ar ko korelē serdes biezums (vienas plēves apses sērijas 2.x-5 / 2.x-7.5 / 2.x-10) -> report/data/paper/core_thickness*.csv

Katram biezumam ir trīs paneļi (Nr. 2, 3, 4); BLOCK = True pievieno paneļa Nr. kā bloku (rezultāts līdzīgs).
Analīzes vienība = paneļa vidējais (9 = 3 biezumi × 3 paneļu Nr.), jo sijas no viena paneļa nav neatkarīgas.
Slīpums uz 1 mm nominālās serdes, modelis y ~ h_c pa paneļu vidējiem, 95 % TI; Pīrsona r pa sijām tikai orientējoši.
Slāpēšana atsevišķi īsajām (L ≈ 235 mm) un garajām (L ≈ 470 mm) sijām, jo L/t mainās ar biezumu.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "data" / "paper"
SER = {"2.x-5": 5.0, "2.x-7.5": 7.5, "2.x-10": 10.0}
BLOCK = False
ETA_B, ETA_S = 0.0073, 0.051          # apses taisne η = η_b + (η_s − η_b) φ no 17_paper_stats.py


def blocked_slope(d, y):
    """Paneļu vidējie -> OLS y ~ h + bloks; atgriež slīpumu, TI, p, n_paneļi."""
    g = d.dropna(subset=[y]).groupby(["hc", "set"])[y].mean().reset_index()
    if g["hc"].nunique() < 3 or len(g) < 5:
        return dict(n_panels=len(g), slope=np.nan, lo=np.nan, hi=np.nan, p=np.nan)
    X = np.c_[g["hc"], pd.get_dummies(g["set"], drop_first=False).astype(float)] if BLOCK else np.c_[g["hc"], np.ones(len(g))]
    b, *_ = np.linalg.lstsq(X, g[y], rcond=None)
    res = g[y] - X @ b; dof = len(g) - np.linalg.matrix_rank(X)
    se = np.sqrt(res @ res / dof * np.linalg.pinv(X.T @ X)[0, 0]); q = stats.t.ppf(0.975, dof)
    return dict(n_panels=len(g), slope=b[0], lo=b[0] - q * se, hi=b[0] + q * se, p=2 * stats.t.sf(abs(b[0] / se), dof))


def main():
    ds = pd.read_csv(OUT / "specimens.csv")
    ds = ds[ds["series"].isin(SER)].copy()
    ds["hc"] = ds["series"].map(SER); ds["set"] = ds["specimen"].str[2]
    ds["length"] = np.where(ds["L"] > 350, "long", "short")
    ds["m_area"] = ds["m"] / (ds["L"] * ds["b"]) * 1e3                          # kg/m²
    ds["kG_meas"] = np.where(ds["kG_src"] == "f1+f2", ds["kG"], np.nan)
    for c, ok in (("eta1", "eta1_ok"), ("eta2", "eta2_ok"), ("etaT1", "etaT1_ok")):
        ds[c] = ds[c].where(ds[ok]) * 100
    ds["eta1_pred"] = (ETA_B + (ETA_S - ETA_B) * ds["phi1"]) * 100
    ds["phi1"] *= 100; ds["phi2"] *= 100

    lm = pd.read_csv(ROOT / "outputs" / "layer_model.csv")
    lm = lm[lm["s"].isin(SER)].rename(columns={"id": "specimen", "s": "series"})
    lm["hc"] = lm["series"].map(SER); lm["set"] = lm["specimen"].str[2]
    lm["ES_EDIC"] = lm["ES"] / lm["EDIC"]
    lm = lm[lm["L"] == 180]                                                     # 2 sijas ar 150 mm laidumu atstātas ārā

    rows = []
    def add(d, y, label, unit, grp="all"):
        z = d.dropna(subset=[y])
        r = stats.pearsonr(z["hc"], z[y]) if z[y].nunique() > 2 else (np.nan, np.nan)
        means = z.groupby("hc")[y].agg(["mean", "std", "size"])
        rows.append(dict(var=label, unit=unit, group=grp, n=len(z), r_beams=r[0], **blocked_slope(z, y),
                         **{f"mean_{h:g}": means["mean"].get(h, np.nan) for h in SER.values()},
                         **{f"sd_{h:g}": means["std"].get(h, np.nan) for h in SER.values()},
                         **{f"n_{h:g}": means["size"].get(h, np.nan) for h in SER.values()}))

    for g in ("short", "long"):
        d = ds[ds["length"] == g]
        add(d, "t", "Thickness t", "mm", g); add(d, "L_t", "Slenderness L/t", "-", g)
        add(d, "f1", "f1", "Hz", g); add(d, "phi1", "Shear share phi1", "%", g)
        add(d, "eta1", "eta B1", "%", g); add(d, "eta1_pred", "eta B1 predicted from phi1", "%", g)
    add(ds, "rho", "Density", "kg/m3"); add(ds, "m_area", "Areal mass", "kg/m2")
    add(ds, "E_dyn", "E_dyn", "GPa"); add(ds, "kG_meas", "kG (f1+f2 only)", "GPa")
    add(ds[ds["length"] == "short"], "phi2", "Shear share phi2", "%", "short")
    add(ds, "eta2", "eta B2", "%", "short"); add(ds, "etaT1", "eta T1", "%", "short")
    add(lm, "Rm", "R_m", "MPa", "static"); add(lm, "EDIC", "E_DIC", "GPa", "static"); add(lm, "ES", "E_S", "GPa", "static")
    add(lm, "ES_EDIC", "E_S/E_DIC", "-", "static"); add(lm, "E0", "Outer veneer E0 (layer model)", "GPa", "static")
    add(lm, "sig0", "Outer veneer stress at F_max", "MPa", "static"); add(lm, "tauc", "Core shear stress at F_max", "MPa", "static")

    R = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(R.round(4).to_string())
    R.round(5).to_csv(OUT / "core_thickness.csv", index=False)

    # η pēc φ atlikumi: vai biezums ietekmē η papildus φ?
    s = ds[(ds["length"] == "short")].dropna(subset=["eta1"]).assign(res=lambda d: d["eta1"] - d["eta1_pred"])
    print("\nη1 − prognoze no φ1 (īsās):", s.groupby("hc")["res"].agg(["mean", "std", "size"]).round(3).to_dict())
    print("bloku slīpums atlikumiem:", {k: round(v, 4) for k, v in blocked_slope(s, "res").items()})
    # E_dyn pret E_DIC tās pašas sijas — pārbaude, vai biezuma efekts abos vienāds
    print("\nE_DIC/E_dyn pa biezumiem:", (lm.groupby("hc")["EDIC"].mean() / ds.groupby("hc")["E_dyn"].mean()).round(3).to_dict())
    matrix(ds, lm)


def matrix(ds, lm):
    """Pīrsona matrica pa paneļu vidējiem (9 paneļi) -> core_thickness_corr.csv un .png."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    key = ["hc", "set"]; sh = ds[ds["length"] == "short"]; lo = ds[ds["length"] == "long"]
    P = pd.concat([ds.groupby(key)[["rho", "m_area", "E_dyn"]].mean(),
                   lm.groupby(key)[["EDIC", "ES_EDIC", "Rm"]].mean(),
                   sh.groupby(key)[["L_t", "phi1", "eta1", "eta2", "etaT1"]].mean(),
                   lo.groupby(key)[["eta1"]].mean().rename(columns={"eta1": "eta1_long"})], axis=1).reset_index()
    cols = {"hc": "Core thickness", "rho": "Density ρ", "m_area": "Areal mass", "E_dyn": "E$_\\mathrm{dyn}$", "EDIC": "E$_\\mathrm{DIC}$",
            "ES_EDIC": "E$_\\mathrm{S}$/E$_\\mathrm{DIC}$", "Rm": "R$_\\mathrm{m}$", "L_t": "L/t, short", "phi1": "φ B1, short", "eta1": "η B1, short",
            "eta2": "η B2, short", "etaT1": "η T1, short", "eta1_long": "η B1, long"}
    P = P[list(cols)]
    k = len(cols); R = np.full((k, k), np.nan); Pv = R.copy(); N = np.zeros((k, k), int)
    for i, a in enumerate(cols):
        for j, b in enumerate(cols):
            z = P[[a, b]].dropna()
            N[i, j] = len(z)
            if i != j and len(z) > 3:
                R[i, j], Pv[i, j] = stats.pearsonr(z[a], z[b])
    names = list(cols.values())
    pd.DataFrame(R, index=list(cols), columns=list(cols)).round(3).to_csv(OUT / "core_thickness_corr.csv")
    pd.DataFrame(N, index=list(cols), columns=list(cols)).to_csv(OUT / "core_thickness_corr_n.csv")

    cmap = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f4a3a3", "#b42a2b"])
    plt.rcParams.update({"font.family": "Arial", "font.size": 8})
    fig, ax = plt.subplots(figsize=(6.3, 5.4), dpi=300)
    M = np.where(np.tril(np.ones((k, k)), -1) > 0, R, np.nan)
    im = ax.pcolormesh(np.arange(k + 1) - 0.5, np.arange(k + 1) - 0.5, np.ma.masked_invalid(M), cmap=cmap, vmin=-1, vmax=1, edgecolors="white", linewidth=1.5)
    for i in range(k):
        for j in range(i):
            if np.isfinite(R[i, j]):
                sig = Pv[i, j] < 0.05
                ax.text(j, i, f"{R[i, j]:.2f}".replace("-", "−"), ha="center", va="center", fontsize=6.5,
                        fontweight="bold" if sig else "normal", color="white" if abs(R[i, j]) > 0.75 else "#1a1a1a")
    ax.set_xticks(range(k - 1)); ax.set_xticklabels(names[:-1], rotation=45, ha="right")
    ax.set_yticks(range(1, k)); ax.set_yticklabels(names[1:])
    ax.set_xlim(-0.5, k - 1.5); ax.set_ylim(k - 0.5, 0.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.set_label("Pearson's r"); cb.outline.set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "core_thickness_corr.png", facecolor="white"); plt.close(fig)
    print("\nMatrica (n paneļu min/max):", N[np.tril_indices(k, -1)].min(), N[np.tril_indices(k, -1)].max())
    print(pd.DataFrame(R, index=list(cols), columns=list(cols)).round(2).to_string())


if __name__ == "__main__":
    main()
