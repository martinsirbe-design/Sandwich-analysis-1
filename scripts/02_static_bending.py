"""2. solis: statiskā 4-punktu liece — Instron rezultāti + Metrum (DIC) stingums.

Izvade:
  outputs/instron_results.csv  — visas Bluehill rezultātu tabulas vienā formā
  outputs/metrum_EI.csv        — EI un E_DIC katram Metrum CSV (Python versija .m skriptam)
  outputs/static_bending.csv   — abu apvienojums pēc parauga

Lieto: python scripts/02_static_bending.py [papildu_mape ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sandwich.config import DATA_ROOT, ensure_output  # noqa: E402
from sandwich import io_instron, io_metrum, naming  # noqa: E402

def _session(p: Path) -> str | None:
    import re
    for part in reversed(p.parts[:-1]):
        if m := re.search(r"(\d{2})\.(\d{2})\.(\d{4})", part):
            return f"{m[3]}-{m[2]}-{m[1]}"
    return None


def instron_all(roots: list[Path]) -> pd.DataFrame:
    frames = []
    for p in (q for r in roots for q in r.rglob("*.is_flex_Results.csv")):
        df = io_instron.read_results(p)
        df["session"] = _session(p)
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["specimen_id"] = df["specimen"].map(lambda s: naming.parse(s).specimen)
    # tie paši testi var būt gan OneDrive, gan E: kopijā
    df = df.drop_duplicates(subset=["session", "specimen", "Fmax_N"], keep="first")
    return df.reset_index(drop=True)


def metrum_all(roots: list[Path]) -> pd.DataFrame:
    rows, seen = [], set()
    for p in sorted(q for r in roots for q in r.rglob("*.csv")):
        if "is_flex" in str(p):
            continue
        key = (_session(p), p.name.lower())
        if key in seen:
            continue
        seen.add(key)
        try:
            df = io_metrum.read(p)
            res = io_metrum.bending_stiffness(df)
        except Exception as e:  # noqa: BLE001 — reģistrē un turpina
            res = {"error": repr(e)}
        res.update(file=str(p), session=_session(p),
                   specimen_id=naming.parse(p.stem.replace(" kluda", "")).specimen,
                   flagged=" kluda" in p.stem)
        rows.append(res)
    return pd.DataFrame(rows)


def main(roots: list[Path]) -> None:
    out = ensure_output()
    ins = instron_all(roots)
    ins.to_csv(out / "instron_results.csv", index=False, encoding="utf-8-sig")
    met = metrum_all(roots)

    # b, t no Instron rezultātiem (pēdējais ieraksts tam pašam paraugam)
    geo = ins.dropna(subset=["b_mm", "t_mm"]).drop_duplicates("specimen_id", keep="last")
    met = met.merge(geo[["specimen_id", "b_mm", "t_mm"]], on="specimen_id", how="left")
    I = met["b_mm"] * met["t_mm"] ** 3 / 12.0
    met["E_DIC_GPa"] = met["EI_Nmm2"] / I / 1e3
    met.to_csv(out / "metrum_EI.csv", index=False, encoding="utf-8-sig")

    merged = ins.merge(met[["specimen_id", "EI_Nmm2", "E_DIC_GPa", "r2", "n_lvdt"]],
                       on="specimen_id", how="left")
    merged.to_csv(out / "static_bending.csv", index=False, encoding="utf-8-sig")

    print(f"Instron: {len(ins)} rindas no {ins['source'].nunique()} sesijām")
    print(f"Metrum:  {len(met)} faili, E_DIC aprēķināts {met['E_DIC_GPa'].notna().sum()}")
    cols = ["session", "specimen_id", "Fmax_N", "MOR_MPa", "E_auto_GPa", "E_DIC_GPa", "r2"]
    with pd.option_context("display.width", 160, "display.max_rows", 200):
        print(merged[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    # papildu mapes, piem. E:\\Sandwich (17.02 un 18.02 Instron/Metrum ir tikai tur)
    main([DATA_ROOT, *[Path(a) for a in sys.argv[1:]]])
