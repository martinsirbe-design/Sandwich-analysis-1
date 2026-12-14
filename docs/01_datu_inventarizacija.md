# 1. Datu inventarizācija — `Sandwich tests` (stāvoklis 2026-12-14)

Avota mape: `OneDrive - RTU / Dati 2026 / Sandwich tests` — 950 faili, ~650 MB.
Pilns failu saraksts ar klasifikāciju: `outputs/inventory.csv` (ģenerē `scripts/01_inventory.py`).

## 1.1. Testēšanas metodes un failu tipi

| Metode | Ko mēra | Neapstrādātie faili | Apstrāde līdz šim |
|---|---|---|---|
| **Polytec lāzera vibrometrs** (modālā analīze, ASTM E1876) | f lieces/vērpes formām → E_D, G_D, slāpēšana η_f, η_t | `*.svd` (385), modu animācijas `*_<f>_Hz.avi` (327), FFT eksports `<datums>.xlsx` | `<datums> politek.xlsx` (pusjaudas metode katrai lapai + lapa `All`) |
| **Instron 4-punktu liece** (pielāgots EN 408, l = 180 mm, l1 = l2 = 60 mm) | F–δ, MOR, E_S (globālais) | `*.is_flex_Results.csv`, `*.is_flex_RawData/Specimen_RawData_N.csv`, `.is_flex/.id_flex/.im_flex` projekti | Bluehill rezultāti + Excel `Sandwich-E-calculation*.xlsx` |
| **I-Metrum video ekstensometrs / DIC** (vienlaikus ar Instron) | 11 (vai 33) virtuālo LVDT izlieces tīrās lieces zonā → izliekums κ → EI, E_DIC | `CSV/*.csv`, `I-Metrum/*.daq/.vgc/.vgtest` | MATLAB `RTU_Bending_Stiffness_2026_sandwich.m` (viens fails, cietais ceļš `E:\`) |
| **Izmēri un masa** | L, b, t (3 mērījumi), m0 | `izmēri *.xlsx`, `sagriestie paraugi.xlsx` | ρ aprēķins kopsavilkumos |

## 1.2. Testu sesijas

| Sesija | Metode | Paraugi | Piezīmes |
|---|---|---|---|
| 2026-01-07 | Polytec | 1.1-FF-10, 1.x-x-10, 2.x-A/B/E-5/7.5/10 (paneļi pirms zāģēšanas) | Mapes `Sandwich/07.01.2026` un `Samdwich2/07.01.2026` ir **identiskas kopijas** |
| 2026-01-22 | Instron + Metrum | 30: 1.3-x-10, 1.3-FF-10, 2.2/2.3/2.4-A/B-5/7.5/10 | Metrum `2.2-A-5-5-1 kluda.csv` atzīmēts kā kļūdains |
| 2026-02-11 | Polytec | P4, SW2–SW4 | Mape atrodas zem `09.03.2026/11.02.2026` (nepareiza vieta) |
| 2026-02-16 | Polytec + Instron + Metrum | M1–M6, P1–P3, SW3.x, SW4.x | Metrum ar **33 LVDT** — `.m` skripta pieņēmums (11 LVDT, solis 6 mm) neder |
| 2026-02-17/18 | Polytec | 2.2E/2.3E/2.4E-1/2 (16 mm biezi) | Izmēru fails `18.02/11.02.2026 izmēri.xlsx` — nosaukums neatbilst sesijai |
| 2026-02-23 | Polytec | 2.x-E5-n, 2.x-E7.5-n | |
| 2026-02-25 | Instron + Metrum | tie paši 12 E5/E7.5 paraugi | |
| 2026-03-06 | Polytec | 1L10-1…4 (+ 5) | |
| 2026-03-09 | Instron + Metrum | 1L10-1…4 | |
| 2026-03-16 | Polytec | UK-L-5-n, UK-L-7.5-n | Nav statisko testu |
| 2026-03-24 | Polytec | P-5-1…4, P-7.5-1…4 (papele) | |
| 2026-03-31 | Instron + Metrum | P-5-1…4, P-7.5-2…4 | |
| — | Polytec | ozols-1…6 (`Ozols/`) | Atsauces materiāls, bez datuma |

## 1.3. Paraugu apzīmējumi

`<dēlis>.<paraugs>-<lokācija><serde>-<atkārtojums>`, piem. `2.3-E7.5-1`: dēlis 2, paraugs 3, lokācija E,
serde 7.5 mm, 1. atkārtojums. Lokācijas: A, B (2:3 paneļi — vērpes formai), C, D, E, F (L ≥ 20t sijas),
x / FF — līmes variācijas (šķidrā līme / 3 kārtas fenola papīra). Polytec failu sufiksi: `x, xx, xxx` —
atkārtoti lieces mērījumi (vai augstākas formas — **jāprecizē**), `v, vv` — vērpe, `h` — **jāprecizē**.
Parsētājs: `sandwich/naming.py`.

## 1.4. Atrastās datu kvalitātes problēmas

Šīs ir jāizlabo/jāapstiprina pirms gala analīzes (avota faili netika mainīti):

**Paraugu nosaukumi (Instron rezultātos)**
- 22.01: `1.3-10-x-3` (jābūt `1.3-x-10-3`), `2.3B-3-10-1` pret `2.3.B-3-10-2`, `2.5-A-5-5-3` (sērijā 2.2? — nav dēļa 2.5), viena rinda bez nosaukuma (Fmax 1252 N, starp 2.4-A-5-5-3 un 2.2-A-5-5-2 → visticamāk `2.2-A-5-5-1`).
- 25.02: `2.2-7.5-1` (trūkst `E`).
- 31.03: `P-7.5-2` divreiz (1. rinda — pārtraukts tests, Fmax 7.5 N); `P-5-1` biezums 16.82 mm (pārējiem ~6.0 → drukas kļūda); `P-5-2` E = 90 GPa (nekorekts automātiskais fits).
- Statiskie P-5-x testi: Fmax 9–13 N, MOR 0.4–2.9 MPa — testi, visticamāk, neizdevās (vai cits slogošanas režīms); Metrum fits r² ≈ 0.65.

**Kopsavilkuma darbgrāmatas**
- `Sandwich-E-calculation 31.03.2026.xlsx`, lapa `E`, sesija 24.03: P sērijas rindās kopēšanas kļūda — visām rindām Instron = 7.722, Instron cal. = 78.41, Metrum = 83.43; kolonnā ηt ievietotas MOR vērtības.
- `Instron-E_aprēķins.xlsx` (lapa `E`) un `ozols tabula.xlsx` (lapa `Kopa`) — `#REF!` kļūdas.
- 1L10 sērija: G = 0, E_D (Polytec) = 2.7 GPa pret E_S = 4.4 / E_DIC = 3.9 GPa. Pārrēķinot pēc ASTM E1876 ar f = 472.5 Hz, m = 32.38 g, L = 278.8, b = 18.0, t = 11.5 mm sanāk **E_D ≈ 5.5 GPa**; 2.7 GPa iegūst, ja b un t ir samainīti. Jāpārbauda, vai mērīta plakņu (b) vai biezuma (t) virziena forma.
- Vairākas viena faila versijas: `Apkopojums.xlsx` / `Apkopojums 09.01.2026.xlsx`; `Sandwich data all.xlsx` / `… 09.02.2026.xlsx` / `… 09.02.2026_1 (1).xlsx`; `Sandwich-E-calculation (4).xlsx` / `… 31.03.2026.xlsx`; `Rezultātu grafiki.xlsx` divās vietās; `Aspen-sandwich-labots2.xlsx` divās mapēs (atšķiras saturā). Nav skaidrs, kura ir galīgā.

**Metrum**
- 16.02 faili ar 33 LVDT: ar `.m` pieņēmumu (vienmērīgi 60 mm garumā) EI sanāk nefizikāls (arī negatīvs). Jānoskaidro LVDT novietojums (`*.vgtest` projektā) — Excel vērtība M1 = 7.68 GPa iegūta citādi.
- `.m` skripts apstrādā vienu failu ar cietu ceļu; tiek izmantots `row_skip = 53`, kas der ne visiem failiem (25.02 dati sākas no 49. rindas) — Python versija atrod derīgās rindas automātiski.

**Mapju struktūra**
- Pārrakstīšanās kļūdas mapju nosaukumos (`Samdwich2`, `Sendwich16.02.2026`), sesijas mapes sajauktas ar metožu mapēm (`I-Metrum/`, `Sandwich 25.02.2026/`), dublēta `07.01.2026`, pagaidu faili (`~$17.02.2026.xlsx`, `TFR*.tmp`).

**Polytec frekvenču izšķirtspēja**
- Pusjaudas joslā ir tikai 4–7 FFT punkti → η nenoteiktība ~±10–15 %. Python pārrēķins ar interpolāciju atšķiras no Excel par 0.5–2 % (piem., 1L10-1: 0.01389 pret 0.01397).

## 1.5. Ieteicamā datu struktūra

Neapstrādātos datus **nepārvietot** (OneDrive saites, atskaites atsaucas uz tiem); tā vietā ieviest
vienotu reģistru un, ja vēlas, jaunu sakārtotu kopiju:

```
Sandwich tests/
├── 00_raw/                         # tikai lasāms, oriģinālie faili
│   ├── polytec/<YYYY-MM-DD>_<sērija>/   (*.svd, *.avi, FFT *.xlsx, Settings.set)
│   ├── instron/<YYYY-MM-DD>_<sērija>/   (Bluehill projekts, Results.csv, RawData/)
│   ├── metrum/<YYYY-MM-DD>_<sērija>/    (CSV + .daq/.vgc/.vgtest)
│   └── dimensions/<YYYY-MM-DD>.xlsx
├── 01_metadata/
│   ├── specimens.csv               # 1 rinda = 1 paraugs: id, ģimene, serdes suga, serde_mm,
│   │                               #   līme, lokācija, dēlis, L, b, t, m, ρ, statuss
│   ├── aliases.csv                 # nepareizs nosaukums -> pareizais id (sk. 1.4)
│   └── tests.csv                   # 1 rinda = 1 tests: id, metode, sesija, fails, derīgs(j/n), piezīmes
├── 02_processed/                   # ģenerē kods (šis repozitorijs) — neredigēt ar roku
└── 03_reports/                     # atskaites, attēli
```
