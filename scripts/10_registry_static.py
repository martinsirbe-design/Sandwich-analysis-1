"""Vienreizējs papildinājums (2026-12-16) UZ VIETAS: lietotāja atbildes un vienādi pārrēķināta statiskā liece.

Lapas 'Statika' un 'Statika pa sērijām' (ar formulām; ievade no outputs/static_inputs.csv, ko veido 04_report_data.py).
"""
import sys
from copy import copy
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "registry" / "paraugu_registrs.xlsx"
fill = lambda c: PatternFill("solid", fgColor=c)  # noqa: E731
AUTO, OK, RED, FILL = fill("F2F2F2"), fill("E2EFDA"), fill("F8CBAD"), fill("FFF2CC")

wb = openpyxl.load_workbook(OUT)
if "Statika" in wb.sheetnames:
    sys.exit("Papildinājums jau ir ieviests.")
P, S, R, C, W, A = (wb[n] for n in ("Paraugi", "Sērijas", "Rezultāti", "Pārbaudes", "Nākamie soļi", "Lasīt mani"))


def put(ws, ref, v, f=None, nf=None):
    c = ws[ref]
    c.value, c.comment = v, None
    c.font = Font(name="Arial", size=10)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if f:
        c.fill = f
    if nf:
        c.number_format = nf


def heads(ws, names):
    for i, (t, w) in enumerate(names, 1):
        c = ws.cell(1, i, t)
        for a in ("font", "fill", "alignment", "border"):
            setattr(c, a, copy(getattr(P["A1"], a)))
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = "B2"


# --- lietotāja atbildes: materiāli
FLAX = "linu audums, kā Veselova darbā (FLAXDRY-UD180)"
row = {S[f"A{r}"].value: r for r in range(2, S.max_row + 1)}
for s in ("1L10", "M"):
    put(S, f"F{row[s]}", FLAX, OK)
put(S, f"I{row['1L10']}", "epoksīda sveķi, kā Veselova darbā", OK)
IND = ("INDIKATĪVI dati: līmes un koka vērpšanās radīja iekšējos spriegumus un defektus; padziļināti neanalizē "
       "(lietotājs, 2026-12-16)")
for s in ("P-5", "P-7.5"):
    r = row[s]
    put(S, f"H{r}", "1 slānis / serde / 1 slānis", OK)
    put(S, f"E{r}", "parauga biezuma (t) virzienā", OK)
    put(S, f"N{r}", f"{S[f'N{r}'].value}. {IND}", FILL)
hp = {c.value: c.column_letter for c in P[1]}
for r in range(2, P.max_row + 1):
    if P[f"D{r}"].value in ("P-5", "P-7.5"):
        put(P, f"{hp['Testa statuss']}{r}", "indikatīvs", FILL)

# --- Statika
T = wb.create_sheet("Statika", wb.sheetnames.index("Rezultāti"))
heads(T, [("Parauga ID", 15), ("Sērija", 12), ("Testa datums", 12), ("Balstu attālums L, mm", 10), ("Fmax, N", 10),
          ("b, mm", 9), ("t, mm", 9), ("E Instron failā, GPa", 11), ("b Instron failā, mm", 10),
          ("t Instron failā, mm", 10), ("EI Metrum (ar 180 mm), N·mm²", 15), ("r² Metrum", 9),
          ("R_m, MPa", 10), ("E_S, GPa", 10), ("E_DIC, GPa", 10), ("Kvalitāte", 13), ("Mātes panelis", 14)])
df = pd.read_csv(ROOT / "outputs" / "static_inputs.csv")
look = lambda col, r: f"INDEX(Paraugi!${col}$2:${col}$200,MATCH($A{r},Paraugi!$A$2:$A$200,0))"  # noqa: E731
for r, d in enumerate(df.itertuples(), 2):
    num = lambda v: None if pd.isna(v) else float(v)  # noqa: E731
    vals = [("A", d.specimen, None), ("B", "=" + look("D", r), None), ("C", d.session, None),
            ("D", d.span_mm, "0"), ("E", d.Fmax_N, "0.0"), ("F", "=" + look("M", r), "0.00"),
            ("G", "=" + look("N", r), "0.00"), ("H", num(d.E_instron_GPa), "0.00"), ("I", d.b_mm, "0.00"),
            ("J", d.t_mm, "0.00"), ("K", num(d.EI_Nmm2), "0.00E+00"), ("L", num(d.r2), "0.0000"),
            ("M", f"=E{r}*D{r}/(F{r}*G{r}^2)", "0.0"),
            ("N", f'=IF(ISNUMBER(H{r}),H{r}*I{r}*J{r}^3/(F{r}*G{r}^3)*(D{r}/180)^3,"")', "0.00"),
            ("O", f'=IF(ISNUMBER(K{r}),12*K{r}/(F{r}*G{r}^3)/1000*(D{r}/180)^3,"")', "0.00"),
            ("P", d.quality, None), ("Q", f'={look("C", r)}&""', None)]
    for col, v, nf in vals:
        put(T, f"{col}{r}", v, None if col in "MNO" else AUTO, nf)
    if d.span_mm != 180:
        T[f"D{r}"].fill = OK
    T[f"P{r}"].fill = {"derīgs": OK, "indikatīvs": FILL}.get(d.quality, RED)
n = len(df) + 1
T.auto_filter.ref = f"A1:Q{n}"

# --- pa sērijām
G = wb.create_sheet("Statika pa sērijām", wb.sheetnames.index("Rezultāti"))
heads(G, [("Sērija", 14), ("Derīgie testi", 10), ("ρ sijām, kg/m³", 12), ("R_m vid., MPa", 11), ("E_S vid., GPa", 11),
          ("E_DIC vid., GPa", 11), ("E_S / E_DIC", 10), ("E_DIC / ρ, MN·m/kg", 13), ("R_m / ρ, kN·m/kg", 13),
          ("Piezīme", 60)])
for r, s in enumerate([s for s in row if s in set(df["specimen"].map(
        {P[f"A{i}"].value: P[f"D{i}"].value for i in range(2, P.max_row + 1)}))], 2):
    q = "indikatīvs" if s in ("P-5", "P-7.5") else "derīgs"
    rng = lambda c: f"Statika!${c}$2:${c}${n}"  # noqa: E731
    avg = lambda c: f'=IFERROR(AVERAGEIFS({rng(c)},{rng("B")},$A{r},{rng("P")},"{q}"),"")'  # noqa: E731
    put(G, f"A{r}", s)
    put(G, f"B{r}", f'=COUNTIFS({rng("B")},$A{r},{rng("P")},"{q}")', None, "0")
    put(G, f"C{r}", f"=INDEX(Sērijas!$Q$2:$Q$60,MATCH($A{r},Sērijas!$A$2:$A$60,0))", None, "0")
    put(G, f"D{r}", avg("M"), None, "0.0")
    put(G, f"E{r}", avg("N") if s != "P-5" else "—", None, "0.0")
    put(G, f"F{r}", avg("O") if s != "P-5" else "—", None, "0.0")
    put(G, f"G{r}", f'=IFERROR(E{r}/F{r},"")', None, "0.00")
    put(G, f"H{r}", f'=IFERROR(F{r}*1000/C{r},"")', None, "0.0")
    put(G, f"I{r}", f'=IFERROR(D{r}*1000/C{r},"")', None, "0")
    put(G, f"J{r}", {"P-5": "Indikatīvi; E no tik mazas slodzes (Fmax ≈ 10 N) nav nosakāms.", "P-7.5": "Indikatīvi.",
                     "2.x-10": "Bez 17.02. testiem (2.2-E-10-1, -2): iespējams, arī 150 mm laidums.",
                     "SW": "Laidums 150 mm.", "P-A": "Laidums 150 mm.", "M": "Laidums 150 mm."}.get(s))

# --- Paraugi: E_DIC, E_S, R_m no lapas 'Statika' (sijai — tests, panelim — tā siju vidējais)
for r in range(2, P.max_row + 1):
    if not P[f"A{r}"].value:
        continue
    for col, c in (("V", "O"), ("W", "N"), ("X", "M")):
        rng = lambda k: f"Statika!${k}$2:${k}${n}"  # noqa: E731
        put(P, f"{col}{r}", f'=IFERROR(AVERAGEIFS({rng(c)},{rng("A")},$A{r},{rng("P")},"<>jāpārbauda"),'
                            f'IFERROR(AVERAGEIFS({rng(c)},{rng("Q")},$A{r},{rng("P")},"<>jāpārbauda"),""))', None, "0.00")

# --- Rezultāti (Katrīnas apkopojums) paliek kā vēsture
for r in range(2, R.max_row + 1):
    t = str(R[f"T{r}"].value or "")
    if "NELIETOT" in t:
        put(R, f"T{r}", t.split("E_DIC un E_S NELIETOT")[0] + "NELIETOT (R_m ar 180 mm laidumu, E ar cita parauga b, h); "
                        "pareizās vērtības lapā 'Statika'", RED)

# --- Pārbaudes
D = "Izpildīts"
res = {
    "Auduma slāņu skaits": ("Jā, viena loksne", D, "Ievadīts lapā 'Sērijas'."),
    "Vai audums ir kaņepju": ("Līme un audums ir, kā Veselova darbā", D,
                              "1L10 un M: linu audums; 1L10: epoksīds. M līmei atstāti iepriekš ievadītie poliestera sveķi."),
    "Pret P-7.5 P-5": ("Iekšējie spriegumi no līmes un koka vērpšanās, papildu defekti", D,
                       "P-5 un P-7.5 atzīmēti kā indikatīvi, padziļināti neanalizē."),
    "Darbā (4.3.1.)": ("Serdes virziens ir t virzienā", D, "Paliek, kā ievadīts."),
    "Failā 'Sandwich-E": (None, D, "Pareizās vērtības lapā 'Statika'. Katrīnas tabulās jālabo."),
    "Arī ar pareiziem": ("16.02. starp balstiem 150 mm", D,
                         "Slodzes punkti trešdaļās (50/50/50 mm) — to apstiprina Metrum izlieces forma. R_m × 0.833, "
                         "E × 0.579. Balsas E_DIC 10.4, P-A 10.8 GPa — tuvu dinamiskajam."),
}
hit = 0
for r in range(2, C.max_row + 1):
    for k, (a, st, f) in res.items():
        if str(C[f"C{r}"].value).startswith(k):
            if a:
                put(C, f"E{r}", a, OK)
            put(C, f"D{r}", st, OK); put(C, f"F{r}", f); hit += 1
assert hit == len(res), hit
for a, b, t in (("2.2-E-10-1, 2.2-E-10-2", "Rezultāts",
                 "17.02. testos E un R_m ir lielāki nekā tām pašām sijām 18.02. Ar 150 mm laidumu tie sakristu "
                 "(E_DIC 15.7 → 9.1 GPa; sērijas vidējais 9.0). Vai arī 17.02. balstu attālums bija 150 mm?"),
                ("M", "Sērijas", "Vai M sērijas līme ir poliestera sveķi (kā ievadīts) vai epoksīds, kā Veselova darbā?")):
    r = C.max_row + 1
    for col, v in zip("ABCDEF", (a, b, t, "Jāapstiprina", None, None)):
        put(C, f"{col}{r}", v, FILL if col == "E" else AUTO)
C.auto_filter.ref = f"A1:F{C.max_row}"

# --- Nākamie soļi
put(W, "C2", "Lapa 'Pārbaudes', statuss 'Jāapstiprina': balstu attālums 17.02. testos, M sērijas līme.")
put(W, "C3", "Masa 2 paneļiem (P-5-5, P-7.5-5) — nav steidzami, sērijas ir indikatīvas.")
for r, t in ((5, "Izdarīts statikai"), (6, "IZDARĪTS: lapas 'Statika' un 'Statika pa sērijām'")):
    put(W, f"E{r}", t, OK)
put(W, "C10", "Katrīnas darbā balsas un papeles (SW, P) R_m, E_S un E_DIC, 1.3-X-10-1 R_m (45.0 → 39.6 MPa) un no tiem "
              "izrietošie secinājumi par apsi pret balsu. Pareizās vērtības lapā 'Statika'.")
r = A.max_row + 1
put(A, f"A{r}", "Statika")
put(A, f"B{r}", "Vienādi pārrēķināti 4-punktu lieces testi: R_m = F·L/(b·t²), slodzes punkti trešdaļās, b un t no lapas "
                "'Paraugi', L = 180 mm (16.02.2026: 150 mm). Lapa 'Rezultāti' ir iepriekšējais apkopojums (vēsture).")
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")
wb.save(OUT)
print("saglabāts")
