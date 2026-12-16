"""4. solis: mazas tabulas situācijas pārskatam (grafiskajai atskaitei) -> outputs/report/*.csv

Izmanto 01–03 soļu izvadi (palaid tos vispirms, ar E:\\ mapēm, ja pieejamas).
Polytec E_D pēc ASTM E1876 šeit apzināti netiek rādīts: sendvičiem (slāņaina uzbūve, bīde)
viendabīgas sijas formula nav korekta — tiek rādītas modu frekvences un f2/f1 attiecība.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sandwich.config import OUTPUT_DIR, SESSION_SPAN_MM, SPAN_MM, SPECIMEN_SPAN_MM, UNCONFIRMED  # noqa: E402
from sandwich import naming  # noqa: E402

OUT = OUTPUT_DIR / "report"
REGISTRY = ROOT / "registry" / "paraugu_registrs.xlsx"
PLY, FAB = "bērza saplāksnis", "auduma segums"
SERIES = {  # reģistra sērija -> (grupa, nosaukums atskaitē)
    "2.x-5": (f"Apse + {PLY}", "Apse 5 mm"), "2.x-7.5": (f"Apse + {PLY}", "Apse 7.5 mm"),
    "2.x-10": (f"Apse + {PLY}", "Apse 10 mm"), "1.x-FF-10": (f"Apse + {PLY}", "Apse 10 mm · 3× līmes papīrs (FF)"),
    "1.x-X-10": (f"Apse + {PLY}", "Apse 10 mm · šķidrā līme (X)"), "P-A": (f"Papele + {PLY}", "Papele 7 mm (P1–P4)"),
    "SW": (f"Balsa + {PLY}", "Balsa 6 mm (SW)"), "Balsa-B1": (f"Balsa + {PLY}", "Balsa 6 mm (B1)"),
    "1L10": (f"Apse + {FAB}", "1L10"), "M": (f"Apse + {FAB}", "M"), "UK-L-5": (f"Apse + {FAB}", "UK-L 5 mm"),
    "UK-L-7.5": (f"Apse + {FAB}", "UK-L 7.5 mm"), "P-5": (f"Apse + {FAB}", "P-5 (indikatīvi)"),
    "P-7.5": (f"Apse + {FAB}", "P-7.5 (indikatīvi)"), "Ozols": ("Ozols", "Ozols")}


def load_registry() -> dict[str, tuple[str, float | None, float | None]]:
    """Parauga ID -> (sērija, b, t) no reģistra."""
    ws = openpyxl.load_workbook(REGISTRY, data_only=True)["Paraugi"]
    return {r[0]: (r[3], r[12], r[13]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}


REG = load_registry()
EXCLUDED = r"^UK-L"     # izcelsme nav droši zināma — nelieto analīzē (reģistrā "izslēgts no analīzes")


def read_mac() -> pd.DataFrame:
    df = pd.read_csv(OUTPUT_DIR / "svd_mac.csv")
    return df[~df["specimen"].astype(str).str.contains(EXCLUDED)]


def series_of(spec: str, session: str | None = None) -> tuple[str, str]:
    cid = spec if spec in REG else naming.canonical_id(spec, session)[0]
    key = REG[cid][0] if cid in REG else None
    if key is None:                                   # panelis, kas reģistrā ir tikai ar atkārtojumu
        key = next((v[0] for k, v in REG.items() if k.startswith(cid + "-")), None)
    return SERIES.get(key, ("Cits", "Cits"))


def static_table() -> pd.DataFrame:
    """Visi 4-punktu lieces testi vienādi: izmēri no reģistra, sesijas laidums, Metrum piesaiste pēc kanoniskā ID."""
    df = pd.read_csv(OUTPUT_DIR / "static_bending.csv")
    noname = df["specimen"].isna() & (df["session"] == "2026-01-22") & df["Fmax_N"].between(1252, 1253)
    df.loc[noname, "specimen_id"] = "2.2-A-5-5-1 kluda"          # Instron rinda bez nosaukuma (Metrum 1253.6 N)
    df = df[df["specimen_id"].notna() & (df["specimen_id"] != "nan")].copy()
    df["id"] = [naming.canonical_id(s)[0] for s in df["specimen_id"]]
    df = df.sort_values("Fmax_N").drop_duplicates(["session", "id"], keep="last").drop(columns=["EI_Nmm2", "r2"])

    met = pd.read_csv(OUTPUT_DIR / "metrum_EI.csv")
    met = met[met["specimen_id"].notna() & (met["Fmax_N"] > 5)].copy()    # 2.2E-22 nav slogots
    met["id"] = [naming.canonical_id(s)[0] for s in met["specimen_id"]]
    met = met.drop_duplicates(["session", "id"], keep="last")[["session", "id", "EI_Nmm2", "r2", "Fmax_N"]]
    df = df.merge(met.rename(columns={"Fmax_N": "Fmax_metrum"}), on=["session", "id"], how="left")
    bad = df["Fmax_metrum"].notna() & ((df["Fmax_metrum"] / df["Fmax_N"] - 1).abs() > 0.05)
    if bad.any():
        print("Fmax nesakrīt Instron / Metrum:\n", df.loc[bad, ["session", "id", "Fmax_N", "Fmax_metrum"]])

    miss = [i for i in df["id"] if i not in REG or not REG[i][1] or not REG[i][2]]
    if miss:
        raise SystemExit(f"nav izmēru reģistrā: {miss}")
    b = np.array([REG[i][1] for i in df["id"]], float)
    t = np.array([REG[i][2] for i in df["id"]], float)
    df["span_mm"] = df["id"].map(SPECIMEN_SPAN_MM).fillna(df["session"].map(SESSION_SPAN_MM)).fillna(SPAN_MM)
    f3 = (df["span_mm"] / SPAN_MM) ** 3
    df["MOR_MPa"] = df["Fmax_N"] * df["span_mm"] / (b * t ** 2)
    df["E_S_GPa"] = df["E_auto_GPa"] * df["b_mm"] * df["t_mm"] ** 3 / (b * t ** 3) * f3
    df["E_DIC_GPa"] = 12 * df["EI_Nmm2"] / (b * t ** 3) / 1e3 * f3
    fam_ser = df["id"].map(series_of)
    df["family"] = [f for f, _ in fam_ser]
    df["series"] = [s for _, s in fam_ser]
    df.loc[~(df["r2"] >= 0.99), "E_DIC_GPa"] = np.nan          # DIC līkne nav lineāra vai nav faila; R_m un E_S der
    df["quality"] = np.where(df["id"].str.startswith("P-"), "indikatīvs", np.where(df["id"].isin(UNCONFIRMED), "jāpārbauda", "derīgs"))
    df = df.rename(columns={"id": "specimen", "specimen": "file_name", "E_auto_GPa": "E_instron_GPa"})
    df = df.sort_values(["session", "specimen"])
    df[["session", "specimen", "span_mm", "Fmax_N", "E_instron_GPa", "b_mm", "t_mm", "EI_Nmm2", "r2", "quality"]].to_csv(
        OUTPUT_DIR / "static_inputs.csv", index=False)             # ievade reģistra lapai 'Statika'
    out = df[["session", "specimen", "family", "series", "span_mm", "Fmax_N", "MOR_MPa", "E_S_GPa", "E_DIC_GPa", "r2",
              "quality"]]
    return out.round({"Fmax_N": 1, "MOR_MPa": 2, "E_S_GPa": 2, "E_DIC_GPa": 2, "r2": 4})


def static_summary(st: pd.DataFrame) -> pd.DataFrame:
    """Vidējais ± standartnovirze pa sērijām; 'jāpārbauda' testi nav iekļauti."""
    rows = []
    st = st[st["quality"] != "jāpārbauda"].copy()
    st.loc[st["specimen"].str.startswith("P-5-"), ["E_S_GPa", "E_DIC_GPa"]] = np.nan   # Fmax ≈ 10 N, E nav nosakāms
    for ser, g in st.groupby("series"):
        e = g["E_DIC_GPa"].dropna()
        ms = lambda s, d: f"{s.mean():.{d}f} ± {s.std():.{d}f}" if s.notna().sum() > 1 else "—"  # noqa: E731
        rows.append({"series": ser, "n": len(g), "Rm": ms(g["MOR_MPa"], 1),
                     "ES": ms(g["E_S_GPa"], 1), "EDIC": ms(e, 1), "n_dic": len(e),
                     "note": "indikatīvi" if (g["quality"] == "indikatīvs").all() else
                     (f"laidums {g['span_mm'].iloc[0]:.0f} mm" if (g["span_mm"] != SPAN_MM).all() else
                      "2 sijām laidums 150 mm" if (g["span_mm"] != SPAN_MM).any() else ""),
                     "sort": g["MOR_MPa"].mean()})
    return pd.DataFrame(rows).sort_values("sort", ascending=False).drop(columns="sort")


def mac_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = read_mac()
    d = df[df["best"].notna() & df["expected"].notna()].copy()
    d["group"] = np.where(d["file"].str.contains("07.01.2026|torx", regex=True), "07.01 / A-B paneļi",
                          "2026. g. sijas")
    lab = {"B1": "x — 1. liece", "B2": "xx — 2. liece", "B3": "xxx — 3. liece", "B4": "xxxx — 4. liece",
           "T1": "v — 1. vērpe", "T2": "vv — 2. vērpe", "T3": "vvv — 3. vērpe"}
    d["mode"] = d["expected"].map(lambda e: "h — liece pa platumu" if str(e).startswith("perp") else lab.get(e, e))
    d["MAC"] = np.where(d["expected"].str.startswith("perp"), d.get("MAC_W1"),
                        [r.get(f"MAC_{r['expected']}", np.nan) for _, r in d.iterrows()])
    beams = d[d["group"] == "2026. g. sijas"]
    order = list(lab.values()) + ["h — liece pa platumu"]
    summ = (beams.groupby("mode")["MAC"]
            .agg(n="size", MAC_median="median", n_strong=lambda s: int((s >= 0.8).sum()))
            .reindex(order).dropna(subset=["n"]).reset_index())
    summ["share_strong"] = (summ["n_strong"] / summ["n"]).round(3)
    summ["MAC_median"] = summ["MAC_median"].round(3)
    summ["n"] = summ["n"].astype(int)
    pts = beams[["file", "mode", "freq_Hz", "MAC"]].copy()
    pts["file"] = pts["file"].str.replace("\\", "/", regex=False).str.split("/").str[-1].str.replace(".svd", "", regex=False)
    pts["MAC"] = pts["MAC"].round(3)
    pts["freq_Hz"] = pts["freq_Hz"].round(1)
    return summ, pts


def freq_ratio() -> pd.DataFrame:
    """f2/f1 no MAC apstiprinātām B1 un B2 formām (MAC ≥ 0.8)."""
    df = read_mac()
    d = df[df["best"].isin(["B1", "B2"]) & (df["MAC_best"] >= 0.8)
           & ~df["file"].str.contains("07.01.2026|torx|balsa", regex=True)].copy()
    d["folder"] = d["file"].str.replace("\\", "/", regex=False).str.rsplit("/", n=1).str[0]
    rows = []
    for (folder, spec), g in d.groupby(["folder", "specimen"]):
        f1 = g.loc[g["best"] == "B1", "freq_Hz"].min()
        f2 = g.loc[g["best"] == "B2", "freq_Hz"].min()
        if pd.notna(f1) and pd.notna(f2) and f2 > f1:
            name = spec
            if folder.endswith("06.03.2026"):
                name = f"1L10-{spec}"           # 06.03 faili nosaukti 1..5
            fam, ser = series_of(name)
            rows.append({"specimen": name, "series": ser, "f1_Hz": round(f1, 1),
                         "f2_Hz": round(f2, 1), "ratio": round(f2 / f1, 3)})
    return pd.DataFrame(rows).sort_values(["series", "specimen"])


def coverage(static: pd.DataFrame) -> pd.DataFrame:
    inv = pd.read_csv(OUTPUT_DIR / "inventory.csv")
    mac = read_mac()
    pol = mac[mac["specimen"].notna()].copy()
    pol["specimen"] = [naming.canonical_id(f"1L10-{s}" if str(f).split("06.03.2026")[1:] and len(str(s)) == 1 else s)[0]
                       for s, f in zip(pol["specimen"], pol["file"])]
    pol_ser = pol["specimen"].map(lambda s: series_of(s)[1])
    met = static.dropna(subset=["E_DIC_GPa"])
    rows = []
    for ser in sorted(set(pol_ser) | set(static["series"])):
        rows.append({
            "series": ser,
            "polytec": int(pol.loc[pol_ser == ser, "specimen"].nunique()),
            "instron": int(static.loc[static["series"] == ser, "specimen"].nunique()),
            "metrum": int(met.loc[met["series"] == ser, "specimen"].nunique()),
        })
    cov = pd.DataFrame(rows)
    return cov[(cov[["polytec", "instron", "metrum"]].sum(axis=1) > 0) & (cov["series"] != "Cits")]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    st = static_table(); st.to_csv(OUT / "static_bending.csv", index=False)
    ss = static_summary(st); ss.to_csv(OUT / "static_summary.csv", index=False); print(ss.to_string(index=False))
    summ, pts = mac_tables(); summ.to_csv(OUT / "mac_summary.csv", index=False); pts.to_csv(OUT / "mac_points.csv", index=False)
    fr = freq_ratio(); fr.to_csv(OUT / "freq_ratio.csv", index=False)
    cov = coverage(st); cov.to_csv(OUT / "coverage.csv", index=False)
    for n in ["static_bending", "mac_summary", "mac_points", "freq_ratio", "coverage"]:
        print(n, len(pd.read_csv(OUT / f"{n}.csv")))
    print(summ.to_string(index=False)); print(fr.to_string(index=False)); print(cov.to_string(index=False))


if __name__ == "__main__":
    main()
