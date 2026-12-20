"""Instron Bluehill (*.is_flex_Results.csv un *.is_flex_RawData/Specimen_RawData_N.csv) lasīšana."""
from __future__ import annotations

import io
import re
from pathlib import Path

import pandas as pd

_STAT_ROWS = {"Mean", "Standard Deviation", "Median", "Minimum", "Maximum",
              "Coefficient of Variation", "Range", "Mean + 2 SD", "Mean - 2 SD"}

_RESULT_COLS = {
    "Specimen label": "specimen",
    "Maximum Load": "Fmax_N",
    "Flexure extension at Maximum Flexure load": "ext_at_Fmax_mm",
    "Maximum Flexure stress": "MOR_MPa",
    "Flexure strain at Maximum Flexure stress": "strain_at_MOR",
    "Modulus (Automatic Young's)": "E_auto_GPa",
    "Width": "b_mm",
    "Thickness": "t_mm",
}


def _unexcel_label(s):
    """Excel pārvērš '2.2E-1' par '2.20E-01' — atjauno sākotnējo apzīmējumu."""
    if not isinstance(s, str):
        return s
    m = re.fullmatch(r'"?(\d)\.(\d)0E-0(\d)"?', s.strip())
    return f"{m[1]}.{m[2]}E-{m[3]}" if m else s


def read_results(path: Path) -> pd.DataFrame:
    """Viena testa sesijas rezultātu tabula; statistikas rindas izmestas."""
    text = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    start = next(i for i, ln in enumerate(text) if "Specimen label" in ln)
    sep = ";" if text[start].count(";") >= text[start].count(",") else ","   # Excel pārsaglabāts -> ','
    header = text[start]
    if header.startswith("Specimen label"):          # 18.02: nav tukšās 1. kolonnas
        header = sep + header
    body = [header] + text[start + 2:]               # izlaiž vienību rindu
    df = pd.read_csv(io.StringIO("\n".join(body)), sep=sep, dtype=str)
    df = df.rename(columns={df.columns[0]: "row"})
    df["Specimen label"] = df["Specimen label"].map(_unexcel_label)
    df = df[df["row"].notna() & ~df["row"].isin(_STAT_ROWS)]
    df = df[df["row"].str.strip().str.isdigit()]
    df = df.rename(columns=_RESULT_COLS)
    keep = ["row"] + [c for c in _RESULT_COLS.values() if c in df.columns]
    df = df[keep].copy()
    df["specimen"] = df["specimen"].str.strip().str.strip('"')
    for c in keep[2:]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["row"] = df["row"].astype(int)
    df["source"] = str(path)
    return df.reset_index(drop=True)


def read_raw(path: Path) -> pd.DataFrame:
    """Specimen_RawData_N.csv -> kolonnas time_s, load_N, ext_mm, stress_MPa, strain."""
    head = Path(path).read_text(encoding="utf-8", errors="replace").split("\n", 1)[0]
    sep = ";" if head.count(";") >= head.count(",") else ","      # 17.02 2. fails pārsaglabāts ar ','
    df = pd.read_csv(path, sep=sep, skiprows=[1], encoding="utf-8", encoding_errors="replace")
    ren = {"Time": "time_s", "Load": "load_N", "Flexure extension": "ext_mm",
           "Flexure stress": "stress_MPa", "Flexure strain": "strain"}
    df = df.rename(columns={k: v for k, v in ren.items() if k in df.columns})
    return df.apply(pd.to_numeric, errors="coerce").dropna(how="all")


def raw_files(results_csv: Path) -> dict[int, Path]:
    """Rezultātu rindas Nr. -> atbilstošais RawData fails."""
    folder = Path(str(results_csv).replace("_Results.csv", "_RawData"))
    out = {}
    for p in folder.glob("Specimen_RawData_*.csv"):
        out[int(p.stem.rsplit("_", 1)[1])] = p
    return out
