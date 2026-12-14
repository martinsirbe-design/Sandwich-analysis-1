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
    r"(?:(?<=-)(?P<extra>\d)-(?=\d))?"               # B-3-10-1, A-5-5-1 (pirms serdes, pēc '-')
    r"(?P<core>\d+(?:\.\d+)?)?"                      # 5 / 7.5 / 10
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
    extra: str | None = None   # papildu cipars pirms serdes: 2.3-B-3-10, 2.2-A-5-5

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
        s.extra = m["extra"]
        core = m["core"]
        # '2.2E-1' formātā (17./18.02) skaitlis pēc E ir atkārtojums, nevis serde
        if core and m["rep"] is None and re.match(r"^\d\.\d[A-Za-z]+-\d$", base):
            s.rep, core = core, None
        else:
            s.rep = m["rep"]
        s.core_mm = float(core) if core else None
    return s


# --- Kanoniskie ID (paraugu reģistrs) ---------------------------------------------------------
# Forma: <dēlis>.<plāksne>-<lokācija>[<papildu cipars>]-<serde>[-<atkārtojums>],
# piem. 2.2-E-5-1, 2.3-B3-10-2, 2.2-A5-5-1 (papildu cipars pielikts burtam, lai forma būtu viennozīmīga).
# Paneļa ID = sijas ID bez atkārtojuma, tāpēc no tā izgrieztās sijas atrod pēc prefiksa.
# Neviennozīmīgie gadījumi (check=True) ir jāapstiprina reģistra lapā "Aizstājvārdi".
_EXPLICIT = {
    "1.3-10-x-3": ("1.3-X-10-3", "lokācija un serde samainītas vietām", False),
    "2.5-A-5-5-3": ("2.2-A5-5-3", "2.5 dēļa nav; Metrum tai pašā dienā ir 2.2-A-5-5-3", True),
    "2.2-7.5-1": ("2.2-E-7.5-1", "trūkst lokācijas burta E", False),
    "2.2-A-5-5-1 kluda": ("2.2-A5-5-1", "Metrum faila nosaukumā piezīme 'kluda'", True),
    "2.2E-22": ("2.2-E-10-2", "otrs Metrum fails tam pašam paraugam?", True),
    "Specimen_RawData_1": ("2.2-E-10-1", "Instron noklusētais faila nosaukums Metrum mapē", True),
    "Specimen_RawData_2": ("2.2-E-10-2", "Instron noklusētais faila nosaukums Metrum mapē", True),
    "M55": ("M5", "Polytec fails M55 — atkārtots M5 mērījums?", True),
    "2.4-E5-2test": ("2.4-E-5-2", "Polytec testa mērījums", False),
    "Balsa": ("Balsa-B1", "", False),
    "ozols": ("Ozols", "", False),
}


def canonical_id(raw: str, session: str | None = None) -> tuple[str, str, bool]:
    """Atgriež (kanoniskais ID, iemesls, jāpārbauda). Polytec sufiksu noņem iepriekš."""
    r = str(raw).strip().replace("\xa0", " ").strip()
    if r in _EXPLICIT:
        return _EXPLICIT[r]
    if session == "2026-03-06" and re.fullmatch(r"[1-5]", r):
        return f"1L10-{r}", "Polytec faili 06.03 nosaukti tikai ar numuru (06.03 politek.xlsx)", False
    if m := re.fullmatch(r"ozols-?(\d+)", r, re.I):
        return "Ozols", f"Polytec atkārtojums Nr. {m[1]} vienam ozola paraugam?", True
    if re.fullmatch(r"P-Ax*", r):
        return "P-A", "Polytec sufikss pievienots bez atdalītāja" if r != "P-A" else "", False
    if r.startswith("B1-") or r == "B1":
        return "Balsa-B1", "balsas parauga Polytec mērījumu varianti (2025)", False
    if m := re.fullmatch(r"(\d\.\d)([A-Za-z]{1,2})(\d)-(\d+(?:\.\d+)?)(?:-(\d+))?", r):
        cid = f"{m[1]}-{m[2].upper()}{m[3]}-{m[4]}" + (f"-{m[5]}" if m[5] else "")
        return cid, "formāts saskaņots", False
    s = parse(r)
    if s.family != "aspen_sandwich":
        return s.specimen, "", False
    loc = {"XX": "X"}.get(s.location or "", s.location or "")
    core, why = s.core_mm, []
    if core is None and s.rep is not None:
        core = 10.0
        why.append("serde 10 mm pēc parauga biezuma (~16 mm)")
    if not loc:
        why.append("trūkst lokācijas burta")
    if s.location == "XX":
        why.append("XX = X (līme)")
    cid = f"{s.board}.{s.plank}-{loc}{s.extra or ''}-" + (f"{core:g}" if core else "")
    if s.rep:
        cid += f"-{s.rep}"
    if cid != r and not why:
        why.append("formāts saskaņots")
    return cid, "; ".join(why) if cid != r else "", False


_CANON_RE = re.compile(r"^(?P<board>\d)\.(?P<plank>\d)-(?P<loc>[A-Z]+)(?P<extra>\d?)-(?P<core>\d+(?:\.\d+)?)"
                       r"(?:-(?P<rep>\d+))?$")


def parse_canonical(cid: str) -> SpecimenId:
    """Kanoniskā ID sadalīšana (2.2-A5-5-1 -> dēlis 2, plāksne 2, A, papildu 5, serde 5, atk. 1)."""
    if m := _CANON_RE.match(cid):
        return SpecimenId(raw=cid, specimen=cid, family="aspen_sandwich", board=m["board"], plank=m["plank"],
                          location=m["loc"], core_mm=float(m["core"]), rep=m["rep"], extra=m["extra"] or None)
    return parse(cid)
