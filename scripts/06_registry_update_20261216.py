"""Vienreizējs reģistra papildinājums (2026-12-16) UZ VIETAS — saglabā lietotāja ievadītos datus.

1) ievieš lietotāja lēmumus no lapas 'Pārbaudes'; 2) pievieno slāņu modeli: 1.4 mm saplākšņa slāņi +
0.2 mm līmes papīrs, presējot visi slāņi deformējas proporcionāli (k = t izmērītais / t nominālais);
3) pievieno lapu 'Nākamie soļi'.   python scripts/06_registry_update_20261216.py
"""
import sys
from copy import copy
from pathlib import Path

import openpyxl
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
fill = lambda c: PatternFill("solid", fgColor=c)  # noqa: E731
PROP, FILL, AUTO, OK = fill("DDEBF7"), fill("FFF2CC"), fill("F2F2F2"), fill("E2EFDA")
WRAP = Alignment(wrap_text=True, vertical="top")

wb = openpyxl.load_workbook(OUT)
if "Nākamie soļi" in wb.sheetnames:
    sys.exit("Papildinājums jau ir ieviests.")
P, S, R, M, C = (wb[n] for n in ("Paraugi", "Sērijas", "Rezultāti", "Izmēri", "Pārbaudes"))


def put(ws, ref, v, f=None, nf=None):
    c = ws[ref]
    c.value = v
    c.font = Font(name="Arial", size=10)
    if f:
        c.fill = f
    if nf:
        c.number_format = nf
    return c


def head(ws, col, text, width, like, note=None):
    c = ws[f"{col}1"]
    c.value = text
    for a in ("font", "fill", "alignment", "border"):
        setattr(c, a, copy(getattr(ws[like], a)))
    ws.column_dimensions[col].width = width
    if note:
        c.comment = Comment(note, "reģistrs", width=360, height=120)


# --- Izmēri: lietotāja labojumi
fix = {("SW2", "D6"): 77.51, ("P3", "D41"): 31.14, ("P-5-4", "D53"): 19.64, ("P-5-5", "D57"): 249,
       ("1.1-X-10", "C129"): 37.26}
mass = {"1.4-FF-10": 1137.3, "1.4-X-10": 928.9}
done = 0
for r in range(2, M.max_row + 1):
    cid, cell = M[f"A{r}"].value, M[f"G{r}"].value
    if M[f"D{r}"].value == "nē" and (cid, cell) in fix:
        note = f"LABOTS pēc lietotāja lēmuma: failā {M[f'C{r}'].value:g}"
        put(M, f"C{r}", fix[cid, cell]); put(M, f"D{r}", "jā"); put(M, f"E{r}", note)
        for c in range(1, 9):
            M.cell(r, c).fill = OK
        done += 1
    elif cid in mass and M[f"B{r}"].value == "m" and "JĀIEVADA" in str(M[f"E{r}"].value):
        put(M, f"C{r}", mass[cid], OK); put(M, f"E{r}", "Ievadījis lietotājs (lapa 'Pārbaudes')", OK)
        done += 1
assert done == 7, done
swap = {"P-5-5": "P-7.5-5", "P-7.5-5": "P-5-5"}     # paneļu nosaukumi failā bija samainīti
for r in range(2, M.max_row + 1):
    cid = M[f"A{r}"].value
    if cid in swap and M[f"F{r}"].value:
        M[f"A{r}"].value = swap[cid]
        M[f"E{r}"].value = "; ".join(x for x in (M[f"E{r}"].value, "ID samainīts: P-5-5 ↔ P-7.5-5") if x)

# --- Rezultāti: P3 ar pareizo platumu, P-A vidējais
row = {R[f"A{r}"].value: r for r in range(2, R.max_row + 1)}
p3, pa = row["P3"], row["P-A"]
put(R, f"P{p3}", f'=Q{p3}*91.11/INDEX(Paraugi!$M$2:$M$120,MATCH("P3",Paraugi!$A$2:$A$120,0))', OK, "0.00")
put(R, f"T{p3}", "R_m labots: Instron failā b = 91.11 mm, pareizais no reģistra (bija 13.72 MPa)")
put(R, f"P{pa}", f'=AVERAGE(P{row["P1"]},P{row["P2"]},P{p3})', OK, "0.00")
put(R, f"T{pa}", "R_m = P1–P3 vidējais ar labotu P3 (Katrīnas Lapa1: 31.37; Lapa2: 40.20)")

# --- Sērijas: uzbūve un slāņu modelis
S["A1"].value = "Sērija"
srow = {S[f"A{r}"].value: r for r in range(2, S.max_row + 1)}
PLY = {"2.x-5": 1, "2.x-7.5": 1, "2.x-10": 1, "1.x-FF-10": 3, "1.x-X-10": 0, "SW": 1, "P-A": 1, "Balsa-B1": 1}
new = [("S", "Saplākšņa slānis, mm", 10, "Viena slāņa nominālais biezums."),
       ("T", "Slāņi vienā segumā", 9, None),
       ("U", "Līmes papīrs, mm", 9, "Vienas līmes papīra kārtas nominālais biezums."),
       ("V", "Līmes kārtas starp saplākšņa slāņiem", 12, None),
       ("W", "Līmes kārtas starp segumu un serdi", 12,
        "FF: 3 kārtas, X (šķidrā līme): 0 — pieņēmums, apstiprināt."),
       ("X", "Segums nom., mm", 10, "Viens segums ar līmes kārtu pie serdes."),
       ("Y", "t nom., mm", 9, "2 × segums + serde."),
       ("Z", "k = t / t nom.", 9, "Presēšanas deformācija; pieņemts, ka visiem slāņiem vienāda."),
       ("AA", "Segums pēc presēšanas, mm", 11, "k × segums nom."),
       ("AB", "Serde pēc presēšanas, mm", 11, "k × serde nom.")]
for col, t, w, n in new:
    head(S, col, t, w, "R1", n)
for s, r in srow.items():
    if s in ("P-5", "P-7.5"):
        put(S, f"E{r}", "parauga biezuma (t) virzienā", OK)
    if s in PLY:
        for col, v in zip("STUVW", (1.4, 2, 0.2, 1, PLY[s])):
            put(S, f"{col}{r}", v, PROP if col == "W" and s[0] == "1" else OK)
        g = {0: "šķidrā līme", 1: "0.2", 3: "3×0.2"}[PLY[s]]
        put(S, f"H{r}", f"1.4 (0°) / 0.2 / 1.4 (90°) / {g} / serde / {g} / 1.4 (90°) / 0.2 / 1.4 (0°); "
                        "0° gar L; 0.2 = līmes papīrs", OK)
        put(S, f"G{r}", f"=AA{r}", OK, "0.00")
    elif s != "Ozols":
        for col in "STUVW":
            put(S, f"{col}{r}", None, FILL)
    put(S, f"X{r}", f'=IF(COUNT(S{r}:W{r})=5,T{r}*S{r}+(T{r}-1)*V{r}*U{r}+W{r}*U{r},"")', None, "0.00")
    put(S, f"Y{r}", f'=IF(AND(ISNUMBER(X{r}),ISNUMBER(D{r})),2*X{r}+D{r},"")', None, "0.00")
    put(S, f"Z{r}", f'=IF(AND(ISNUMBER(Y{r}),ISNUMBER(R{r})),R{r}/Y{r},"")', None, "0.000")
    put(S, f"AA{r}", f'=IF(ISNUMBER(Z{r}),Z{r}*X{r},"")', None, "0.00")
    put(S, f"AB{r}", f'=IF(ISNUMBER(Z{r}),Z{r}*D{r},"")', None, "0.00")
    for c in range(19, 29):
        S.cell(r, c).alignment = WRAP
    S[f"H{r}"].alignment = S[f"E{r}"].alignment = S[f"G{r}"].alignment = WRAP
S["G1"].comment = Comment("Seguma biezums pēc presēšanas (kolonna AA), ieskaitot līmes kārtas.", "reģistrs")
S.auto_filter.ref = f"A1:AB{S.max_row}"

# --- Paraugi: tas pats katram paraugam ar tā izmērīto t
N = P.max_row
for col, t, w, n in (("AG", "t nom., mm", 9, "No lapas 'Sērijas'."),
                     ("AH", "k = t / t nom.", 9, "Šī parauga izmērītais t pret nominālo."),
                     ("AI", "Segums pēc presēšanas, mm", 11, "k × segums nom. (ar līmes kārtām)."),
                     ("AJ", "Serde pēc presēšanas, mm", 11, "k × serde nom.")):
    head(P, col, t, w, "P1", n)
for r in range(2, N + 1):
    if not P[f"A{r}"].value:
        continue
    L = lambda c: f"INDEX(Sērijas!${c}$2:${c}$60,MATCH($D{r},Sērijas!$A$2:$A$60,0))"  # noqa: E731
    put(P, f"AG{r}", f'=IFERROR({L("Y")},"")', None, "0.00")
    put(P, f"AH{r}", f'=IF(AND(ISNUMBER(AG{r}),ISNUMBER(N{r})),N{r}/AG{r},"")', None, "0.000")
    put(P, f"AI{r}", f'=IF(ISNUMBER(AH{r}),AH{r}*{L("X")},"")', None, "0.00")
    put(P, f"AJ{r}", f'=IF(ISNUMBER(AH{r}),AH{r}*{L("D")},"")', None, "0.00")
P.auto_filter.ref = f"A1:AJ{N}"
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē ielasot
P.add_data_validation(dv)
dv.add(f"D2:D{N}")

# --- Pārbaudes
head(C, "F", "Rezultāts (2026-12-16)", 70, "C1")
D = "Izpildīts"
ans = {
    2: (D, "Ievadīts lapā 'Izmēri'."), 3: (D, "Ievadīts lapā 'Izmēri'."), 4: (D, "Ievadīts lapā 'Izmēri'."),
    5: (D, "Ievadīts; pēc paneļu nosaukumu samaiņas šis mērījums pieder P-7.5-5."),
    6: (D, "Ievadīts lapā 'Izmēri'."), 7: (D, "Masa ievadīta."), 8: (D, "Masa ievadīta."),
    9: ("Pārbaudīts", "Paraugs pareizs: no Metrum Fmax = 1253.6 N un reģistra b, t iznāk R_m = 56.06 MPa "
                      "(Katrīnai 56.09). Instron failā šai rindai (1252 N) trūkst nosaukuma."),
    10: ("Pārbaudīts", "Fmax sakrīt: Instron '2.5-A-5-5-3' 1295.9 N = Metrum 2.2-A-5-5-3 1297.1 N."),
    11: ("Jāpārbauda", "Fails ir E: diskā, kas tagad nav pievienots; Fmax jāsalīdzina ar Instron 2413 N."),
    12: ("Pārbaudīts", "2.2E-22 Fmax = 1.7 N — nav slogots, nelietot. Īstais ir 2.2E-2 (2542 N, Instron 2537 N)."),
    13: ("Jāpārbauda", "Fails ir E: diskā, kas tagad nav pievienots; Fmax jāsalīdzina ar Instron 2537 N."),
    14: ("Jāpārbauda", "M55 = 1130 Hz sakrīt ar M5v animāciju (1132.5 Hz) — M5 vērpes formas zona. "
                       "Forma ar MAC nav apstiprināta."),
    21: (D, "Lapā 'Izmēri' P-5-5 un P-7.5-5 ID samainīti."), 22: (D, "Masa ievadīta."),
    29: (D, "R_m aprēķināts ar pareizo b; P-A vidējais atjaunots."),
    30: (D, "Pieņemts: papele 7 mm, balsa 6 mm."),
}
ans |= {r: (D, "Apstiprināts: visi seši faili ir vienam ozola paraugam.") for r in range(15, 21)}
ans |= {r: (D, "Sijas piesaistītas pareizajiem paraugiem.") for r in range(23, 29)}
for r, (st, t) in ans.items():
    assert C[f"E{r}"].value, r
    put(C, f"D{r}", st, OK if st != "Jāpārbauda" else None)
    put(C, f"F{r}", t).alignment = WRAP
nomass = "UK-L-5-1…5, UK-L-7.5-1…4, P-5-5, P-7.5-5"
for r in range(31, C.max_row + 1):
    if C[f"B{r}"].value == "Masa":
        put(C, f"A{r}", nomass); put(C, f"C{r}", "Nav masas 11 paraugiem — blīvumu nevar aprēķināt.").alignment = WRAP
open_q = [
    ("Saplākšņa sērijas", "Sērijas", "Slāņu secībā pēdējais skaitlis bija 0.4; pieņemts 1.4 (simetriska uzbūve)."),
    ("1.x-FF-10, 1.x-X-10", "Sērijas", "Pieņemts: FF — 3 līmes papīra kārtas tikai starp segumu un serdi; "
     "X — šķidrā līme starp segumu un serdi ar biezumu 0. Starp saplākšņa slāņiem abām 1 papīra kārta."),
    ("UK-L-5, UK-L-7.5", "Sērijas", "Uzbūvē ievadīts 3 / serde / 2 un 4 / serde / 2 slāņi (1L10: 2 / serde / 2). Vai "
     "tā ir Excel automātiskā skaitļu turpināšana? Paneļi ar dažādu slāņu skaitu pusēs būtu nesimetriski."),
    ("UK-L, SW, Balsa-B1", "Sērijas", "Temperatūras 20/21/22 °C un 134/135/136 °C izskatās pēc tās pašas "
     "automātiskās turpināšanas; aprakstā visiem saplākšņa paneļiem ir 135 °C."),
    ("P-5, P-7.5, 1L10, UK-L", "Sērijas", "Trūkst: P-5 un P-7.5 serdes suga, segums un līme; 1L10 un UK-L serdes "
     "suga un līme; auduma slāņa biezums."),
]
for a, b, t in open_q:
    r = C.max_row + 1
    for col, v in zip("ABCDE", (a, b, t, "Jāapstiprina", None)):
        put(C, f"{col}{r}", v, FILL if col == "E" else AUTO).alignment = WRAP
C.auto_filter.ref = f"A1:F{C.max_row}"

# --- Nākamie soļi
W = wb.create_sheet("Nākamie soļi", 1)
steps = [
    ("1", "Atbildēt uz atvērtajām pārbaudēm", "Lapa 'Pārbaudes', statuss 'Jāapstiprina': slāņu secība, FF/X līme, "
     "UK-L slāņu skaits, temperatūras.", "Jūs", "—"),
    ("2", "Papildināt trūkstošos datus", "Masa 11 paraugiem (UK-L visi, P-5-5, P-7.5-5); P-5/P-7.5 materiāls; "
     "1L10/UK-L serde un līme; kaņepju auduma slāņa biezums.", "Jūs", "—"),
    ("3", "Pievienot E: disku", "Pārbaudīt 17.02 Metrum failus Specimen_RawData_1 un _2 pret Instron Fmax.",
     "Jūs + Claude", "—"),
    ("4", "Pārslēgt apstrādi uz reģistru", "Skripti ņem ID, izmērus un labojumus no reģistra (arī P3 platumu, "
     "2.2-A5-5-3 nosaukumu); atjaunot rezultātu tabulas.", "Claude", "var sākt tagad"),
    ("5", "Statiskā liece", "Vienādi pārrēķināt EI, E_S, E_DIC un R_m visiem paraugiem; atsijāt nederīgus testus "
     "(P-5 31.03, SW4 DIC).", "Claude", "4"),
    ("6", "Sendviča modelis statikai", "No slāņu biezumiem pēc presēšanas aprēķināt lieces stingumu D un no EI "
     "noteikt seguma moduli E_f; spriegumi segumā un bīde serdē sabrukumā.", "Claude", "1, 5"),
    ("7", "Dinamika bez ASTM E1876", "No MAC apstiprinātām lieces frekvencēm f1–f4 vienlaikus noteikt D un bīdes "
     "stingumu S (Timošenko / sendviča sija), no S — serdes bīdes moduli G_c.", "Claude", "1, 4"),
    ("8", "Salīdzināt un secināt", "D statiski pret D dinamiski; G_c pa serdēm; slāpēšana; FF un X līmes ietekme; "
     "apse pret balsu un papeli pie vienādas masas.", "Claude + jūs", "6, 7"),
    ("9", "Labot iepriekšējo apkopojumu", "P3 un P-A R_m (31.37 → ≈ 40.2 MPa) ietekmē salīdzinājumu un 6. att. "
     "Katrīnas darbā.", "Jūs", "—"),
    ("10", "Atjaunot grafisko atskaiti", "Jaunie ID, slāņu modelis un D/S rezultāti.", "Claude", "5–8"),
]
for c, h in enumerate(("Nr.", "Solis", "Kas jādara", "Kas dara", "Atkarīgs no"), 1):
    head(W, CL(c), h, (6, 32, 80, 14, 14)[c - 1], "A1")
    for a in ("font", "fill", "alignment", "border"):
        setattr(W.cell(1, c), a, copy(getattr(C["A1"], a)))
for r, st in enumerate(steps, 2):
    for c, v in enumerate(st, 1):
        put(W, f"{CL(c)}{r}", v).alignment = WRAP
W.freeze_panes = "A2"
W.page_setup.orientation = "landscape"
W.page_setup.paperSize = 9
W.page_setup.fitToWidth, W.page_setup.fitToHeight = 1, 0
W.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
W.print_title_rows = "1:1"

# --- Lasīt mani
A = wb["Lasīt mani"]
r = A.max_row + 2
for a, b, f in (("zaļš", "Apstiprināts vai labots pēc jūsu norādēm.", OK),
                ("Slāņu modelis", "Saplākšņa slānis 1.4 mm, līmes papīrs 0.2 mm. k = izmērītais t / nominālais t; "
                 "visi slāņi presējot deformējas vienādi. Parametri lapā 'Sērijas' S–W, rezultāts X–AB; katram "
                 "paraugam lapā 'Paraugi' AG–AJ.", None),
                ("Uzmanību", "Failu vairs nepārbūvēt ar 05_registry.py --force: tas izdzēstu ievadītos datus.", None)):
    put(A, f"A{r}", a, f); put(A, f"B{r}", b).alignment = WRAP
    r += 1
wb.save(OUT)
print("saglabāts")
