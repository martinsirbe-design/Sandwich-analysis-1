"""23. solis: neapstrādāto datu eksports deponēšanai (DataverseLV), papildus 22. soļa rezultātu failiem.

Divi CSV faili mapē report/export_reports/ (UTF-8, komats, viena galvenes rinda, vienāds kolonnu skaits):
  static_bending_raw_data.csv  — 4 punktu liece: Instron 3000 (laiks, slodze, traverses pārvietojums) un
                                 iMetrum DIC (laiks, slodze, 11 virtuālo LVDT izlieces tīrās lieces zonā)
                                 vienā failā, rindas atšķir kolonna `source`; paraugi kā static_bending_results.csv
  dynamic_LDV_FFT_spectra.csv  — LDV FFT ātruma amplitūdas spektrs tam mērījumam, no kura noteikta katra forma
                                 (B1, B2, T1); paraugi kā dynamic_LDV_results.csv

Instron un iMetrum laiks nav sinhronizēts — katram avotam savs t = 0. 31–33 LVDT failiem eksportē vidējos 11
(tīrās lieces zona, kā E_DIC aprēķinā); rindas ar 'Invalid' izlaistas (kā io_metrum.read).
iMetrum dati tikai sijām ar publicētu E_DIC; Instron raw fails pārbaudīts pret F_max (±1 %).
Vajag ārējo disku E: (17.–18.02 statika, balsas B1 spektri). Ja kāds fails nav pieejams, nekas netiek rakstīts.

Lieto: python scripts/23_export_raw.py   (pēc 22_export_reports.py)
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sandwich import io_instron, io_metrum, naming  # noqa: E402
from sandwich.config import DATA_ROOT, OUTPUT_DIR  # noqa: E402
from sandwich.io_polytec import read_spectra  # noqa: E402

OUT = ROOT / "report" / "export_reports"
_spec = importlib.util.spec_from_file_location("exp22", ROOT / "scripts" / "22_export_reports.py")
exp22 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(exp22)
BALSA = Path("E:/Polytec/Sandwich/balsa 26.06.25/Dati.xlsx")
N_LVDT = 11


def _ids(s: pd.Series) -> list:
    return [naming.canonical_id(x)[0] if isinstance(x, str) else None for x in s]


def static_raw(missing: list[str]) -> pd.DataFrame:
    ex = pd.read_csv(OUT / "static_bending_results.csv")
    ins = pd.read_csv(OUTPUT_DIR / "instron_results.csv")
    ins["id"] = _ids(ins["specimen_id"])
    met = pd.read_csv(OUTPUT_DIR / "metrum_EI.csv")
    met = met[met["Fmax_N"] > 5].copy()                        # 2.2E-22 nav slogots
    met["id"] = _ids(met["specimen_id"])
    met = met.drop_duplicates(["session", "id"], keep="last")    # kā 04_report_data.py

    frames = []
    for _, r in ex.iterrows():
        meta = {"specimen": r["specimen"], "series": r["series"], "test_date": r["test_date"]}
        # Instron: pēc ID un sesijas; rinda bez nosaukuma (2.2-A5-5-1) — pēc Fmax
        a = ins[(ins["session"] == r["test_date"]) & (ins["id"] == r["specimen"])]
        if a.empty:
            a = ins[(ins["session"] == r["test_date"]) & ((ins["Fmax_N"] - r["F_max_N"]).abs() < 0.5)]
        raw = None
        if len(a):
            a = a.iloc[[int((a["Fmax_N"] - r["F_max_N"]).abs().argmin())]]
            res = Path(a["source"].iloc[0])
            files = io_instron.raw_files(res) or {int(q.stem.rsplit("_", 1)[1]): q        # 17.02: mape 'RawData'
                                                  for q in (res.parent / "RawData").glob("Specimen_RawData_*.csv")}
            raw = files.get(int(a["row"].iloc[0]))
        d = io_instron.read_raw(raw) if raw is not None else None
        if d is None or abs(d["load_N"].abs().max() / r["F_max_N"] - 1) > 0.01:      # faila un rezultātu rindas atbilstība
            missing.append(f"Instron {r['specimen']} {r['test_date']}: {raw}")
        else:
            frames.append(pd.DataFrame({**meta, "source": "Instron", "time_s": d["time_s"], "load_N": d["load_N"],
                                        "crosshead_extension_mm": d["ext_mm"]}))
        # iMetrum
        # tikai sijām ar publicētu E_DIC (r² ≥ 0.99); citur DIC dati netika izmantoti
        if pd.isna(r["E_DIC_GPa"]):
            continue
        m = met[(met["session"] == r["test_date"]) & (met["id"] == r["specimen"])]
        if m.empty:
            missing.append(f"iMetrum {r['specimen']} {r['test_date']}")
            continue
        p = Path(m["file"].iloc[0])
        if not p.exists():
            missing.append(f"iMetrum {r['specimen']} {r['test_date']}: {p}")
            continue
        d = io_metrum.read(p)
        lv = io_metrum.pure_bending_lvdts([c for c in d.columns if c.startswith("LVDT")])
        assert len(lv) == N_LVDT, (p, len(lv))
        f = pd.DataFrame({**meta, "source": "iMetrum", "time_s": d["time_s"], "load_N": d["load_N"]})
        for k, c in enumerate(lv, 1):
            f[f"LVDT_{k}_mm"] = d[c].to_numpy()
        frames.append(f)
    cols = ["specimen", "series", "test_date", "source", "time_s", "load_N", "crosshead_extension_mm"] + \
        [f"LVDT_{k}_mm" for k in range(1, N_LVDT + 1)]
    return pd.concat(frames, ignore_index=True).reindex(columns=cols) if frames else pd.DataFrame(columns=cols)


def ldv_fft(missing: list[str]) -> pd.DataFrame:
    dyn = pd.read_csv(OUT / "dynamic_LDV_results.csv")
    md = pd.read_csv(ROOT / "report/data/paper/damping_modes.csv")
    md = md[md["specimen"].isin(dyn["specimen"]) & md["mode"].isin(["B1", "B2", "T1"])]
    md["series_out"] = md["series"].map(exp22.DYN_SERIES)
    frames = []
    for tag, g in md.groupby("session"):
        path = BALSA if tag == "balsa 2025" else DATA_ROOT / tag
        if not path.exists():
            missing += [f"LDV {s} {mo}: {path}" for s, mo in zip(g["specimen"], g["mode"])]
            continue
        sp = read_spectra(path)
        for _, r in g.iterrows():
            f, v = sp[r["spectrum"]]
            frames.append(pd.DataFrame({"specimen": r["specimen"], "series": r["series_out"], "mode": r["mode"],
                                        "f_mode_Hz": round(r["f_Hz"], 2), "frequency_Hz": f,
                                        "velocity_magnitude_m_s": v}))
    out = pd.concat(frames, ignore_index=True)
    order = {s: i for i, s in enumerate(exp22.ORDER)}
    out["_o"] = out["series"].map(order)
    return out.sort_values(["_o", "specimen", "mode", "frequency_Hz"], kind="stable").drop(columns="_o")


def main() -> None:
    missing: list[str] = []
    st = static_raw(missing)
    ff = ldv_fft(missing)
    print(f"statika: {st['specimen'].nunique()} sijas, {len(st)} rindas "
          f"(Instron {st['source'].eq('Instron').sum()}, iMetrum {st['source'].eq('iMetrum').sum()})")
    print(f"LDV: {ff.groupby(['specimen', 'mode']).ngroups} spektri, {ff['specimen'].nunique()} paraugi, {len(ff)} rindas")
    if missing:
        print("\nNAV PIEEJAMS — faili netiek rakstīti:\n  " + "\n  ".join(missing))
        sys.exit(1)
    st.to_csv(OUT / "static_bending_raw_data.csv", index=False, encoding="utf-8", float_format="%.6g")
    ff.to_csv(OUT / "dynamic_LDV_FFT_spectra.csv", index=False, encoding="utf-8", float_format="%.6g")
    for n in ("static_bending_raw_data.csv", "dynamic_LDV_FFT_spectra.csv"):
        print(n, f"{(OUT / n).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
