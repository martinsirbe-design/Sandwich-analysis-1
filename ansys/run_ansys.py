"""Palaiž ansys/sandwich_4pt.inp visām saplākšņa sērijām un salīdzina ar mērījumiem -> outputs/ansys/.

Katrai sērijai: kubiņi blakus (GLUED=0) un salīmēti (GLUED=1). Vajadzīga Ansys licence (RTU tīkls vai VPN).
"""
import os
import subprocess
import sys
from pathlib import Path

import openpyxl
import pandas as pd
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "outputs" / "ansys"
EXE = Path(os.environ.get("ANSYS231_DIR", r"C:\Program Files\ANSYS Inc\v231\ANSYS")) / "bin" / "winx64" / "ANSYS231.exe"

# Serdes konstantes: EL, MPa; ER/EL, ET/EL, GLR/EL, GLT/EL (Wood Handbook, 5. nod.; apsei un papelei Cottonwood)
POP, BAL = (0.083, 0.047, 0.076, 0.052), (0.046, 0.015, 0.054, 0.037)
CORE = {"apse": (10000, *POP), "papele": (10000, *POP), "balsa": (3400, *BAL)}
# sērija: serde, kubiņš gar siju mm, frekvenču testu sijas garums mm, izmērītās f1 un f2, Hz (svd_mac.csv, MAC > 0.8)
SERIES = {
    "2.x-5": ("apse", 40, 236.6, 877.9, 2253.5), "2.x-7.5": ("apse", 40, 236.0, 999.2, 2527.5), "2.x-10": ("apse", 40, 231.7, 1272.0, 3111.7),
    "1.x-X-10": ("apse", 40, 394.5, 407.5, 1064.8), "1.x-FF-10": ("apse", 40, 393.0, 455.0, None),
    "SW": ("balsa", 50, 184.2, 1656.3, 3664.1), "P-A": ("papele", 40, 274.3, 777.5, 2000.0),
}


def run(name: str, **p) -> pd.Series:
    d = WORK / name
    d.mkdir(parents=True, exist_ok=True)
    for f in ("result.csv", "path.csv"):
        (d / f).unlink(missing_ok=True)
    (d / "params.inp").write_text("\n".join(f"{k}={v}" for k, v in p.items()) + "\n", encoding="ascii")
    subprocess.run([str(EXE), "-b", "-np", "2", "-j", "sw", "-i", str(ROOT / "ansys" / "sandwich_4pt.inp"), "-o", "sw.out"],
                   cwd=d, timeout=900, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not (d / "result.csv").exists():
        sys.exit(f"{name}: nav rezultāta, sk. {d / 'sw.out'}")
    for f in d.glob("sw*.*"):
        if f.suffix not in (".out", ".png", ".err"):
            f.unlink()
    return pd.read_csv(d / "result.csv").iloc[0]


def publish() -> None:
    """Rezultāti atskaitei -> report/data/ansys (lai atskaiti var uzbūvēt arī bez Ansys)."""
    dst = ROOT / "report" / "data" / "ansys"
    dst.mkdir(parents=True, exist_ok=True)
    for f in ("ansys_summary.csv", "ansys_checks.csv"):
        pd.read_csv(WORK / f).round(4).to_csv(dst / f, index=False)
    a, b = (pd.read_csv(WORK / f"2.x-10_{k}" / "path.csv") for k in ("blakus", "salimeti"))
    pd.DataFrame(dict(x=a.x_mm, blakus=a.tau90_MPa, salimeti=b.tau90_MPa)).drop_duplicates("x").to_csv(dst / "path.csv", index=False)
    for i, n in enumerate(("slani", "bide", "liece")):
        im = Image.open(WORK / "2.x-10_blakus" / f"sw00{i}.png").convert("RGB")
        im = im.crop((8, 40, im.width - 70, im.height - 8)) if i == 0 else im
        im = im.crop(ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox())
        im.quantize(64).save(dst / f"{n}.png", optimize=True)


def main() -> None:
    m = pd.read_csv(ROOT / "outputs" / "layer_model.csv")
    ws = openpyxl.load_workbook(ROOT / "registry" / "paraugu_registrs.xlsx", data_only=True)["Statika pa sērijām"]
    dens = {r[0]: r[2] for r in ws.iter_rows(min_row=2, values_only=True)}
    out = []
    for s, (core, cube, lfreq, f1m, f2m) in SERIES.items():
        g = m[m["s"] == s]
        a = g.mean(numeric_only=True)
        el, rr, rt, rgr, rgt = CORE[core]
        rho = dens[s]
        base = dict(BW=round(a.b, 3), TT=round(a.t, 3), LS=a.L if a.L in (150, 180) else 180, HV=a.v, HP1=a.p * a.n1,
                    HP2=a.p * a.n2, HC=a.core, CUBE=cube, ECL=el, RR=rr, RT=rt, RGR=rgr, RGT=rgt, RHO=f"{rho:.1f}e-12")
        for glued in (0, 1):
            r = run(f"{s}_{'salimeti' if glued else 'blakus'}", LTOT=max(lfreq if lfreq < 300 else 196, base["LS"] + 8),
                    GLUED=glued, PLOTS=int(not glued), **base)
            f = r if lfreq < 300 else run(f"{s}_{'salimeti' if glued else 'blakus'}_garais", LTOT=lfreq, GLUED=glued, PLOTS=0, **base)
            out.append(dict(series=s, glued=glued, n=len(g), ES=r.E_S / 1e3, EDIC=r.E_DIC / 1e3, ES_mer=a.ES, EDIC_mer=a.EDIC,
                            SX0=r.SX0 * a.F * a.L / base["LS"] / 1000, T90=r.T90 * a.F / 1000, f1=f.F1, f2=f.F2, L_f=lfreq, f1_mer=f1m, f2_mer=f2m))
            print(out[-1], flush=True)
        if s == "2.x-10":                      # pārbaudes: smalkāks tīkls, citas šuvju vietas, mīkstāks 90° finieris
            chk = [dict(case=c, **run(f"parbaude_{c}", LTOT=lfreq, GLUED=0, PLOTS=0, **{**base, **q})) for c, q in
                   (("pamata", {}), ("smalks_tikls", {"ES": 0.175}), ("suves_nobiditas_10", {"JOFF": 10}),
                    ("suves_nobiditas_20", {"JOFF": 20}), ("serde_ECL_8000", {"ECL": 8000}))]
            pd.DataFrame(chk).to_csv(WORK / "ansys_checks.csv", index=False)
            print(pd.DataFrame(chk).to_string(), flush=True)
    pd.DataFrame(out).to_csv(WORK / "ansys_summary.csv", index=False)
    publish()


if __name__ == "__main__":
    main()
