# Sandwich — sendvičpaneļu eksperimentālo datu apstrāde un analīze (RTU, 2026)

Hibrīdapses / papeles / balsas serdes sendvičpaneļi ar bērza saplākšņa ārējām kārtām.
Trīs testēšanas metodes: **Polytec** vibrometrija (E_D, G_D, η), **Instron** 4-punktu liece (E_S, MOR)
un **I-Metrum** DIC (E_DIC).

Neapstrādātie dati glabājas OneDrive (`Dati 2026/Sandwich tests`) un **netiek** kopēti repozitorijā.
Kods tos tikai lasa.

## Dokumentācija
- [docs/01_datu_inventarizacija.md](docs/01_datu_inventarizacija.md) — kas ir datos, testu sesijas, atrastās kļūdas, ieteicamā struktūra
- [docs/02_analizes_scenariji.md](docs/02_analizes_scenariji.md) — tālākās analīzes scenāriji un secība
- [docs/03_publikacija.md](docs/03_publikacija.md) — publikācijas apraksts latviski: hipotēze, metodes, rezultāti, attēlu un tabulu avoti

## Struktūra
```
sandwich/            Python pakotne
  config.py          datu ceļš (SANDWICH_DATA_ROOT), testa ģeometrija
  naming.py          paraugu apzīmējumu parsēšana
  io_instron.py      Bluehill Results/RawData CSV
  io_metrum.py       Metrum CSV -> izliekums -> EI, E_DIC  (.m skripta Python versija)
  io_polytec.py      FFT spektri -> f0, η (pusjauda), E_D/G_D pēc ASTM E1876
  io_svd.py          Polytec *.svd (OLE) -> skenēšanas punkti, modas forma, kameras attēls
  mac.py             MAC un analītiskās modu veidnes (liece B1–B4, vērpe T1–T3, W1)
scripts/
  01_inventory.py        visu failu klasifikācija -> outputs/inventory*.csv
  02_static_bending.py   Instron + Metrum -> outputs/static_bending.csv   (papildu mape: E:\Sandwich)
  04_report_data.py      tabulas grafiskajai situācijas atskaitei -> outputs/report/
  08_build_report.py     report/template.html + dati + d3 -> outputs/report/index.html (viens fails, atveras bez interneta)
  05_registry.py         paraugu reģistra sākumversija -> registry/paraugu_registrs.xlsx (nepārraksta bez --force)
  03_svd_mac.py          .svd modu formas -> MAC klasifikācija -> outputs/svd_mac.csv (papildu: E:\Polytec\Sandwich)
matlab/              oriģinālais MATLAB skripts (atsaucei)
```

## Palaišana
```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONIOENCODING = "utf-8"
# ja dati citā vietā: $env:SANDWICH_DATA_ROOT = "D:\...\Sandwich tests"
.venv\Scripts\python scripts\01_inventory.py
.venv\Scripts\python scripts\02_static_bending.py E:\Sandwich
.venv\Scripts\python scripts\03_svd_mac.py E:\Polytec\Sandwich
```

## Paraugu reģistrs

`registry/paraugu_registrs.xlsx` — viena rinda katram paraugam (sijas un paneļi), sēriju materiālu apraksts,
visi atsevišķie izmēru mērījumi, nosaukumu aizstājvārdi un atvērtās pārbaudes. Pelēkās šūnas — no datiem,
zilās — priekšlikumi pārbaudei, dzeltenās — jāaizpilda. Kad reģistrs aizpildīts, tas ir paraugu datu avots
apstrādes skriptiem (kanoniskie ID: `sandwich.naming.canonical_id`).

Lapa „Rezultāti” ielasa iepriekšējo rezultātu apkopojumu (`Documents/RTU/Bakalaura darbi 2026/Katrīna MA/
Rezultātu grafiki.xlsx`), un materiālu apraksts lapā „Sērijas” ir ņemts no tās pašas mapes
„Sendvičpaneļu eksperimentālo datu rezultāti un analīze.docx”. Δρ un ΔR_m kolonnas salīdzina šos skaitļus ar
reģistra izmēriem un Instron izejas failiem; sijas nosaukums tiek pārbaudīts pēc R_m.

**Reģistrā ir lietotāja ievadīti dati — to papildina uz vietas, nevis pārbūvē** (`05_registry.py --force` tos zaudētu;
kopija tiek saglabāta). Slāņu modelis (`scripts/06_registry_update_20261216.py`): saplākšņa slānis 1.4 mm, līmes papīrs
0.2 mm, presējot visi slāņi deformējas proporcionāli, k = t izmērītais / t nominālais. P-5 un P-7.5 materiāli
(`scripts/07_registry_update_20261216b.py`) ir no Y. Veselova bakalaura darba.
Statiskā liece: 180 mm laidums, 16.02.2026 (SW, P, M) un 2.2-E-10-1/-2 150 mm (`sandwich/config.py`), slodzes punkti trešdaļās;
rezultāti reģistra lapās „Statika” un „Statika pa sērijām” (`scripts/10_registry_static.py`). P-5/P-7.5 ir indikatīvas.
**UK-L sērija ir izslēgta no analīzes** (izcelsme nav droši zināma; `scripts/09_registry_exclude_ukl.py`).

## Ansys modelis

`ansys/sandwich_4pt.inp` — 2D APDL modelis (4-punktu liece un pašfrekvences, vaļējas vai salīmētas serdes kubiņu šuves).
Viena sija: Ansys Mechanical APDL → File → Read Input from…; visas sērijas: `python ansys/run_ansys.py` (vajadzīga licence, RTU VPN).
Rezultāti nonāk `report/data/ansys/`; skaidrojums pa soļiem ir atskaitē (`python scripts/08_build_report.py`).

## Publikācijas aprēķini

`scripts/16_damping.py` — zuduma koeficients η (pusjauda + SDOF pārbaude) un E_dyn, κG, bīdes enerģijas daļa φ no Timošenko sijas;
`scripts/17_paper_stats.py` — sēriju salīdzinājums, dinamika pret statiku, korelācijas. Rezultāti: `report/data/paper/`.
`scripts/18_literature_check.py` — balsas rezultāti pret publicētiem bīdes slāpēšanas datiem (Monti u. c. 2017).
`scripts/19_core_thickness.py` — serdes biezuma ietekme vienas plēves apses sērijās (tendences pa paneļu vidējiem, Pīrsona matrica `core_thickness_corr.png`, η pret φ pēc biezuma `core_thickness_eta_phi.png`, A5/A7.5 pret A10 starpības).
`scripts/20_manuscript_figures.py` — Figure 2 un 3 kā PNG Word versijai; `scripts/21_word_manuscript.py` — Word manuskripts no Claude dokumenta XML (`report/manuscript/`).
