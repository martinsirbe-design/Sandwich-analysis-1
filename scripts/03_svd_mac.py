"""3. solis: Polytec *.svd modu formas -> MAC klasifikācija (x/xx/v/h sufiksu pārbaude).

Lieto: python scripts/03_svd_mac.py [papildu_mape ...]
       (piem. E:\\Polytec\\Sandwich — tur ir 07.01 paneļu un balsas mērījumi)
Izvade: outputs/svd_mac.csv — katram failam frekvence, labākā veidne, MAC, sagaidāmā forma pēc sufiksa
        outputs/svd_automac_<sesija>.csv — viena parauga formu savstarpējā MAC matrica
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sandwich.config import DATA_ROOT, ensure_output  # noqa: E402
from sandwich import io_svd, mac, naming  # noqa: E402


def avi_freq(svd: Path) -> float | None:
    """Frekvence no blakus esošā '<nosaukums>_<f>_Hz.avi' / '_kHz.avi' faila."""
    for p in svd.parent.glob(f"{glob_escape(svd.stem)}_*Hz.avi"):
        m = re.search(r"_([\d.]+)_(k?)Hz$", p.stem)
        if m:
            return float(m[1]) * (1000 if m[2] else 1)
    return None


def glob_escape(s: str) -> str:
    return re.sub(r"([\[\]?*])", r"[\1]", s)


def main(roots: list[Path]) -> None:
    rows, shapes = [], {}
    for root in roots:
        for p in sorted(root.rglob("*.svd")):
            try:
                d = io_svd.read(p)
            except Exception as e:  # noqa: BLE001
                rows.append({"file": str(p), "error": repr(e)}); continue
            sid = naming.parse(p.stem)
            row = {"root": str(root), "file": str(p.relative_to(root)), "specimen": sid.specimen,
                   "suffix": sid.polytec_suffix, "n_points": len(d.point_ids),
                   "freq_Hz": d.freq_Hz, "avi_freq_Hz": avi_freq(p), "signal": d.signal}
            if d.has_shape and len(d.point_ids) >= 6:
                sw = io_svd.local_coords(d.points)
                row.update(mac.classify(d.shape, sw))
                row["expected"] = mac.expected_from_suffix(sid.polytec_suffix)
                shapes[(str(p.parent), sid.specimen, sid.polytec_suffix or p.stem)] = (d.shape, d.point_ids)
            rows.append(row)
    df = pd.DataFrame(rows)
    if "expected" in df:
        df["agrees"] = [
            (e == b) if isinstance(e, str) and not e.startswith("perp") else np.nan
            for e, b in zip(df["expected"], df.get("best", [None] * len(df)))
        ]
    out = ensure_output()
    df.to_csv(out / "svd_mac.csv", index=False, encoding="utf-8-sig")

    # Auto-MAC: viena parauga formas (vienāds režģis) savstarpēji
    groups: dict[tuple, list] = {}
    for (folder, spec, suf), (shp, ids) in shapes.items():
        groups.setdefault((folder, spec, len(ids)), []).append((suf, shp))
    auto = []
    for (folder, spec, n), items in groups.items():
        if len(items) < 2:
            continue
        M = mac.mac_matrix([s for _, s in items])
        labels = [s for s, _ in items]
        for i, a in enumerate(labels):
            for j, b in enumerate(labels):
                if i < j:
                    auto.append({"folder": folder, "specimen": spec, "a": a, "b": b, "MAC": M[i, j]})
    pd.DataFrame(auto).to_csv(out / "svd_automac.csv", index=False, encoding="utf-8-sig")

    with_shape = df[df.get("best").notna()] if "best" in df else df.iloc[0:0]
    print(f"{len(df)} svd faili, ar modas formu: {len(with_shape)}")
    if len(with_shape):
        cols = ["file", "freq_Hz", "avi_freq_Hz", "n_points", "expected", "best", "MAC_best", "MAC_2nd", "agrees"]
        with pd.option_context("display.width", 200, "display.max_rows", 500, "display.max_colwidth", 60):
            print(with_shape[cols].round(3).to_string(index=False))
        ok = with_shape["agrees"].dropna()
        print(f"\nSufikss sakrīt ar MAC klasifikāciju: {int(ok.sum())}/{len(ok)}")


if __name__ == "__main__":
    extra = [Path(a) for a in sys.argv[1:]]
    main([DATA_ROOT, *extra])
