"""18. solis: mūsu slāpēšanas rezultāti pret publicētiem balsas datiem -> report/data/paper/literature_check.csv

Monti u. c. (2017), Composites Part B 110, 18. vienādojums: balsas (150 kg/m³) bīdes zudumu koeficients
η_c = 0.3403·f^-0.301 (f, Hz). Nav pielāgots mūsu datiem, tāpēc der kā neatkarīga pārbaude.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

OUT = Path(__file__).resolve().parents[1] / "report" / "data" / "paper"
monti = lambda f: 0.3403 * f**-0.301  # noqa: E731
PLY = ["2.x-5", "2.x-7.5", "2.x-10"]


def ratio(a, b, conf):
    la, lb = np.log(a), np.log(b); va, vb = la.var(ddof=1) / len(a), lb.var(ddof=1) / len(b)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1)); d = la.mean() - lb.mean()
    q = stats.t.ppf((1 + conf) / 2, df) * np.sqrt(va + vb)
    return np.exp([d, d - q, d + q]).round(3)


d = pd.read_csv(OUT / "eta_phi.csv")
A, B = d[d["series"].isin(PLY)], d[d["core"] == "balsa"].copy()

# 1. Balsas sijas: η_b no apses (aspen-only fit), bīdes daļa no Monti
r = stats.linregress(A["phi"], A["eta"]); eb = r.intercept
B["eta_s_monti"] = monti(B["f"]); B["pred"] = (1 - B["phi"]) * eb + B["phi"] * B["eta_s_monti"]
B["meas_over_pred"] = B["eta"] / B["pred"]
print("η_b apse = %.4f" % eb); print(B.round(4).to_string()); print(B.groupby("mode")[["eta", "pred", "eta_s_monti", "meas_over_pred"]].mean().round(4))
B.round(5).to_csv(OUT / "literature_check.csv", index=False)

# 2. Apse ar frekvences atkarīgu η_s (Monti slīpums, amplitūda brīva)
z = monti(A["f"]); X = np.c_[1 - A["phi"], A["phi"] * z]; c, *_ = np.linalg.lstsq(X, A["eta"], rcond=None)
res = A["eta"] - X @ c
print("apse: η_b=%.4f, bīdes amplitūda pret Monti balsu ×%.2f, R²=%.2f (nemainīgs η_s: %.2f)" % (*c, 1 - res.var() / A["eta"].var(), r.rvalue**2))

# 3. Vienāda φ (0,16–0,24): attiecība bez un ar pārrēķinu uz 2 kHz pēc Monti slīpuma (tikai bīdes daļai)
a, b = (q[q["phi"].between(.16, .24)] for q in (A, B))
corr = lambda q: q["eta"] + q["phi"] * 0.051 * ((2000 / q["f"]) ** -0.301 - 1)  # noqa: E731
for nm, x, y in (("bez korekcijas", b["eta"], a["eta"]), ("uz 2 kHz", corr(b), corr(a))):
    print(nm, "balsa/apse: 95 %", ratio(x, y, .95), "90 %", ratio(x, y, .90))
