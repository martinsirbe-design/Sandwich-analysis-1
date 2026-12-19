# Publikācija: hibrīdapse kā vibrāciju slāpējoša serde sendvičsijās ar bērza finiera ārējām kārtām

**Darba nosaukums (angl.):** *Hybrid aspen as a vibration-damping core for birch-faced sandwich beams: comparison with balsa and poplar*
**Autori:** Martins Irbe, Andrejs Pupurs (Rīgas Tehniskā universitāte)
**Paredzētais žurnāls:** Journal of Sandwich Structures & Materials
**Finansējums:** projekts „Innovations, methodologies and recommendations for the development and management of the sports industry in Latvia” (VPP-IZM-Sports-2023/1-0001)
**Statuss:** manuskripta melnraksts (angļu valodā) ir Claude dokumentā: <https://claude.ai/artifact/BHf6T17vXqMKu1gVejc4ma>; šis fails ir tā kopsavilkums latviski un saikne ar repozitorija aprēķiniem.

## 1. Ideja un hipotēze

Balsa ir ierastā koka serde vieglajos sendvičos, taču tās piegāde ir koncentrēta (ap 90 % no Ekvadoras). Daudzos lietojumos — mēbelēs, iekšdares paneļos, transportlīdzekļu grīdās, iekārtu korpusos — masa ir mazāk svarīga nekā vibrāciju komforts, cena un vietēja izejviela. Ātraudzīgā hibrīdapse (*Populus tremula* × *P. tremuloides*) ir šādu lietojumu kandidāte.

Sendviča zuduma koeficients ir daļu zuduma koeficientu vidējais, svērts ar deformācijas enerģiju. Koksnē bīdes zudumi ir lielāki nekā aksiālie, tāpēc izmērītais η ir atkarīgs ne tikai no serdes materiāla, bet arī no tā, cik lielu modālās enerģijas daļu serde uzņem bīdē (φ). Taisnīgs serdes salīdzinājums prasa zināt φ.

**Hipotēze:** hibrīdapsei ir tāds pats potenciāls kā balsai kā vibrāciju slāpējošai serdei sendvičkonstrukcijās, kur masa nav kritiska.

**Mērķi:**
1. Noteikt sendvičsiju ar trīs hibrīdapses serdes biezumiem dinamisko uzvedību ar lāzera Doplera vibrometriju (LDV) un salīdzināt ar balsas un papeles serdēm un līmes variantiem.
2. Validēt dinamisko stingumu pret statisko 4 punktu lieci.
3. Noteikt, kā apses serdes biezums ietekmē blīvumu, stingumu, stiprību un slāpēšanu.

Fokuss — pilnībā koka sendvičs no vietējiem resursiem (Latvijas bērza finieris un hibrīdapse). Linšķiedras–epoksīda ārējās kārtas ir tikai alternatīva.

## 2. Materiāli

- **Ārējās kārtas:** katrā pusē divi 1,4 mm bērza finieri — ārējais 0° (gar siju), iekšējais 90°.
- **Serde:** šķiedras pa biezumu (gala koksne). Apses kluči 40 × 40 mm, balsas 25 × 50 mm, savā starpā nelīmēti.
- **Apses izcelsme:** 24 gadus veca plantācija Dienvidlatvijā (56°23′ N, 23°7.3′ E), īpašnieks AS „Latvijas Finieris”; pieci baļķi no vējgāzes kopšanas cirtes, 50 mm dēļi, žāvēti līdz 8–9 % mitrumam.
- **Ražošana:** pēc „Latvijas Finieris” saplākšņa tehnoloģijas; testi laboratorijas apstākļos; paneļu mitrums atsevišķi nav mērīts.
- **Līme:** fenola līmplēve (surfactor Germany GmbH), ar sveķiem piesūcināts papīrs, nomināli 0,2 mm, autoru novērtējums ~125 g/m² (marka netiek minēta). Šķidrā līme — fenola-formaldehīda sveķi ~180 g/m².

| Sērija | Serde | Nom. serde, mm | Līme | Presēšana |
|---|---|---|---|---|
| A5 | hibrīdapse | 5 | 1 plēve | 135 °C, 19 bar, 7 min |
| A7.5 | hibrīdapse | 7,5 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| A10 | hibrīdapse | 10 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| A10-FF | hibrīdapse | 10 | 3 plēves | 135 °C, 20 bar, 8,5 min |
| A10-X | hibrīdapse | 10 | šķidrā PF līme pie serdes | 135 °C, 20 bar, 8,5 min |
| Balsa | balsa | 6 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| Poplar | ātraudzīgā papele | 7 | 1 plēve | 135 °C, 20 bar, 8,5 min |

Repozitorija apzīmējumi: A5 = `2.x-5`, A7.5 = `2.x-7.5`, A10 = `2.x-10`, A10-FF = `1.x-FF-10`, A10-X = `1.x-X-10`, Balsa = `SW` + `Balsa-B1`, Poplar = `P-A` (+ P4). Linšķiedras sērijas: `1L10`, `M`. UK-L izslēgta; P-5 / P-7.5 tikai orientējoši.

## 3. Metodes

**LDV (Polytec PSV-500-3D).** Ātruma diapazons 20 mm/s; paraugi iekārti auklās ~0,22L un 0,78L (1. modas mezgli 0,224L); akustiska ierosme ar skaļruni aiz parauga aizmugurējās plaknes, periodisks čirps; taisnstūra logs, bez vidējošanas, speckle tracking „Best”; frekvenču solis 0,25–5 Hz. Modas pieņemtas pie MAC ≥ 0,70 pret analītiskajām brīvi–brīvi formām.

**Zuduma koeficients.** η no pusjaudas (−3 dB) joslas platuma; katra virsotne pārbaudīta ar SDOF aproksimāciju, virsotnes ar > 25 % starpību atmestas (paliek 51/54 B1, 26/37 B2, 17/38 T1).

**Dinamiskais stingums un bīdes daļa.** Brīvi–brīvi Timošenko sija, Ritz metode: E_dyn un κG no f₁ un f₂ kopā (bez f₂ — sērijas mediānais κG). Tas pats risinājums dod φ katrai modai; η = η_b (1 − φ) + η_s φ.

**Statika.** 4 punktu liece (EN 408 adaptācija), laidums 180 mm (150 mm balsai, papelei, M un divām A10 sijām). E_DIC no izliekuma starp slodzēm (video ekstensometrs, bez bīdes); E_S no traverses pārvietojuma (Instron, ar bīdi); R_m = FL/(bt²).

**Statistika.** Grupu attiecības — ģeometrisko vidējo attiecības ar Velča TI logaritmos. Serdes biezuma tendences un Pīrsona korelācijas — pa paneļu vidējiem (3 paneļi katram biezumam), jo sijas no viena paneļa nav neatkarīgas. Korekcija daudzkārtējiem salīdzinājumiem nav lietota.

## 4. Galvenie rezultāti

**Serdes suga.**
- Apses serde bīdē ~2,4 reizes stingrāka nekā balsa (κG 0,44–0,47 pret 0,19 GPa).
- Pie vienāda slaiduma (L/t 14–16) balsa slāpē vairāk: η 1,33 % pret 1,06 % (A10), attiecība 1,25 (95 % TI 1,03–1,53).
- Pie vienādas bīdes daļas (φ 16–24 %) atšķirība nav konstatēta: attiecība 0,95 (0,78–1,16); ar frekvences korekciju 0,88 (0,72–1,08).
- Apses taisne: η_b = 0,73 %, η_s = 5,1 % (n = 47, R² = 0,57).
- Balsas 1. modas η no publicētiem balsas bīdes datiem (Monti u. c.) prognozēts 1,30 % pret izmērītiem 1,33 %; 2. modai 1,75 % pret 2,65 % (nenovērtēts).

**Līme.** Šķidrā līme palielina η ~1,7 reizes, trīs plēves ~1,35–1,4 reizes. Šķidrās līmes sijām stiprība paliek A10 līmenī (42,9 pret 42,4 MPa); ar trim plēvēm stiprība krītas līdz 31,5 MPa, blīvums aug līdz 629 kg/m³. Līmes daudzums vien efektu neizskaidro (trīs plēvēs līmes vairāk, bet efekts mazāks); iespējama šķidro sveķu iesūkšanās gala koksnē (nav pētīts).

**Dinamika pret statiku.** Tām pašām 16 sijām E_dyn par 5,9 % lielāks nekā E_DIC (r = 0,95); prognozētais E_S par 2,7 % virs izmērītā (r = 0,98). Bez bīdes korekcijas homogēnas sijas formula balsai dod 10–15 % par zemu moduli.

**Serdes biezuma ietekme (vienas plēves apse, A5 → A10).**

| Lielums | A5 | A7.5 | A10 | Izmaiņa uz 1 mm serdes [95 % TI] |
|---|---|---|---|---|
| Blīvums, kg/m³ | 584 | 535 | 515 | −13,5 [−17,0; −10,0] |
| Masa uz laukumu, kg/m² | 6,40 | 7,12 | 8,31 | 0,38 [0,33; 0,44] |
| E_dyn, GPa | 12,0 | 9,6 | 9,7 | −0,45 [−0,73; −0,18] |
| E_DIC, GPa | 11,5 | 9,0 | 9,0 | −0,46 [−0,75; −0,18] |
| E_S / E_DIC | 1,02 | 0,98 | 0,90 | −0,024 [−0,037; −0,011] |
| R_m, MPa | 68,7 | 47,4 | 42,7 | −5,4 [−7,7; −3,0] |
| Īsās sijas (L ≈ 235 mm): φ B1, % | 5,4 | 6,5 | 8,6 | 0,66 [0,37; 0,95] |
| η B1, % | 0,94 | 1,05 | 1,06 | 0,023 [0,005; 0,041] |
| η B1 mīnus sagaidāmais no φ, % | −0,03 | 0,03 | −0,05 | −0,006 [−0,033; 0,021] |
| η B2, % | 1,22 | 1,55 | 2,36 | 0,26 [0,08; 0,44] |
| η T1, % | 1,94 | 1,96 | 1,95 | 0,003 [−0,023; 0,029] |
| Garās sijas (L ≈ 470 mm): φ B1, % | 1,4 | 1,7 | 2,5 | 0,22 [0,15; 0,28] |
| η B1, % | 0,89 | 0,94 | 0,88 | −0,004 [−0,022; 0,014] |

Interpretācija:
- **Slāpēšanu biezums ietekmē tikai caur bīdes daļu.** Īsajās sijās η pieaugums (0,12 procentpunkti) atbilst no φ sagaidāmajam (0,14); atņemot sagaidāmo, biezuma efekts nepaliek. Garajās sijās sagaidāmā izmaiņa ir tikai ~0,05 procentpunkti — rezultāts „ietekmes nav” saskan ar modeli, bet pats to nepārbauda.
- **Sajaukti faktori.** Paneļu līmenī biezums, L/t un φ mainās kopā (|r| ≥ 0,90), tāpēc korelācija tos neatdala; atdala sijas garums: īsajām r(η, biezums) = 0,76, garajām −0,24.
- **2. moda.** η pieaugums (~1,1 procentpunkts) ir ~3 reizes lielāks par no φ sagaidāmo (~0,35); tas pats pārpalikums kā balsai, iespējams atbalstu zudumi (auklas pie 1. modas mezgliem). A10 izkliede liela (1,2–3,2 %).
- **Stingums.** A5 stingrāks par A10 par 2,3 GPa (E_dyn TI 1,1–3,5; E_DIC 1,3–3,3), bet A7.5 un A10 neatšķiras — cēlonis nav pētīts.
- **E_S/E_DIC = 1,02 pie A5** — bīde nevar dot > 1, bet no 1 neatšķiras mērījumu kļūdas robežās (TI 0,96–1,07).
- **Dizainam:** 10 mm serde pret 5 mm pie vienāda garuma dod ~13 % vairāk slāpēšanas, bet masa uz laukumu +30 % un stiprība −38 %.

**Linšķiedras alternatīva:** η B1 1,43 ± 0,07 % (1L10, L/t ≈ 24) un 1,52 % (M, L/t ≈ 14). 1L10 dinamiskais modulis par 47 % virs E_DIC (cēlonis nezināms), tāpēc linšķiedras sērijas validācijā un salīdzinājumos nav iekļautas.

## 5. Secinājumi (manuskripta versija)

1. Pie vienāda slaiduma balsas serdes sendvičiem 1. modas η par 25 % lielāks nekā ar 10 mm hibrīdapses serdi (1,33 pret 1,06 %).
2. Pie vienādas bīdes enerģijas daļas atšķirība starp apsi un balsu nav konstatēta (0,95; 0,78–1,16). Apsei ir salīdzināms slāpēšanas potenciāls, ja konstrukcija ļauj serdei strādāt bīdē, taču mazā balsas izlase ekvivalenci nepierāda.
3. Balsas siju 1. modas slāpēšana prognozēta 3 % robežās no publicētiem datiem; 2. moda nenovērtēta par ~trešdaļu.
4. Līme ietekmē vairāk nekā serdes suga: šķidrā līme palielina η ~1,7 reizes bez stiprības zuduma (trīs paraugi).
5. Dinamiskais un statiskais modulis sakrīt 6 % robežās, ja ievērota bīde (r = 0,95).
6. Serdes biezums ietekmē slāpēšanu tikai caur bīdes daļu; biezāka serde samazina stingumu un stiprību.

## 6. Ierobežojumi

- Tikai četri balsas un divi papeles paraugi; sijas no viena paneļa nav neatkarīgas.
- Serdes biezums atšķiras starp sugām (balsa 6, papele 7, apse 5/7,5/10 mm).
- Īso siju η balstās uz 4–7 frekvenču līnijām pusjaudas joslā; viens nevidējots spektrs, pieņemot plakanu skaņas spiedienu joslā; divās izšķirtspējās η sakrīt ~7 % robežās.
- Gaisa un atbalstu slāpēšana nav mērīta atsevišķi; auklas pie 1. modas mezgliem, 2. modas mezgli ir 0,13L / 0,50L / 0,87L.
- Jaunus mērījumus veikt vairs nav iespējams — ierobežojumi tiek norādīti, nevis novērsti.

## 7. Attēli un tabulas → repozitorija faili

| Manuskriptā | Saturs | Avots |
|---|---|---|
| Figure 1 | Sendviča shēma un paraugs | `References/Fig._sandwich_shematic_&_sample.png` (nav repozitorijā) |
| Figure 2 | η pret φ (B1, B2), visas koka serdes | `report/data/paper/eta_phi.csv` ← `17_paper_stats.py` |
| Figure 3 | E_dyn pret E_DIC | `report/data/paper/dyn_vs_static.csv` ← `17_paper_stats.py` |
| Figure 4 | η B1 pret φ pēc biezuma un garuma | `report/data/paper/core_thickness_eta_phi.png` ← `19_core_thickness.py` |
| Figure S1 | Pīrsona matrica pa paneļu vidējiem | `report/data/paper/core_thickness_corr.png`, `core_thickness_corr*.csv` |
| Table 1 | Sērijas, līme, presēšana | reģistrs `registry/paraugu_registrs.xlsx` |
| Table 2 | Sēriju dinamiskās īpašības | `series_dynamic.csv` ← `17_paper_stats.py` |
| Table 3 | Līmes ietekme uz η | `specimens.csv` ← `17_paper_stats.py` |
| Table 4 | Statiskā stiprība un moduļi | `outputs/report/static_bending.csv` ← `02_static_bending.py` |
| Table 5 | Serdes biezuma ietekme | `core_thickness.csv` ← `19_core_thickness.py` |
| Table 6 | Salīdzinājums ar publicētām vērtībām | `literature_check.csv` ← `18_literature_check.py` |

Atkārtošana: `python scripts/16_damping.py`, tad `17_paper_stats.py`, `18_literature_check.py`, `19_core_thickness.py` (vajadzīgi neapstrādātie dati, sk. README).

## 8. Atvērtie jautājumi pirms iesniegšanas

1. Līmplēves masa (~125 g/m²) ir autoru novērtējums; marku norādīt tikai ar ražotāja vai „Latvijas Finieris” atļauju. Ražotāja datu lapu necitē un neizmanto.
2. Interešu konflikta deklarācija (plantācija pieder „Latvijas Finieris”, izmantota tā tehnoloģija), datu pieejamības paziņojums, korespondējošais autors, noformējums pēc žurnāla prasībām.
3. Figure S1 — papildmateriālu failā.

## 9. Datu ierobežojumi publikācijā

- Autoru nepublicētie hibrīdapses tīrkoksnes dati (MOE/MOR) publikācijā netiek iekļauti; apses īpašībām citē publicētus avotus.
- Nedrošus datus neiekļauj (UK-L izslēgta, P-5 / P-7.5 tikai orientējoši).
- Literatūras PDF (`References/`) nav repozitorijā autortiesību dēļ.
