"""Polytec PSV skenēšanas failu (*.svd) lasīšana bez Polytec programmatūras.

*.svd ir Microsoft OLE Compound File. Atšifrētās plūsmas (PSV 9.4, 2026):
  Info/Geometry/MeasPoints   — skenēšanas punkti: 32 baitu ieraksti
                               <u32 id><u16 3><f32 x><f32 y><f32 z>...
  Info/Geometry/Elements     — režģa elementi (četrstūri)
  Info/VideoBitmap           — kameras attēls (JPEG) ar paraugu
  Band_Data/Fft/FB0/BandInfo-0 — joslas frekvence (f32 @ 20, 24, 28)
  Band_Data/Fft/FB0/S{k}-0   — vērtības katrā punktā joslas frekvencē (zlib, 4 B garuma prefikss);
                               S0 = Velocity (kompleksa), S4 = CP, S5 = FRF Vib/Ref (kompleksa)
  Polytec_Data/M{k}/...      — pilni spektri visos punktos (iekšējs kodējums — vēl nav atšifrēts)

Band_Data/Fft ir tikai failos, kuros PSV lietotājs izvēlējies frekvenci (x, xx, v, ... faili):
tā ir modas (ODS) forma, ko izmanto MAC aprēķinam.
"""
from __future__ import annotations

import re
import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import olefile


@dataclass
class SvdShape:
    path: Path
    points: np.ndarray                 # (n, 3) koordinātes (PSV vienībās)
    point_ids: np.ndarray              # (n,)
    freq_Hz: float | None = None
    shape: np.ndarray | None = None    # (n,) kompleksa, punktu secībā pēc id
    signal: str | None = None
    elements: np.ndarray | None = field(default=None, repr=False)

    @property
    def has_shape(self) -> bool:
        return self.shape is not None


def _points(b: bytes) -> tuple[np.ndarray, np.ndarray]:
    ids, xyz = [], []
    for m in re.finditer(re.escape(b"\x03\x00"), b):
        i = m.start()
        if i < 4 or i + 14 > len(b):
            continue
        pid = struct.unpack_from("<I", b, i - 4)[0]
        if pid != len(ids) + 1:
            continue
        ids.append(pid)
        xyz.append(struct.unpack_from("<3f", b, i + 2))
    return np.asarray(ids), np.asarray(xyz, dtype=float)


def _elements(b: bytes) -> np.ndarray | None:
    try:
        n = struct.unpack_from("<I", b, 4)[0]
        out, pos = [], 8
        for _ in range(n):
            k = struct.unpack_from("<I", b, pos)[0]
            out.append(struct.unpack_from(f"<{k}I", b, pos + 4))
            pos += 4 + 4 * k
        return np.asarray(out)
    except struct.error:
        return None


def _band(o: olefile.OleFileIO, n: int) -> tuple[float | None, np.ndarray | None, str | None]:
    base = "Band_Data/Fft/FB0"
    if not o.exists(f"{base}/BandInfo-0"):
        return None, None, None
    info = zlib.decompress(o.openstream(f"{base}/BandInfo-0").read()[4:])
    freq = struct.unpack_from("<f", info, 20)[0]
    for k, label in ((5, "FRF Vib/Ref"), (0, "Velocity")):
        s = f"{base}/S{k}-0"
        if not o.exists(s):
            continue
        d = zlib.decompress(o.openstream(s).read()[4:])
        off = len(d) - 8 * n
        if off >= 4 and struct.unpack_from("<I", d, off - 4)[0] == n:
            v = np.frombuffer(d[off:], "<f4").astype(float)
            return freq, v[0::2] + 1j * v[1::2], label
    return freq, None, None


def read(path: Path) -> SvdShape:
    o = olefile.OleFileIO(str(path))
    try:
        ids, xyz = _points(o.openstream("Info/Geometry/MeasPoints").read())
        el = _elements(o.openstream("Info/Geometry/Elements").read()) \
            if o.exists("Info/Geometry/Elements") else None
        freq, shape, sig = _band(o, len(ids))
    finally:
        o.close()
    return SvdShape(Path(path), xyz, ids, freq, shape, sig, el)


def video_jpeg(path: Path) -> bytes | None:
    """Kameras attēls ar paraugu (JPEG baiti) — noder orientācijas pārbaudei."""
    o = olefile.OleFileIO(str(path))
    try:
        if not o.exists("Info/VideoBitmap"):
            return None
        b = o.openstream("Info/VideoBitmap").read()
    finally:
        o.close()
    i = b.find(b"\xff\xd8")
    return b[i:] if i >= 0 else None


def local_coords(xyz: np.ndarray) -> np.ndarray:
    """Punktus pārvērš parauga plaknes koordinātēs (s — garums, w — platums), 0..1 diapazonā.

    Izmanto PCA: 1. galvenā ass = garums, 2. = platums.
    """
    c = xyz - xyz.mean(axis=0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    uv = c @ vt[:2].T
    span = np.ptp(uv, axis=0)
    span[span == 0] = 1.0
    return (uv - uv.min(axis=0)) / span
