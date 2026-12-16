"""Otrais vienreizējais reģistra papildinājums (2026-12-16) UZ VIETAS.

1) lietotāja atbildes: visi finiera slāņi 1.4 mm; FF — 3 papīra kārtas arī starp finieriem; šķidrā līme 0 mm;
   UK-L slāņu skaits un temperatūras bija Excel automātiskās turpināšanas kļūda;
2) P-5, P-7.5 un UK-L materiāli no Y. Veselova bakalaura darba (Sandwich tests/Veselov_Yehor_231AMB076.pdf);
3) atvērto pārbaužu un nākamo soļu atjaunināšana.   python scripts/07_registry_update_20261216b.py
"""
import sys
from pathlib import Path

import openpyxl
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "registry" / "paraugu_registrs.xlsx"
fill = lambda c: PatternFill("solid", fgColor=c)  # noqa: E731
PROP, FILL, AUTO, OK = fill("DDEBF7"), fill("FFF2CC"), fill("F2F2F2"), fill("E2EFDA")
WRAP = Alignment(wrap_text=True, vertical="top")

wb = openpyxl.load_workbook(OUT)
P, S, C, W, K = (wb[n] for n in ("Paraugi", "Sērijas", "Pārbaudes", "Nākamie soļi", "Kodi"))
if any("Veselov" in str(c.value) for c in S["M"]):
    sys.exit("Papildinājums jau ir ieviests.")


def put(ws, ref, v, f=None, nf=None, old=False):
    c = ws[ref]
    if old and c.value not in (None, v):
        c.comment = Comment(f"Iepriekš ievadīts: {c.value}", "reģistrs", width=300, height=80)
    c.value = v
    c.font = Font(name="Arial", size=10)
    c.alignment = WRAP
    if f:
        c.fill = f
    if nf:
        c.number_format = nf


row = {S[f"A{r}"].value: r for r in range(2, S.max_row + 1)}

# --- 1. lietotāja atbildes
r = row["1.x-FF-10"]
put(S, f"V{r}", 3, OK); put(S, f"W{r}", 3, OK)
put(S, f"H{r}", "1.4 (0°) / 3×0.2 / 1.4 (90°) / 3×0.2 / serde / 3×0.2 / 1.4 (90°) / 3×0.2 / 1.4 (0°); 0° gar L; "
                "0.2 = līmes papīrs", OK)
put(S, f"W{row['1.x-X-10']}", 0, OK)
S["W1"].comment = Comment("FF: 3 kārtas (arī starp finieriem), X: šķidrā līme, biezums 0 — apstiprinājis lietotājs.",
                          "reģistrs", width=360, height=80)
for s in ("SW", "Balsa-B1"):
    put(S, f"K{row[s]}", "135 °C, 20 bar, 8.5 min", OK, old=True)

# --- 2. Veselova darbs
PDF = "Y. Veselova bakalaura darbs (RTU 2026), Veselov_Yehor_231AMB076.pdf"
FLAX = "linu audums FLAXDRY-UD180 (vienvirziena, 180 g/m², 0.36 mm, Eco-Technilin / Easy Composites UK)"
for s, idx in (("P-5", "2.4"), ("P-7.5", "3.3")):
    r = row[s]
    put(S, f"C{r}", "Hibrīdapse", OK)
    put(S, f"F{r}", FLAX, OK)
    put(S, f"H{r}", "1 slānis / serde / 1 slānis (darbā: viena apakšējā un viena augšējā auduma loksne)", PROP)
    put(S, f"I{r}", "epoksīda sveķi Kompozits LG 815 / HG 737 (100:25)", OK)
    put(S, f"J{r}", "sveķi : audums 2.5 : 1 pēc masas (≈ 450 uz auduma slāni)", OK)
    put(S, f"K{r}", "vakuuma maiss + atsvari, istabas temperatūra, 48 h, bez pēccietināšanas", OK)
    put(S, f"M{r}", f"RTU laboratorija; {PDF}", OK)
    put(S, f"N{r}", f"3. izgatavošanas mēģinājums (4.3.3. nod.); serdes indekss {idx}", OK)
    put(S, f"O{r}", "Linu–epoksīda sendvičs", OK)
for s in ("UK-L-5", "UK-L-7.5"):
    r = row[s]
    put(S, f"C{r}", "Hibrīdapse", PROP)
    put(S, f"F{r}", FLAX, PROP, old=True)
    put(S, f"H{r}", "2 slāņi / serde / 2 slāņi", OK, old=True)
    put(S, f"I{r}", "epoksīda sveķi Huntsman Araldite LY 1564 SP / Aradur 3486 BD", PROP)
    put(S, f"J{r}", "sveķi : audums 2 : 1 pēc masas (≈ 360 uz auduma slāni)", PROP)
    put(S, f"K{r}", "20 °C, vakuuma maiss + atsvari (spēks nav zināms), 24 h; pēc tam 50 °C, 5.5 h", PROP, old=True)
    put(S, f"M{r}", f"RTU laboratorija; {PDF}", PROP)
    put(S, f"N{r}", "Iespējams, 2. izgatavošanas mēģinājums (4.3.2. nod.): 5 un 7.5 mm serde, indekss 3.3; paneļi "
                    "sametās un segums vietām atslāņojās. Nosaukums UK-L darbā nav minēts.", PROP)
    put(S, f"O{r}", "Linu–epoksīda sendvičs", PROP)
put(S, f"C{row['1L10']}", "Hibrīdapse", PROP)
for s in ("P-5", "P-7.5", "UK-L-5", "UK-L-7.5", "1L10", "M"):
    r = row[s]
    put(S, f"G{r}", f'=IF(AND(ISNUMBER(R{r}),ISNUMBER(D{r})),(R{r}-D{r})/2,"")', PROP, "0.00")
    S[f"G{r}"].comment = Comment("Viens segums = (vid. t − serde nom.) / 2; pieņemts, ka serde nav saspiesta.",
                                 "reģistrs", width=320, height=70)
for r in range(2, P.max_row + 1):
    if P[f"D{r}"].value in ("P-5", "P-7.5", "UK-L-5", "UK-L-7.5") and P[f"J{r}"].value is None:
        put(P, f"J{r}", "Hibrīdapse", OK if P[f"D{r}"].value[0] == "P" else PROP)
dv = DataValidation(type="list", formula1="=Sērijas!$A$2:$A$60", allow_blank=True)  # openpyxl to pazaudē
P.add_data_validation(dv)
dv.add(f"D2:D{P.max_row}")

for r in range(2, K.max_row + 1):
    t = {"UK": f"Veselova darba paraugi ({PDF})",
         "L (1L10, UK-L)": "iespējams, L = lini (UK-L segums pēc darba ir linu audums)",
         "P-5 / P-7.5": "hibrīdapses serde + linu audums ar epoksīdu, 3. mēģinājums (nav papele)"}.get(K[f"A{r}"].value)
    if t:
        put(K, f"C{r}", t, OK if K[f"A{r}"].value != "L (1L10, UK-L)" else PROP)

# --- 3. Pārbaudes
D = "Izpildīts"
done = {
    "Slāņu secībā pēdējais": ("Visi finiera slāņi ir 1.4 mm", D, "Modelis bez izmaiņām."),
    "Pieņemts: FF": ("FF: 3 kārtas arī starp finieriem; šķidrā līme 0 mm", D,
                     "FF: t nom. 17.2 → 18.0 mm. X: starp finieriem atstāta 1 papīra kārta; ja arī tur būtu "
                     "šķidrā līme, t nom. = 15.6 < izmērītā 15.85 mm."),
    "Uzbūvē ievadīts 3": ("Excel kļūda, vērtības nepieaug", D, "UK-L-5 un UK-L-7.5: 2 / serde / 2."),
    "Temperatūras 20/21/22": ("Excel vilkšanas kļūda", D, "UK-L 20 °C; SW un Balsa-B1 135 °C."),
    "Trūkst: P-5": ("Skat. Veselova darbu", D, "P-5, P-7.5 un UK-L aizpildīti no darba. 1L10 līme vēl trūkst."),
    "Katrīnas aprakstā šīs sērijas nav": (None, D, "Aizpildīts; atlikusi 1L10 līme."),
}
hit = 0
for r in range(2, C.max_row + 1):
    for key, (ans, st, res) in done.items():
        if key in str(C[f"C{r}"].value):
            if ans:
                put(C, f"E{r}", ans, OK)
            put(C, f"D{r}", st, OK); put(C, f"F{r}", res)
            hit += 1
assert hit == len(done), hit
new = [
    ("UK-L-5, UK-L-7.5", "Sērijas", "Vai UK-L ir Veselova darba 2. mēģinājums (Araldite epoksīds, 50 °C pēccietināšana)? "
     "Sakrīt serdes 5 un 7.5 mm un 24 h cietēšana, bet nosaukums darbā nav minēts. Darbā segums ir linu audums, "
     "reģistrā bija ievadīts kaņepju audums.", "Jāapstiprina"),
    ("UK-L, P-5, P-7.5", "Sērijas", "Auduma slāņu skaits: darbā aprakstīta viena loksne katrā pusē, lietotāja "
     "ievadītais UK-L ir 2 / serde / 2. Izmērītais segums ≈ 0.5 mm der abiem.", "Jāapstiprina"),
    ("1L10, M", "Sērijas", "Vai audums ir kaņepju vai linu? 1L10 līme nav zināma.", "Jāapstiprina"),
    ("P-5-1…4, UK-L", "Orientācija", "Pret P-7.5 P-5 sijām pirmā frekvence atbilst ≈ 5× mazākam modulim un R_m ir ≈ 4× mazāka, "
     "lai gan materiāls ir tas pats. Iespējams, P-5 sijas izzāģētas šķērsām vienvirziena linu šķiedrām. Pārbaudīt "
     "šķiedru virzienu paraugos; tas pats UK-L sijām.", "Jāpārbauda"),
    ("P-5, P-7.5, UK-L", "Orientācija", "Darbā (4.3.1.) blakus kubiņiem mainīts šķiedru virziens par 90° (zigzags); "
     "lietotājs norādījis, ka serdes šķiedras visur ir biezuma virzienā. Reģistrā atstāts lietotāja norādītais.", "Zināšanai"),
    ("P-5-1", "Rezultāts", "Darba 5.2. tabulā R_m = 2.46 MPa; no Fmax = 13.22 N un b, t = 20.04 × 6.02 mm iznāk 3.28 MPa. "
     "P-5 vidējais: 2.71, nevis 2.52 MPa.", "Zināšanai"),
    ("1.3-X-10-1", "Rezultāts", "Instron ievadīti noapaļoti izmēri 23.00 × 15.00 mm; izmērīts 23.52 × 15.80 mm. "
     "R_m = 39.64, nevis 45.01 MPa; X-10 vidējais 42.88, nevis 44.66 MPa.", "Zināšanai"),
    ("SW3.1–SW4.3, P1–P3", "Rezultāts", "Failā 'Sandwich-E-calculation 31.03.2026.xlsx' visām 9 sijām E = 12·D/(b·h³) dalīts ar cita "
     "parauga izmēriem (b = 36.55, h = 13.32 mm). Ar pareizajiem izmēriem un to pašu D: balsas E_S vidēji 11.9 GPa "
     "(bija 5.61), P-A 12.9 GPa (bija 10.42). Tās pašas vērtības ir Katrīnas tabulās.", "Jālabo"),
    ("16.02. sesija (SW, P)", "Rezultāts", "Arī ar pareiziem izmēriem statiskais E (Instron automātiskais 13–15, DIC 17–19 GPa) ir krietni "
     "lielāks par dinamisko (balsa ≈ 9, P-A ≈ 11 GPa); apses sērijām tā nav. SW sijas ir tikai ≈ 183 mm garas. Vai 16.02. "
     "balstu attālums tiešām bija 180 mm un slodzes punkti ik pēc 60 mm?", "Jāapstiprina"),
]
for a, b, t, st in new:
    r = C.max_row + 1
    for col, v in zip("ABCDEF", (a, b, t, st, None, None)):
        put(C, f"{col}{r}", v, FILL if col == "E" and st == "Jāapstiprina" else AUTO)
C.auto_filter.ref = f"A1:F{C.max_row}"

R = wb["Rezultāti"]
bad = {"SW3.1", "SW3.2", "SW3.3", "SW4.1", "SW4.2", "SW4.3", "P1", "P2", "P3", "Balsa-B1", "P-A"}
for r in range(2, R.max_row + 1):
    if R[f"A{r}"].value in bad:
        old = R[f"T{r}"].value
        put(R, f"T{r}", "; ".join(x for x in (old, "E_DIC un E_S NELIETOT: avotā rēķināts ar cita parauga b, h — sk. Pārbaudes") if x))

# --- Nākamie soļi
put(W, "C2", "Lapa 'Pārbaudes', statuss 'Jāapstiprina': vai UK-L ir Veselova 2. mēģinājums, auduma slāņu skaits, "
             "linu vai kaņepju audums 1L10 un M sērijām, balstu attālums 16.02. testos. Apskatīt šķiedru virzienu P-5 sijās.")
put(W, "C3", "Masa 11 paraugiem (UK-L visi, P-5-5, P-7.5-5) un 1L10 līme.")
put(W, "C10", "R_m: P3 un P-A (31.37 → 40.2 MPa) un 1.3-X-10-1 (45.0 → 39.6 MPa) Katrīnas darbā; "
              "P-5-1 (2.46 → 3.28 MPa) Veselova darbā. E_S un E_DIC: visas SW un P sijas (nepareizi b, h Excel failā).")
wb.save(OUT)
print("saglabāts")
