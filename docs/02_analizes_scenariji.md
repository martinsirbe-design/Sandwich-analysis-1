# 2. Tālākās analīzes scenāriji

Pamats: esošā atskaite *“Sendvičpaneļu eksperimentālo datu rezultāti un analīze”* (Pīrsona matricas,
E_D–E_S salīdzinājums, G_D, Rm, η pret E/ρ) un dati, kas aprakstīti `01_datu_inventarizacija.md`.
Scenāriji sakārtoti pēc prioritātes: A ir priekšnoteikums visam pārējam.

---

## A. Vienots, reproducējams datu cauruļvads (prioritāte 1)

Mērķis — katra skaitļa izcelsmi var izsekot līdz neapstrādātajam failam; Excel kopsavilkumus aizstāj ģenerēta tabula.

1. **Paraugu reģistrs** `specimens.csv` + `aliases.csv` (sk. 1.4. problēmas). Izmēri = 3 mērījumu vidējais, ρ = m/(L·b·t).
2. **Polytec**: formas tipu katram mērījumam noteikt ar MAC no `.svd` (`scripts/03_svd_mac.py`) — nevis pēc faila nosaukuma; visus FFT spektrus apstrādāt vienādi — f₀, η (pusjauda ar interpolāciju), E_D un G_D pēc ASTM E1876 (`sandwich/io_polytec.py`). Salīdzināt ar `* politek.xlsx` vērtībām → atšķirību tabula.
3. **Instron**: no RawData pārrēķināt E_S vienotā diapazonā (0.1–0.4 Fmax), nevis Bluehill “Automatic”; MOR, enerģija līdz Fmax.
4. **Metrum**: EI no M–κ (`sandwich/io_metrum.py`, `.m` skripta Python versija) visiem failiem; atrisināt 33-LVDT ģeometriju.
5. **Gala tabula** `02_processed/specimen_properties.csv`: ρ, E_D, G_D, η_f, η_t, E_S, E_DIC, MOR, f-formas — viena rinda uz paraugu, ar kvalitātes karodziņiem.

*Rezultāts*: visi atskaites attēli (2.–8. att.) ģenerējami ar vienu komandu.

## B. Metožu salīdzinājums: E_D ↔ E_S ↔ E_DIC (prioritāte 1)

> **Svarīgi:** ASTM E1876 dinamiskā moduļa formula pieņem viendabīgu Eulera–Bernulli siju. Sendvičpaneļiem
> (slāņaina uzbūve, mīksta serde, bīdes deformācija) tā nav korekta — E_D pēc šī standarta ir tikai šķietamais
> (ekvivalentais) modulis un nav tieši salīdzināms ar E_S/E_DIC. Pareizā pieeja — scenārijs C (D un S no vairākām modām).

- Bland–Altman diagrammas (nobīde ± 1.96 SD) katrai metožu pārei, atsevišķi 1. grupai (C–F sijas) un 2. grupai (A/B paneļi).
- Atskaitē minētā 4–5 % atšķirība E_D > E_S: pārbaudīt ar bootstrap ticamības intervālu; vai atšķirība atkarīga no serdes biezuma (5 / 7.5 / 10 mm) un L/t.
- Ģeometrijas ietekme: E_D atkarībā no L/t un b/t (ASTM E1876 nosacījumi L ≥ 20t, b ≤ 5t) — kvantitatīvi pamatot 1. secinājumu.
- 1L10 sērijas pretrunas izpēte (b/t samainīti? plaknes forma?).

## C. Bīdes deformācija un serdes bīdes modulis no esošajiem datiem (prioritāte 2 — jauns rezultāts)

Instron mēra **kopējo** izlieci (liece + bīde visā laidumā), Metrum — **tīro lieci** starp slodzes punktiem.
Sendvičiem ar mīkstu serdi bīdes ieguldījums ir būtisks, tāpēc E_S < E_DIC (25.02 dati: E_S (Instron cal.) 6.9–10.7 GPa, E_DIC 8.7–13.2 GPa).

- Timošenko / sendviča teorija 4-punktu liecei: δ = F·a(3l² − 4a²)/(48·D) + F·a/(2·S),
  kur D — lieces stingums (no Metrum), S — bīdes stingums → **serdes bīdes modulis G_c = S·t_c/(b·d²)**.
- Salīdzināt G_c ar Polytec G_D (vērpe) un ar serdes biezumu; tas dotu bīdes parametru validāciju, kuras atskaitē trūkst (“Attiecīgajam parametram nav validācijas eksperimenta”).
- Papildus: modālā frekvenču attiecība f₂/f₁ (MAC apstiprinātas B1, B2) ir zem Eulera–Bernulli 2.76 (E5: 2.55) — no B1…B4 frekvencēm ar Timošenko sijas modeli var identificēt E un G vienlaikus (neatkarīga G pārbaude).

## D. Analītisks / FEM sendviča modelis (prioritāte 2)

- Klasiskā laminātu teorija: ārējās kārtas — bērza saplāksnis (0°/90°), serde — apses gala šķiedra (E_T, G_LT no iepriekšējās hibrīdapses izpētes). Prognozēt D, S un f₁ pie serdes 5 / 7.5 / 10 mm un salīdzināt ar mērījumiem.
- Ansys modelis jau eksistē (`Documents/Ansys files/Sandwich`) — modālā analīze tiem pašiem izmēriem, kalibrēt serdes konstantes pēc E_D un G_D (inversā identifikācija).
- Parametriska optimizācija: serdes biezums ↦ (masa, stingums, η) — Pareto līkne.

## E. Slāpēšanas analīze (prioritāte 2)

- η_f pret E/ρ (atskaitē r² = 0.76) — pārbaudīt ar visiem paraugiem un ar formas kārtu (frekvences atkarība η(f)).
- **Modālās deformācijas enerģijas (MSE) metode**: η_panelis = Σ ηᵢ·Uᵢ/U — atdalīt serdes un līmes devumu; izskaidrotu, kāpēc šķidrā līme (X sērija) un balsa dod augstāku η.
- Mērījumu atkārtojamība: katram paraugam ir 2–6 atkārtojumi (`x, xx, xxx…`) → atkārtojamības SD un ICC; η nenoteiktība no FFT izšķirtspējas (4–7 punkti joslā) — novērtēt, vai nepieciešama cita metode (piem., aproksimācija ar Lorenca līkni vai logaritmiskais dekrements no laika signāla `.svd` failos).

## F. Statistiskais modelis faktoru ietekmei (prioritāte 3)

Faktori: serdes biezums, serdes suga (apse / papele / balsa), līme (standarta / FF / X), dēlis (vieta baļķī), lokācija panelī (A–F).
- Ar mazu n uz grupu: Kruskal–Wallis + Dunn post-hoc, vai lineārs jaukto efektu modelis `īpašība ~ serde + līme + (1|dēlis)` ar ρ kā kovariāti (ANCOVA) — atdala “blīvāks → stingrāks” no īstā faktora efekta.
- Pīrsona matricām pievienot Spīrmena korelāciju, p-vērtības un ticamības intervālus (n ir mazs — dažas r vērtības nav būtiskas).
- PCA / klasterizācija pēc visām īpašībām — vai sērijas veido atsevišķas grupas.

## G. Specifiskās īpašības un materiāla efektivitāte (prioritāte 3)

- E/ρ, G/ρ, MOR/ρ, un paneļa efektivitātes indeksi (E^(1/3)/ρ — stingums pie fiksēta platuma, MOR^(1/2)/ρ).
- Atskaites secinājumu (“+23 % masa pret balsu pie līdzīga stinguma, −20 % stiprība, η 1.02 % pret 1.79 %”) reproducēt no ģenerētās tabulas ar nenoteiktību.
- Ashby tipa diagramma: hibrīdapse, papele, balsa, ozols (atsauce), bērza saplāksnis.

## H. Lieces līkņu un sabrukuma analīze (prioritāte 3)

- No Instron RawData: nelinearitātes sākums (proporcionalitātes robeža), enerģija, duktilitāte, pēcmaksimuma uzvedība.
- No Metrum LVDT: deformētās formas evolūcija, lokālas iespiešanās pie slodzes punktiem, asimetrija → sabrukuma veida klasifikācija (ārējās kārtas plīsums / serdes bīde / atslāņošanās). Papildināt ar foto, ja ir.

## I. Atskaites automatizācija

- Visi attēli un tabulas ģenerēti no `02_processed/` (matplotlib, vienots stils), ielikti atskaites veidnē.
- Katram skaitlim atsauce uz avota failu un koda versiju (git commit).

---

## Ieteicamā secība

| Solis | Saturs | Atkarīgs no |
|---|---|---|
| 1 | Paraugu reģistrs + nosaukumu labojumi (A1) | lietotāja apstiprinājums par 1.4 problēmām |
| 2 | Polytec pārrēķins visām sesijām (A2), salīdzinājums ar Excel | 1 |
| 3 | Instron/Metrum gala tabula (A3–A5), 33-LVDT jautājums | 1 |
| 4 | Metožu salīdzinājums (B) un bīdes modulis (C) | 2, 3 |
| 5 | Slāpēšana (E), statistika (F), efektivitāte (G) | 4 |
| 6 | FEM/analītiskais modelis (D), atskaites automatizācija (I) | 4 |

## Atvērtie jautājumi pētniekam

1. ~~Polytec sufiksi~~ — atbildēts (x = lieces modas, v = vērpe, h = perpendikulārā liece) un pārbaudīts ar MAC (sk. 01, 1.5).
2. 1L10: kā iegūts E_D = 2.7 GPa? Pārrēķins dod 5.3–5.6 GPa, kas ir ~40 % virs E_DIC. Vai 1L sērija ir cits materiāls/uzbūve?
3. ~~16.02 Metrum 33 LVDT~~ — atrisināts (LVDT visā laidumā, izmanto vidējo trešdaļu).
4. P-5-x statiskie testi (Fmax ≈ 10 N): neizdevušies vai cita testa shēma?
5. Kura `Apkopojums` / `Sandwich-E-calculation` versija ir galīgā?
6. `2.5-A-5-5-3` — pareizais apzīmējums?
7. 17.02 `2.2E-2.csv` pret `2.2E-22.csv` — kurš ir derīgais Metrum mērījums?
