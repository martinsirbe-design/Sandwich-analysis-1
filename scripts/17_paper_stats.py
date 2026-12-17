"""17. solis: publikācijas statistika no 16_damping.py un statikas rezultātiem -> report/data/paper/*.csv

Slāpēšanas punkts derīgs, ja pusjaudas un SDOF aproksimācijas η atšķiras ne vairāk kā 25 % (dalītas virsotnes atkrīt).
φ paraugiem bez B2 — ar sērijas mediāno κG. Ticamības intervāli korelācijām: bootstrap pa dēļa×biezuma grupām.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("damp", ROOT / "scripts" / "16_damping.py")
damp = importlib.util.module_from_spec(spec); spec.loader.exec_module(damp)
OUT = ROOT / "report" / "data" / "paper"
RNG = np.random.default_rng(1)
PLY_STD = ["2.x-5", "2.x-7.5", "2.x-10"]
CORE = {"2.x-5": "aspen", "2.x-7.5": "aspen", "2.x-10": "aspen", "1.x-FF-10": "aspen FF", "1.x-X-10": "aspen X",
        "SW": "balsa", "Balsa-B1": "balsa", "P-A": "poplar", "1L10": "aspen flax", "M": "aspen flax"}


def geom(r):
    return r["L"] / 1e3, r["b"] / 1e3, r["t"] / 1e3, r["m"] / 1e3


def welch_ratio(a, b):
    """Vidējo attiecība a/b ar 95 % TI (Velča tests logaritmos)."""
    la, lb = np.log(a), np.log(b)
    va, vb = la.var(ddof=1) / len(a), lb.var(ddof=1) / len(b)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    d, se = la.mean() - lb.mean(), np.sqrt(va + vb)
    q = stats.t.ppf(0.975, df)
    return np.exp(d), np.exp(d - q * se), np.exp(d + q * se), 2 * stats.t.sf(abs(d / se), df)


def main():
    md = pd.read_csv(OUT / "damping_modes.csv"); ds = pd.read_csv(OUT / "dynamic_stiffness.csv")
    md["core"] = md["series"].map(CORE)
    md["ok"] = (md["eta_sdof"] / md["eta"]).between(0.75, 1.25)
    ds["grp"] = ds["series"].replace({"Balsa-B1": "SW"})
    kg = ds.groupby("grp")["kG"].median()
    ds["kG_src"] = np.where(ds["kG"].notna(), "f1+f2", "sērijas mediāna")
    mass = md.drop_duplicates("specimen").set_index("specimen")["m"]
    ds["m"] = ds["specimen"].map(mass)
    Ed, phi1 = [], []
    for _, r in ds.iterrows():
        k = r["kG"] if np.isfinite(r["kG"]) else kg[r["grp"]]
        fn = lambda E: damp.timoshenko(E * 1e9, k * 1e9, *geom(r))[0][0] - r["f1"]  # noqa: E731,B023
        E = r["E_T"] if np.isfinite(r["E_T"]) else brentq(fn, 1, 60)
        Ed.append(E); phi1.append(damp.timoshenko(E * 1e9, k * 1e9, *geom(r))[1][0])
    ds["E_dyn"], ds["phi1"] = Ed, phi1
    ok = md.set_index(["specimen", "mode"])["ok"]
    for m, c in (("B1", "eta1"), ("B2", "eta2"), ("T1", "etaT1")):
        ds[c + "_ok"] = [bool(ok.get((s, m), False)) for s in ds["specimen"]]
    ds.round(5).to_csv(OUT / "specimens.csv", index=False)

    st = pd.read_csv(ROOT / "outputs/report/static_bending.csv")
    reg = pd.read_excel(ROOT / "registry/paraugu_registrs.xlsx", sheet_name="Paraugi").set_index("Parauga ID")
    st["series_id"] = st["specimen"].map(reg["Sērija"]); st["parent"] = st["specimen"].map(reg["Mātes panelis"])
    st["t"], st["rho"] = st["specimen"].map(reg["t, mm"]), st["specimen"].map(reg["ρ, kg/m³"])

    print("== Izslēgtie B1/B2/T1 punkti:", md[md["mode"].isin(["B1", "B2", "T1"]) & ~md["ok"]].groupby(["mode", "series"]).size().to_dict())
    # 1. Sēriju tabula
    g = ds.groupby("grp"); e1 = ds[ds["eta1_ok"]].groupby("grp")["eta1"]; eT = ds[ds["etaT1_ok"]].groupby("grp")["etaT1"]
    S = pd.DataFrame({"n": g.size(), "rho": g["rho"].mean(), "E_dyn": g["E_dyn"].mean(), "E_dyn_sd": g["E_dyn"].std(),
                      "kG": g["kG"].median(), "kG_sd": g["kG"].std(), "n_kG": g["kG"].count(), "eta1": e1.mean() * 100,
                      "eta1_sd": e1.std() * 100, "n1": e1.size(), "etaT1": eT.mean() * 100, "etaT1_sd": eT.std() * 100, "nT": eT.size()})
    print(S.round(3).to_string()); S.round(4).to_csv(OUT / "series_dynamic.csv")

    # 2. B1 pie līdzīga slaiduma L/t 14–16 un citi griezumi
    q = ds[ds["eta1_ok"]]
    a10 = q[(q["series"] == "2.x-10") & (q["L_t"] < 16)]; ba = q[q["grp"] == "SW"]; po = q[q["grp"] == "P-A"]
    a5 = q[(q["series"] == "2.x-5") & (q["L_t"] < 25)]
    print("balsa/apse10 L/t 14-16: n", len(ba), len(a10), "%.3f [%.3f, %.3f] p=%.3f" % welch_ratio(ba["eta1"], a10["eta1"]),
          "φ1", ba["phi1"].mean().round(3), a10["phi1"].mean().round(3), "η", ba["eta1"].mean(), a10["eta1"].mean())
    print("papele, L/t ~20.6:", po["eta1"].tolist(), "apse5 L/t~21.5:", a5["eta1"].mean(), a5["eta1"].std(), len(a5))
    pan = a10[a10["b"] > 60]; print("tikai paneļi apse10:", pan["eta1"].tolist(), "%.3f [%.3f, %.3f] p=%.3f" % welch_ratio(ba["eta1"], pan["eta1"]))
    X = q[q["grp"] == "1.x-X-10"]; F = q[q["grp"] == "1.x-FF-10"]
    print("X", X[["specimen", "L_t", "eta1"]].values.tolist(), "FF", F[["specimen", "L_t", "eta1"]].values.tolist())
    lng = q[(q["series"] == "2.x-10") & (q["L_t"] > 20)]; print("apse10 garās:", lng["eta1"].tolist())

    # 3. η pret bīdes enerģijas daļu φ (B1 un B2)
    pts = pd.concat([ds[ds["eta1_ok"]].assign(mode="B1", phi=lambda d: d["phi1"], eta=lambda d: d["eta1"], f=lambda d: d["f1"]),
                     ds[ds["eta2_ok"] & ds["phi2"].notna()].assign(mode="B2", phi=lambda d: d["phi2"], eta=lambda d: d["eta2"], f=lambda d: d["f2"])])
    pts["core"] = pts["series"].map(CORE)
    pts[["specimen", "series", "core", "mode", "f", "phi", "eta"]].round(5).to_csv(OUT / "eta_phi.csv", index=False)
    def line(d, nm):
        r = stats.linregress(d["phi"], d["eta"]); c = stats.t.ppf(0.975, len(d) - 2)
        print(f"{nm}: n={len(d)} η0={r.intercept*100:.3f}% slope={r.slope*100:.2f} ±{c*r.stderr*100:.2f}  ηs={100*(r.intercept+r.slope):.2f}% R²={r.rvalue**2:.2f}"); return r
    A = pts[pts["series"].isin(PLY_STD)]; B = pts[pts["core"] == "balsa"]
    ra = line(A, "apse std"); line(A[A["mode"] == "B1"], "apse std B1"); line(pts[pts["core"].isin(["aspen", "balsa", "poplar"])], "visas koksnes serdes std līme")
    line(pd.concat([A, B]), "apse+balsa"); line(pts[pts["core"] == "aspen X"], "X"); 
    B = B.assign(pred=ra.intercept + ra.slope * B["phi"]); print(B[["specimen", "mode", "phi", "eta", "pred", "f"]].round(4).to_string())
    for nm, d in (("φ .16-.24 apse", A[A["phi"].between(.16, .24)]), ("φ .16-.24 balsa", B[B["phi"].between(.16, .24)])):
        print(nm, len(d), d["eta"].mean().round(5), d["eta"].std().round(5), d["f"].min(), d["f"].max())
    w = welch_ratio(B[B["phi"].between(.16, .24)]["eta"], A[A["phi"].between(.16, .24)]["eta"]); print("balsa/apse pie φ≈0.2: %.2f [%.2f, %.2f] p=%.2f" % w)
    # frekvences pret φ ietekme apsei
    import numpy.linalg as la
    Z = np.c_[np.ones(len(A)), A["phi"], np.log(A["f"])]; be = la.lstsq(Z, A["eta"], rcond=None)[0]
    res = A["eta"] - Z @ be; s2 = res @ res / (len(A) - 3); se = np.sqrt(np.diag(s2 * la.inv(Z.T @ Z))); print("η~φ+ln f: t =", (be / se).round(2))

    # 4. Dinamika pret statiku vienam un tam pašam materiālam
    rows = []
    for _, r in ds.iterrows():
        s = st[st["specimen"] == r["specimen"]]; kind = "tā pati sija"
        if s.empty:
            s = st[st["parent"] == r["specimen"]]; kind = "izgrieztas sijas"
        if s.empty or r["grp"] in ("UK-L-5",) or not np.isfinite(s["E_DIC_GPa"].mean()):
            continue
        t, L = s["t"].mean(), s["span_mm"].mean(); k = r["kG"] if np.isfinite(r["kG"]) else kg[r["grp"]]
        rows.append({"specimen": r["specimen"], "series": r["series"], "kind": kind, "n_static": len(s), "E_dyn": r["E_dyn"], "E_EB": r["E_EB"],
                     "E_DIC": s["E_DIC_GPa"].mean(), "E_S": s["E_S_GPa"].mean(), "Rm": s["MOR_MPa"].mean(),
                     "E_S_pred": r["E_dyn"] / (1 + 1296 / 138 / 12 * r["E_dyn"] / k * (t / L) ** 2)})
    P = pd.DataFrame(rows); P.round(4).to_csv(OUT / "dyn_vs_static.csv", index=False); print(P.round(2).to_string())
    def agree(x, y, nm):
        d = (x / y - 1) * 100; r = stats.pearsonr(x, y)[0]
        ccc = 2 * np.cov(x, y)[0, 1] / (x.var() + y.var() + (x.mean() - y.mean()) ** 2)
        print(f"{nm}: n={len(x)} nobīde {d.mean():.1f}% SD {d.std():.1f} LoA [{d.mean()-1.96*d.std():.0f}, {d.mean()+1.96*d.std():.0f}] r={r:.3f} CCC={ccc:.3f} MAE {d.abs().mean():.1f}")
    ply = P[~P["series"].isin(["1L10", "M", "P-5", "P-7.5"])]
    for nm, d in (("saplāksnis visi", ply), ("tā pati sija saplāksnis", ply[ply["kind"] == "tā pati sija"]), ("1L10", P[P["series"] == "1L10"]), ("M", P[P["series"] == "M"])):
        if len(d) > 2:
            agree(d["E_dyn"], d["E_DIC"], nm + " E_dyn/E_DIC"); agree(d["E_EB"], d["E_DIC"], nm + " E_EB/E_DIC"); agree(d["E_S_pred"], d["E_S"], nm + " E_S prognoze/mērīts")

    # 5. Korelācijas ar η_B1
    def corr(d, cols, nm):
        cl = d["specimen"].str.extract(r"^(\d\.\d)")[0] + d["series"]; ids = cl.unique(); out = []
        for c in cols:
            z = d[[c, "eta1"]].dropna(); r, p = stats.pearsonr(z[c], z["eta1"]); rs = stats.spearmanr(z[c], z["eta1"])[0]; bs = []
            for _ in range(2000):
                i = np.concatenate([np.flatnonzero(cl.values == k) for k in RNG.choice(ids, len(ids))]); w = d.iloc[i][[c, "eta1"]].dropna()
                if w[c].nunique() > 2: bs.append(np.corrcoef(w[c], w["eta1"])[0, 1])
            lo, hi = np.percentile(bs, [2.5, 97.5]); out.append([nm, c, len(z), r, lo, hi, p, rs])
        return pd.DataFrame(out, columns=["set", "var", "n", "r", "lo", "hi", "p", "rho_s"])
    ds["E_rho"] = ds["E_dyn"] / ds["rho"] * 1e3; ds["kG_rho"] = ds["kG"] / ds["rho"] * 1e3
    q = ds[ds["eta1_ok"]].reset_index(drop=True); cols = ["rho", "t", "L_t", "f1", "phi1", "E_dyn", "E_rho", "kG"]
    C = pd.concat([corr(q[q["series"].isin(PLY_STD)].reset_index(drop=True), cols, "apse std"),
                   corr(q[q["series"].isin(PLY_STD + ["1.x-FF-10", "1.x-X-10"])].reset_index(drop=True), cols, "apse std+FF+X"),
                   corr(q[q["grp"].isin(PLY_STD + ["SW", "P-A"])].assign(specimen=lambda d: np.where(d["specimen"].str.match(r"\d\.\d"), d["specimen"], "9.9")).reset_index(drop=True), cols, "apse+balsa+papele std")])
    print(C.round(3).to_string()); C.round(4).to_csv(OUT / "correlations.csv", index=False)
    # frekvenču soļa ietekme ir pārbaudīta tekstā: tie paši paraugi ar diviem df


if __name__ == "__main__":
    main()
