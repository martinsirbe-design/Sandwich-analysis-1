"""1. solis: visu datu failu inventarizācija -> outputs/inventory.csv + kopsavilkums.

Katru failu klasificē pēc metodes un testa sesijas datuma (no ceļa). Datu mape netiek mainīta.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sandwich.config import DATA_ROOT, ensure_output  # noqa: E402
from sandwich import naming  # noqa: E402

DATE_RE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")


def classify(p: Path) -> str:
    n, s, ext = p.name.lower(), str(p).lower(), p.suffix.lower()
    if n.startswith("~$") or n == "desktop.ini" or ext == ".tmp":
        return "junk"
    if n.endswith("is_flex_results.csv"):
        return "instron_results"
    if "is_flex_rawdata" in s and ext == ".csv":
        return "instron_raw"
    if ext in {".is_flex", ".id_flex", ".im_flex"} or n.endswith("is_flex.pdf"):
        return "instron_project"
    if ext == ".csv":
        return "metrum_csv"
    if ext in {".daq", ".vgc", ".vgtest"}:
        return "metrum_project"
    if ext == ".svd":
        return "polytec_svd"
    if ext == ".avi":
        return "polytec_video"
    if ext in {".set", ".bmp"}:
        return "polytec_setup"
    if ext == ".xlsx":
        if "izm" in n or "sagriestie" in n:
            return "dimensions"
        if "politek" in n or "loss factor" in n or "senvičs" in n:
            return "polytec_calc"
        if DATE_RE.fullmatch(p.stem) or n.startswith(("ozols.", "aspen-sandwich")):
            return "polytec_fft"
        return "summary"
    if ext in {".docx", ".pdf"}:
        return "report"
    if ext == ".m":
        return "matlab"
    return "other"


def session_date(p: Path) -> str | None:
    for part in reversed(p.relative_to(DATA_ROOT).parts[:-1]):
        if m := DATE_RE.search(part):
            return f"{m[3]}-{m[2]}-{m[1]}"
    return None


def main() -> None:
    if not DATA_ROOT.exists():
        sys.exit(f"Datu mape nav atrasta: {DATA_ROOT}  (iestati SANDWICH_DATA_ROOT)")
    rows = []
    for p in sorted(DATA_ROOT.rglob("*")):
        if not p.is_file():
            continue
        kind = classify(p)
        spec = None
        if kind in {"metrum_csv", "polytec_svd", "polytec_video"}:
            stem = re.sub(r"_[\d.]+_Hz$", "", p.stem)
            spec = naming.parse(stem).specimen
        rows.append({
            "rel_path": str(p.relative_to(DATA_ROOT)),
            "kind": kind,
            "session": session_date(p),
            "specimen_guess": spec,
            "size_kB": round(p.stat().st_size / 1024, 1),
        })
    df = pd.DataFrame(rows)
    out = ensure_output()
    df.to_csv(out / "inventory.csv", index=False, encoding="utf-8-sig")
    piv = df.pivot_table(index="session", columns="kind", values="rel_path",
                         aggfunc="count", fill_value=0)
    piv.to_csv(out / "inventory_by_session.csv", encoding="utf-8-sig")
    print(f"{len(df)} faili -> {out / 'inventory.csv'}")
    print(piv.to_string())


if __name__ == "__main__":
    main()
