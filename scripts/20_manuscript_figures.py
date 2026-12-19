"""20. solis: manuskripta Figure 2 un Figure 3 kā statiski PNG (Word versijai) -> report/data/paper/fig2_eta_phi.png, fig3_dyn_static.png

Figure 2: η pret φ (B1 pildīts, B2 tukšs), vienas plēves finiera sendviči (apse, balsa, papele); taisne tikai apsei,
pārtraukta ārpus apses φ diapazona. Figure 3: E_dyn pret E_DIC, bez linšķiedras un P-5/P-7.5 sērijām.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "data" / "paper"
COL = {"aspen": "#2370cd", "balsa": "#e07b39", "poplar": "#009e73"}   # papele zaļa, lai nejauktos ar melnajiem modu marķieriem
plt.rcParams.update({"font.family": "Arial", "font.size": 8})


def style(ax):
    ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#1a1a1a"); ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors="#1a1a1a", length=3, width=0.8)


def fig2():
    e = pd.read_csv(OUT / "eta_phi.csv")
    e = e[e["core"].isin(COL)].assign(phi=lambda d: d["phi"] * 100, eta=lambda d: d["eta"] * 100)
    assert len(e) == 58, len(e)
    a = e[e["core"] == "aspen"]; k, b = np.polyfit(a["phi"], a["eta"], 1); pm = a["phi"].max()
    fig, ax = plt.subplots(figsize=(3.5, 2.8), dpi=300)
    ax.plot([0, pm], [b, b + k * pm], color="#8c8c8c", lw=1.2, zorder=1)
    ax.plot([pm, 52], [b + k * pm, b + k * 52], color="#8c8c8c", lw=1.2, ls=(0, (4, 3)), zorder=1)
    for (c, m), g in e.groupby(["core", "mode"]):
        ax.scatter(g["phi"], g["eta"], s=22, marker="o", facecolor=COL[c] if m == "B1" else "white",
                   edgecolor=COL[c], linewidth=1.0, alpha=0.9, zorder=3)
    ax.set_xlim(0, 52); ax.set_ylim(0, 4)
    ax.set_xlabel("Shear share φ of the modal strain energy, %"); ax.set_ylabel("Loss factor η, %")
    style(ax)
    hs = [Line2D([], [], ls="", marker="o", color=COL[c], ms=4.5, label=c) for c in COL]
    hs += [Line2D([], [], ls="", marker="o", color="black", ms=4.5, label="1st bending"),
           Line2D([], [], ls="", marker="o", mfc="white", color="black", ms=4.5, label="2nd bending"),
           Line2D([], [], color="#8c8c8c", lw=1.2, label="aspen fit")]
    ax.legend(handles=hs, loc="upper left", frameon=False, fontsize=6.5, ncol=2, handletextpad=0.3, columnspacing=0.8)
    fig.tight_layout(); fig.savefig(OUT / "fig2_eta_phi.png", facecolor="white"); plt.close(fig)


def fig3():
    d = pd.read_csv(OUT / "dyn_vs_static.csv")
    d = d[~d["series"].isin(["1L10", "M", "P-5", "P-7.5"]) & d["E_DIC"].notna()]
    d = d[~d["specimen"].str.match(r"^2\.\d-E-[\d.]+$")]                      # garās E sijas pret pusēm nav attēlā (13 paneļi)
    assert len(d) == 29, len(d)
    same = d["kind"] == "tā pati sija"
    fig, ax = plt.subplots(figsize=(3.5, 3.2), dpi=300)
    ax.plot([8, 14], [8, 14], color="#8c8c8c", lw=1, ls=(0, (4, 3)), zorder=1)
    k = (d.loc[same, "E_dyn"] / d.loc[same, "E_DIC"]).mean()                       # vidējā nobīde tām pašām sijām (+5,9 %)
    ax.plot([8, 14 / k], [8 * k, 14], color="#2370cd", lw=1, ls=(0, (1, 2)), zorder=1)
    ax.scatter(d.loc[same, "E_DIC"], d.loc[same, "E_dyn"], s=24, color="#2370cd", edgecolor="white", linewidth=0.6, zorder=3)
    ax.scatter(d.loc[~same, "E_DIC"], d.loc[~same, "E_dyn"], s=24, facecolor="white", edgecolor="#6b6b6b", linewidth=1.0, zorder=3)
    ax.set_xlim(8, 14); ax.set_ylim(8, 14); ax.set_aspect("equal")
    ax.set_xlabel("Static modulus E$_\\mathrm{DIC}$, GPa"); ax.set_ylabel("Dynamic modulus E$_\\mathrm{dyn}$, GPa")
    style(ax); ax.grid(axis="x", color="#e6e6e6", lw=0.6)
    hs = [Line2D([], [], ls="", marker="o", color="#2370cd", ms=4.5, label="same beam in both tests"),
          Line2D([], [], ls="", marker="o", mfc="white", color="#6b6b6b", ms=4.5, label="panel vs beams cut from it"),
          Line2D([], [], color="#8c8c8c", lw=1, ls=(0, (4, 3)), label="equal values"),
          Line2D([], [], color="#2370cd", lw=1, ls=(0, (1, 2)), label=f"mean offset, +{(k - 1) * 100:.1f} %")]
    ax.legend(handles=hs, loc="lower right", frameon=False, fontsize=6.5)
    fig.tight_layout(); fig.savefig(OUT / "fig3_dyn_static.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    fig2(); fig3()
