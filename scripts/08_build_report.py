"""Grafiskā atskaite kā viens pašpietiekams fails -> outputs/report/index.html (atveras bez interneta un servera).

report/template.html + report/data/*.csv + outputs/report/*.csv (no 04_report_data.py) + d3 (report/vendor).
"""
import base64
import json
import re
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, SRC = ROOT / "outputs" / "report", ROOT / "report"

HEAD = """<!DOCTYPE html>
<html lang="lv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sendvičpaneļu dati — situācijas pārskats</title>
<style>
  :root { color-scheme: light dark;
    --s1:#257de0; --s2:#f47230; --s3:#00b894; --s4:#f2a600;
    --color-fg:#191919; --color-fg-muted:#666; --cds-text-secondary:#666; --color-panel:#fff; --plane:#f9f9f9;
    --color-border-line:#e7e7e7; --cds-border:#e7e7e7; --cds-chart-grid:#e7e7e7; --cds-chart-axis:#c2c2c2;
    --cds-chart-reference:#666; --cds-chart-muted:#c2c2c2; --cds-surface-popover:#fff;
    --color-ok:#006c10; --color-warn:#8a5a00; --color-bad:#b3261e;
    --font-anthropic-sans:system-ui,"Segoe UI",sans-serif; --font-anthropic-serif:Georgia,serif;
    --cds-font-size-title:28px; --cds-font-size-heading:17px; --cds-font-size-body:15px; --cds-font-size-caption:13px;
    --cds-font-weight-medium:600; --cds-radius:8px; --cds-shadow-popover:0 4px 16px #0002;
    --cds-gap-xs:4px; --cds-gap-sm:8px; --cds-gap-md:16px; --cds-gap-xl:28px;
    --cds-pad-xs:4px; --cds-pad-sm:8px; --cds-pad-md:14px; --cds-pad-lg:20px; }
  @media (prefers-color-scheme: dark) { :root {
    --s1:#338ced; --s2:#e76624; --s3:#00a888; --s4:#d28e05;
    --color-fg:#efefef; --color-fg-muted:#9c9c9c; --cds-text-secondary:#9c9c9c; --color-panel:#191919; --plane:#0b0b0b;
    --color-border-line:#303030; --cds-border:#303030; --cds-chart-grid:#303030; --cds-chart-axis:#474747;
    --cds-chart-reference:#9c9c9c; --cds-chart-muted:#474747; --cds-surface-popover:#222;
    --color-ok:#53c556; --color-warn:#fbb315; --color-bad:#f07a7a; } }
  body { margin:0; background:var(--plane); }
  .sw { max-width:1180px; margin:0 auto; padding:32px 20px 60px; }
  @media print { .sw-card { break-inside:avoid; } }
</style>
"""
SHIM = """<script>
  const dash = { colors: ['var(--s1)', 'var(--s2)', 'var(--s3)', 'var(--s4)'], _d: %s, _draws: [] };
  dash.data = (n) => ({ status: n in dash._d ? 'ok' : 'empty', data: dash._d[n] || [] });
  dash.calc = (n, o) => { dash._d[n] = o.fn(...o.inputs.map((i) => dash._d[i])); };
  dash.draw = (n, fn) => {
    const run = () => { const el = document.querySelector(`[data-draw="${n}"]`); fn(el); };
    dash._draws.push(run); run();
  };
  let _w = innerWidth, _t;
  addEventListener('resize', () => { clearTimeout(_t); _t = setTimeout(() => {
    if (innerWidth !== _w) { _w = innerWidth; dash._draws.forEach((f) => f()); } }, 150); });
</script>
"""


def rows(path: Path) -> list[dict]:
    return pd.read_csv(path, dtype=str, keep_default_na=False).to_dict("records")


def main() -> None:
    ws = openpyxl.load_workbook(ROOT / "registry" / "paraugu_registrs.xlsx", data_only=True)["Nākamie soļi"]
    data = {"static": rows(OUT / "static_bending.csv"), "sessions": rows(SRC / "data" / "sessions.csv"),
            "issues": rows(SRC / "data" / "issues.csv"),
            "steps": [{"step": r[1], "what": str(r[2]).rstrip("."), "who": r[3]}
                      for r in ws.iter_rows(min_row=2, values_only=True) if r[1]]}
    for n in ("mac_summary", "freq_ratio", "coverage", "static_summary"):
        data[n] = rows(OUT / f"{n}.csv")
    ans = SRC / "data" / "ansys"                      # ansys/run_ansys.py rezultāti
    for n in ("ansys_summary", "ansys_checks", "path"):
        data[n] = rows(ans / f"{n}.csv")
    data["ansys_img"] = {f.stem: "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode() for f in ans.glob("*.png")}
    code = (ROOT / "ansys" / "sandwich_4pt.inp").read_text(encoding="ascii")
    parts = re.split(r"(?m)^! -{60,}\n! (\d)\. (.+)\n((?:!    .*\n)*)! -{60,}\n", code)
    data["apdl"] = [{"n": "0", "code": parts[0].strip()}] + [
        {"n": parts[i], "code": f"! {parts[i + 1]}\n{parts[i + 2]}{parts[i + 3]}".strip()} for i in range(1, len(parts), 4)]
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    body = (SRC / "template.html").read_text(encoding="utf-8")
    d3 = (SRC / "vendor" / "d3.v7.min.js").read_text(encoding="utf-8")
    cut = body.index("</style>") + len("</style>")
    html = (HEAD + body[:cut] + "</head><body>\n" + f"<script>{d3}</script>\n" + SHIM.replace("%s", js, 1)
            + body[cut:] + "</body></html>\n")
    (OUT / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(OUT / "index.html", f"{len(html) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
