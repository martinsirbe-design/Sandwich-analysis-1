"""Paraugu apzīmējumu parsēšana vienotā formā.

Sērijas numerācija (no atskaites): <dēlis>.<paraugs>-<lokācija>-<serdes biezums>-<atkārtojums>,
piem. 2.3-E7.5-1, 2.2-A-5-5-1, 1.3-x-10-2, 1.3-FF-10-1.
Citas sērijas: 1L10-n (L sērija), UK-L-5-n, P-5-n / P-7.5-n (papele), M1..M6, SW2..SW4, P4,
ozols-n (ozols). Polytec mērījumu sufiksi (x, xx, v, vv, h ...) tiek atdalīti atsevišķi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict

# Polytec failu sufiksi: x = lieces forma, v = vērpes forma, h = ? (jāprecizē), skaitlis = atkārtojums
_SUFFIX_RE = re.compile(r"(?P<suffix>(?:x+|v+)h?|h|kopa)(?P<rep>\d*)$", re.IGNORECASE)

_MAIN_RE = re.compile(
    r"^(?P<board>\d)\.(?P<plank>\d)[-.]?"          # 2.3-  / 2.3.
    r"(?P<loc>[A-Za-z]{1,2})?-?"                    # E / A / B / x / FF
    r"(?:(?P<extra>\d)-(?=\d))?"                    # B-3-10 gadījums
    r"(?P<core>\d+(?:\.\d+)?)?"                      # 5 / 7.5 / 10
    r"(?:-(?P<core2>\d+(?:\.\d+)?))?"                # 2.2-A-5-5-1 (dubults 5)
    r"(?:-(?P<rep>\d+))?$"
)


@dataclass
class SpecimenId:
    raw: str
    specimen: str          # bez Polytec sufiksa
    family: str            # aspen_sandwich / L_series / UK_L / poplar / M / SW / oak / other
    board: str | None = None
    plank: str | None = None
    location: str | None = None
    core_mm: float | None = None
    rep: str | None = None
    polytec_suffix: str | None = None

    def as_dict(self) -> dict:
        return asdict(self)


def split_polytec_suffix(name: str) -> tuple[str, str | None]:
    """'2.2-E5-1xx' -> ('2.2-E5-1', 'xx');  'P-5-1x' -> ('P-5-1', 'x')."""
    n = name.strip()
    m = _SUFFIX_RE.search(n)
    if m and m.start() > 0 and not n[m.start() - 1].isalpha():
        return n[: m.start()], (m.group("suffix") + m.group("rep")).lower()
    return n, None


def parse(name: str) -> SpecimenId:
    raw = str(name).strip().strip('"')
    base, suffix = split_polytec_suffix(raw)
    s = SpecimenId(raw=raw, specimen=base, family="other", polytec_suffix=suffix)

    if m := re.match(r"^(\d)L(\d+(?:\.\d+)?)-(\d+)$", base):
        s.family, s.board, s.core_mm, s.rep, s.location = "L_series", m[1], float(m[2]), m[3], "L"
    elif m := re.match(r"^UK-L-(\d+(?:\.\d+)?)-(\d+)$", base, re.I):
        s.family, s.core_mm, s.rep, s.location = "UK_L", float(m[1]), m[2], "L"
    elif m := re.match(r"^P-(\d+(?:\.\d+)?)-(\d+)$", base, re.I):
        s.family, s.core_mm, s.rep = "poplar", float(m[1]), m[2]
    elif m := re.match(r"^ozols-?(\d+)$", base, re.I):
        s.family, s.rep = "oak", m[1]
    elif m := re.match(r"^M(\d+)$", base):
        s.family, s.rep = "M", m[1]
    elif m := re.match(r"^SW(\d+)(?:\.(\d+))?$", base, re.I):
        s.family, s.board, s.rep = "SW", m[1], m[2]
    elif m := re.match(r"^P(\d+)$", base):
        s.family, s.rep = "P", m[1]
    elif m := _MAIN_RE.match(base):
        s.family = "aspen_sandwich"
        s.board, s.plank = m["board"], m["plank"]
        s.location = (m["loc"] or "").upper() or None
        core = m["core"]
        # '2.2E-1' formātā (17./18.02) skaitlis pēc E ir atkārtojums, nevis serde
        if core and m["rep"] is None and m["core2"] is None and re.match(r"^\d\.\d[A-Za-z]+-\d$", base):
            s.rep, core = core, None
        else:
            s.rep = m["rep"]
        s.core_mm = float(core) if core else None
    return s
