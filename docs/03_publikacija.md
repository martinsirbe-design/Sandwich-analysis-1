# Publikācija: hibrīdapse kā vibrāciju slāpējoša serde sendvičsijās ar bērza finiera ārējām kārtām

**Darba nosaukums (angl.):** *Hybrid aspen as a vibration-damping core for birch-faced sandwich beams: comparison with balsa and poplar*
**Autori:** Martins Irbe, Andrejs Pupurs (Rīgas Tehniskā universitāte)
**Paredzētais žurnāls:** Journal of Sandwich Structures & Materials
**Finansējums:** projekts „Innovations, methodologies and recommendations for the development and management of the sports industry in Latvia” (VPP-IZM-Sports-2023/1-0001)
**Statuss:** manuskripta melnraksts (angļu valodā) ir Claude dokumentā: <https://claude.ai/artifact/BHf6T17vXqMKu1gVejc4ma>; Word versija `report/manuscript/Irbe_Pupurs_hybrid_aspen_damping.docx`. Šis fails ir tā kopsavilkums latviski un saikne ar repozitorija aprēķiniem.

## 1. Ideja un hipotēze

Balsa ir ierastā koka serde vieglajos sendvičos, taču tās piegāde ir koncentrēta: vairāk nekā 90 % starptautiski tirgotās balsas eksportē Ekvadora, un vēja turbīnu lāpstiņu pieprasījums 2020. gadā palielināja Ekvadoras balsas eksportu līdz ~570 milj. USD (+50 % pret 2019; Forest Trends 2022). Daudzos lietojumos — mēbelēs, iekšdares paneļos, transportlīdzekļu grīdās, iekārtu korpusos — masa ir mazāk svarīga nekā vibrāciju komforts, cena un vietēja izejviela. Ātraudzīgā hibrīdapse (*Populus tremula* × *P. tremuloides*) ir šādu lietojumu kandidāte.

Sendviča zuduma koeficients ir daļu zuduma koeficientu vidējais, svērts ar deformācijas enerģiju. Koksnē bīdes zudumi ir lielāki nekā aksiālie, tāpēc izmērītais η ir atkarīgs ne tikai no serdes materiāla, bet arī no tā, cik lielu modālās enerģijas daļu serde uzņem bīdē (φ). Taisnīgs serdes salīdzinājums prasa zināt φ.

**Hipotēze:** hibrīdapsei ir tāds pats potenciāls kā balsai kā vibrāciju slāpējošai serdei sendvičkonstrukcijās, kur masa nav kritiska.

**Mērķi:**
1. Noteikt sendvičsiju ar trīs hibrīdapses serdes biezumiem dinamisko uzvedību ar lāzera Doplera vibrometriju (LDV) un salīdzināt ar balsas un papeles serdēm un līmes variantiem.
2. Validēt dinamisko stingumu pret statisko 4 punktu lieci.
3. Noteikt, kā apses serdes biezums ietekmē blīvumu, stingumu, stiprību un slāpēšanu.

Fokuss — pilnībā koka sendvičs no vietējiem resursiem (Latvijas bērza finieris un hibrīdapse). Linšķiedras ārējo kārtu paraugi publikācijā nav iekļauti.

## 2. Materiāli

- **Ārējās kārtas:** katrā pusē divi 1,4 mm bērza finieri — ārējais 0° (gar siju), iekšējais 90°.
- **Serde:** šķiedras pa biezumu (gala koksne). Apses kluči 40 × 40 mm, balsas 25 × 50 mm, papeles 20 × 40 mm, savā starpā nelīmēti.
- **Apses izcelsme:** 24 gadus veca plantācija Dienvidlatvijā (56°23′ N, 23°7.3′ E), īpašnieks AS „Latvijas Finieris”; pieci baļķi no vējgāzes kopšanas cirtes, 50 mm dēļi, žāvēti līdz 8–9 % mitrumam.
- **Ražošana:** pēc „Latvijas Finieris” saplākšņa tehnoloģijas; testi laboratorijas apstākļos; paneļu mitrums atsevišķi nav mērīts.
- **Līme:** fenola līmplēve (surfactor Germany GmbH) — Riga Wood saplākšņa ražošanā izmantotais ar sveķiem piesūcinātais līmpapīrs (~125 g/m²), atsauce uz Riga Wood Plywood Handbook (2025). Šķidrā līme — fenola-formaldehīda sveķi ~180 g/m².

| Sērija | Serde | Nom. serde, mm | Līme | Presēšana |
|---|---|---|---|---|
| A5 | hibrīdapse | 5 | 1 plēve | 135 °C, 19 bar, 7 min |
| A7.5 | hibrīdapse | 7,5 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| A10 | hibrīdapse | 10 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| A10-FF | hibrīdapse | 10 | 3 plēves | 135 °C, 20 bar, 8,5 min |
| A10-X | hibrīdapse | 10 | šķidrā PF līme pie serdes | 135 °C, 20 bar, 8,5 min |
| Balsa | balsa | 6 | 1 plēve | 135 °C, 20 bar, 8,5 min |
| Poplar | ātraudzīgā papele | 7 | 1 plēve | 135 °C, 20 bar, 8,5 min |

Repozitorija apzīmējumi: A5 = `2.x-5`, A7.5 = `2.x-7.5`, A10 = `2.x-10`, A10-FF = `1.x-FF-10`, A10-X = `1.x-X-10`, Balsa = `SW` + `Balsa-B1`, Poplar = `P-A` (+ P4). Linšķiedras sērijas (`1L10`, `M`) publikācijā nav iekļautas. UK-L izslēgta; P-5 / P-7.5 tikai orientējoši.

## 3. Metodes

**LDV (Polytec PSV-500-3D).** Ātruma diapazons 20 mm/s; paraugi iekārti auklās ~0,22L un 0,78L (1. modas mezgli 0,224L); akustiska ierosme ar skaļruni aiz parauga aizmugurējās plaknes, periodisks čirps; taisnstūra logs, bez vidējošanas, speckle tracking „Best”; frekvenču solis 0,25–5 Hz. Modas pieņemtas pie MAC ≥ 0,70 pret analītiskajām brīvi–brīvi formām.

**Zuduma koeficients.** η no pusjaudas (−3 dB) joslas platuma; katra virsotne pārbaudīta ar SDOF aproksimāciju, virsotnes ar > 25 % starpību atmestas (bez linšķiedras sērijām paliek 45/47 B1, 24/30 B2, 14/35 T1).

**Dinamiskais stingums un bīdes daļa.** Brīvi–brīvi Timošenko sija, Ritz metode: E_dyn un κG no f₁ un f₂ kopā (bez f₂ — sērijas mediānais κG). Tas pats risinājums dod φ katrai modai; η = η_b (1 − φ) + η_s φ.

**Statika.** 4 punktu liece (EN 408:2010+A1:2012 adaptācija) ar Instron 3000 universālo testēšanas iekārtu, laidums 180 mm (150 mm balsai, papelei un divām A10 sijām). Izlieces mērītas ar iMetrum DIC sistēmu: virtuālie LVDT punkti starp slodzēm dod izlieces līkni, izliekums κ no kvadrātiskas aproksimācijas, E_DIC = dM/dκ (tikai pie r² ≥ 0,99); starp slodzēm nav bīdes. R_m = FL/(bt²). E_S (no traverses pārvietojuma, prognozēts no dinamiskajiem datiem) publikācijā vairs netiek lietots — salīdzināšanai pietiek ar E_dyn un E_DIC (autoru lēmums 2026-12-20).

**Statistika.** Grupu attiecības — ģeometrisko vidējo attiecības ar Velča TI logaritmos. Serdes biezuma tendences — pa paneļu vidējiem (3 paneļi katram biezumam), jo sijas no viena paneļa nav neatkarīgas. Korekcija daudzkārtējiem salīdzinājumiem nav lietota.

## 4. Galvenie rezultāti

**Serdes suga.**
- Apses serde bīdē ~2,4 reizes stingrāka nekā balsa (κG 0,44–0,47 pret 0,19 GPa).
- Pie vienāda slaiduma (L/t 14–16) balsa slāpē vairāk: η 1,33 % pret 1,06 % (A10), attiecība 1,25 (95 % TI 1,03–1,53).
- Pie vienādas bīdes daļas (φ 16–24 %) atšķirība nav konstatēta: attiecība 0,95 (0,78–1,16); ar frekvences korekciju 0,88 (0,72–1,08).
- Apses taisne: η_b = 0,73 %, η_s = 5,1 % (n = 47, R² = 0,57).
- Balsas 1. modas η no publicētiem balsas bīdes datiem (Monti u. c.) prognozēts 1,30 % pret izmērītiem 1,33 %; 2. modai 1,75 % pret 2,65 % (nenovērtēts).

**Līme.** Šķidrā līme palielina η ~1,7 reizes, trīs plēves ~1,35–1,4 reizes. Šķidrās līmes sijām stiprība paliek A10 līmenī (42,9 pret 42,4 MPa); ar trim plēvēm stiprība krītas līdz 31,5 MPa, blīvums aug līdz 629 kg/m³. Līmes daudzums vien efektu neizskaidro (trīs plēvēs līmes vairāk, bet efekts mazāks); iespējama šķidro sveķu iesūkšanās gala koksnē (nav pētīts).

**Dinamika pret statiku.** Tām pašām 16 sijām E_dyn par 5,9 % lielāks nekā E_DIC (r = 0,95); Bez bīdes korekcijas homogēnas sijas formula balsai dod 10–15 % par zemu moduli.

**Serdes biezuma ietekme (vienas plēves apse, A5 → A10).**

| Lielums | A5 | A7.5 | A10 | Izmaiņa uz 1 mm serdes [95 % TI] |
|---|---|---|---|---|
| Blīvums, kg/m³ | 584 | 535 | 515 | −13,5 [−17,0; −10,0] |
| Masa uz laukumu, kg/m² | 6,40 | 7,12 | 8,31 | 0,38 [0,33; 0,44] |
| E_dyn, GPa | 12,0 | 9,6 | 9,7 | −0,45 [−0,73; −0,18] |
| E_DIC, GPa | 11,5 | 9,0 | 9,0 | −0,46 [−0,75; −0,18] |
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
- **Dizainam:** 10 mm serde pret 5 mm pie vienāda garuma dod ~13 % vairāk slāpēšanas, bet masa uz laukumu +30 % un stiprība −38 %.

## 5. Secinājumi (manuskripta versija)

1. Pie vienāda slaiduma balsas serdes sendvičiem 1. modas η par 25 % lielāks nekā ar 10 mm hibrīdapses serdi (1,33 pret 1,06 %).
2. Pie vienādas bīdes enerģijas daļas atšķirība starp apsi un balsu nav konstatēta (0,95; 0,78–1,16). Apsei ir salīdzināms slāpēšanas potenciāls, ja konstrukcija ļauj serdei strādāt bīdē, taču mazā balsas izlase ekvivalenci nepierāda.
3. Balsas siju 1. modas slāpēšana prognozēta 3 % robežās no publicētiem datiem; 2. moda nenovērtēta par ~trešdaļu.
4. Līme ietekmē vairāk nekā serdes suga: šķidrā līme palielina η ~1,7 reizes bez stiprības zuduma (trīs paraugi).
5. Dinamiskais un statiskais modulis sakrīt 6 % robežās, ja ievērota bīde (r = 0,95).
6. Serdes biezums ietekmē slāpēšanu tikai caur bīdes daļu; biezāka serde samazina stingumu un stiprību.

## 6. Ierobežojumi

(Linšķiedras sērijas no publikācijas izņemtas; to rezultāti paliek repozitorija datos.)

- Tikai četri balsas un divi papeles paraugi; sijas no viena paneļa nav neatkarīgas.
- Serdes biezums atšķiras starp sugām (balsa 6, papele 7, apse 5/7,5/10 mm).
- Īso siju η balstās uz 4–7 frekvenču līnijām pusjaudas joslā; viens nevidējots spektrs, pieņemot plakanu skaņas spiedienu joslā; divās izšķirtspējās η sakrīt ~7 % robežās.
- Gaisa un atbalstu slāpēšana nav mērīta atsevišķi; auklas pie 1. modas mezgliem, 2. modas mezgli ir 0,13L / 0,50L / 0,87L.
- Jaunus mērījumus veikt vairs nav iespējams — ierobežojumi tiek norādīti, nevis novērsti.

## 7. Attēli un tabulas → repozitorija faili

| Manuskriptā | Saturs | Avots |
|---|---|---|
| Figure 1 | Sendviča shēma un paraugs | `References/Fig._sandwich_shematic_&_sample.png` (nav repozitorijā) |
| Figure 2 | η pret φ (B1, B2), visas koka serdes | `eta_phi.csv` ← `17_paper_stats.py`; PNG `fig2_eta_phi.png` ← `20_manuscript_figures.py` |
| Figure 3 | E_dyn pret E_DIC | `dyn_vs_static.csv` ← `17_paper_stats.py`; PNG `fig3_dyn_static.png` ← `20_manuscript_figures.py` |
| Figure 4 | η B1 pret φ pēc biezuma un garuma | `report/data/paper/core_thickness_eta_phi.png` ← `19_core_thickness.py` |
| Table 1 | Sērijas, līme, presēšana | reģistrs `registry/paraugu_registrs.xlsx` |
| Table 2 | Sēriju dinamiskās īpašības | `series_dynamic.csv` ← `17_paper_stats.py` |
| Table 3 | Līmes ietekme uz η | `specimens.csv` ← `17_paper_stats.py` |
| Table 4 | Statiskā stiprība un moduļi | `outputs/report/static_bending.csv` ← `02_static_bending.py` |
| Table 5 | Serdes biezuma ietekme | `core_thickness.csv` ← `19_core_thickness.py` |
| Table 6 | Salīdzinājums ar publicētām vērtībām | `literature_check.csv` ← `18_literature_check.py` |

Atkārtošana: `python scripts/16_damping.py`, tad `17_paper_stats.py`, `18_literature_check.py`, `19_core_thickness.py` (vajadzīgi neapstrādātie dati, sk. README).

## 8. Atvērtie jautājumi pirms iesniegšanas

1. Līmplēves masa (~125 g/m²) citēta no Riga Wood Plywood Handbook; tās Table 2.1 dod fenola plēves 120–220 g/m² kā virsmas pārklājumus — jāpārliecinās, ka avots der līmpapīram. Ražotāja (surfactor) datu lapu necitē un neizmanto.
2. Interešu konflikta un datu pieejamības paziņojumi ir uzmetumā (nav konflikta; dati pēc pieprasījuma), korespondējošais autors pēc noklusējuma M. Irbe — jāapstiprina; ORCID pievienoti (M. Irbe 0000-0002-8841-5758, A. Pupurs 0000-0003-0005-5039); ja vajag, pateicības. Jāpārbauda DIC sistēmas nosaukuma rakstība (iMetrum).
4. Standarti citēti pēc pēdējām aktuālajām versijām: ASTM E1876-22 [14], EN 408:2010+A1:2012 [16] (mapē `References/` ir E1876-01 un EN 408:2010).
5. [23] citēts par gaisa slāpēšanu kā sekundārs avots; oriģināls — Maheri, Adams, Hugon (2008), J Mater Sci 43: 6604–6618 (doi 10.1007/s10853-008-2694-y), citēt tikai pēc izlasīšanas.
6. Atsauču stils (SAGE Vancouver) jāsalīdzina ar aktuālajām JSSM autoru instrukcijām.
7. Figure 1 shēmā varētu atzīmēt finiera orientāciju (0°/90°) un kārtu biezumus.
3. Pīrsona korelāciju matrica publikācijā netiek iekļauta (paliek repozitorijā kā `core_thickness_corr.png`).

## 9. Datu ierobežojumi publikācijā

- Autoru nepublicētie hibrīdapses tīrkoksnes dati (MOE/MOR) publikācijā netiek iekļauti; apses īpašībām citē publicētus avotus.
- Nedrošus datus neiekļauj (UK-L izslēgta, P-5 / P-7.5 tikai orientējoši).
- Literatūras PDF (`References/`) nav repozitorijā autortiesību dēļ.

## 10. E_S / E_DIC pie A5 un DIC trokšņi (pārbaude 2026-12-19)

A5 attiecība E_S/E_DIC ≈ 1,02 publikācijā vairs netiek izcelta. Pārbaudīts, vai to rada virtuālo LVDT (DIC) troksnis:
- Trokšņa mēri katram Metrum failam: LVDT atlikumi pret 2. kārtas izlieces līkni (relatīvi pret izlieces bultu) un M–κ taisnes atlikumi.
- A5: troksnis ar attiecību nekorelē (r = −0,12); mazākā trokšņa puse dod 1,024, lielākā 1,015. Pieci tīrākie faili (rel. troksnis < 1 %) dod 0,99–1,01, izņemot 2.4-A5-5-2 (1,08).
- Attiecību > 1 rada panelis 2.4-A5 (visas trīs sijas 1,06–1,08); bez tā A5 vidējais ir 1,003 ± 0,023 (n = 9).
- 22.01. sesijā attiecības ir sistemātiski augstākas nekā 25.02. sesijā (A5 1,033 pret 1,006; A7.5 1,015 pret 0,928).
- A10: tīrākie faili dod nedaudz augstāku attiecību (0,914 pret 0,887; r = −0,64).

## 11. Pārskatīšana pēc manuskripta analīzes (2026-12-19)

Analīzes ieteikumi (`report/manuscript/Manuskripta_analize_LV_web.docx`) ieviesti manuskriptā:
- **Avoti pārbaudīti pilnajos tekstos** (`References/`): [6] Sargianis 2013 — η = 0,01–0,05 (balsa, priede); [19] Porter 2026 — infūzijas balsa 4,644 % (Elium) pret 1,592 % (epoksīds), 600 × 25 mm kuponi; [22] Garrido — G = 107 ± 15 un 127 ± 23 MPa istabas temperatūrā, 109 kg/m³; [5] Monti — 160 → 250 MPa, η 6 → 3 % līdz 5 kHz, η_c = 0,3403·f^−0,301. Visi sakrīt ar tekstu.
- **[2]** USD 570 milj. attiecināts uz AIMA (kā ziņojumā); **Garrido** gads → 2021 (drukas gads, Crossref); atsauces SAGE Vancouver formātā.
- **Metodes:** Tabula 1 papildināta ar izmērīto biezumu t un LDV paraugu skaitu un garumu; 2.1 — paneļu un siju izmēri; 2.2 — bez formas faila identificētās virsotnes (10/47 B1, 6/30 B2, 11/35 T1); 2.3 — sērijas mediānais κG lietots 17 no 47 paraugiem, φ ietver visu sijas bīdi; 2.4 — R_m un koeficienta 0,783 izcelsme; 2.5 — tiešie A5/A7.5 pret A10 salīdzinājumi.
- **Rezultāti:** frekvences korekcija aprakstīta (bīdes daļa φ·η_s pārrēķināta uz 2 kHz abām serdēm); līmes rezultāts balstās uz trim paraugiem; E_DIC starpība 2,3 GPa — paneļu vidējie (tabulā siju vidējie); 4. attēlā A10 sija 2.2-E-10-2 ar κG 0,98 GPa (divreiz virs mediānas) dod φ ≈ 4 %; T1 neatkarīgs no serdes.
- **Diskusija un ierobežojumi:** η_s nav pārnesams uz citām uzbūvēm; testu klimats nav reģistrēts; φ ir modeļa lielums; papeles zemākā stiprība nav skaidrota.
- **Anotācija:** „in three specimens”; atslēgvārdi + end-grain core, modal strain energy; hipotēze precizēta (vienāds η pie vienādas φ); 3. mērķis pamatots.
- **Paziņojumi:** Declaration of conflicting interests, Data availability, korespondējošais autors (uzmetums, jāapstiprina).
- **Attēli:** Figure 2 — papele zaļa (#009e73), modu leģenda melna; Figure 3 — vidējās nobīdes līnija (+5,9 %); asis tumšas.
- Nav ieviests: E_S/E_DIC = 1,02 pie A5 netiek izcelts (autoru lēmums, sk. 10. sadaļu).

## 12. Pārskatīšana pēc komentāriem Word failā (2026-12-20)

Avots: `report/manuscript/Irbe_Pupurs_hybrid_aspen_damping_web_komentari.docx` (27 komentāri).

- Ieviests: valodas labojumi (anotācija, mērķi, 4.1 virsraksts, 4.4), „adhesive variants”, „fast-growing”; LDV rindkopa sadalīta divās; E_DIC = (dM/dκ)/I, I = bt³/12; R_m nosaukts par šķietamo (apparent) stiprību; κG — sijas efektīvais bīdes stingums; Tabulā 3 īsajām sijām L/t 11–15 (FF 11,5, X 12,2, A10 14,1–14,8); η slīpums procentpunktos; Tabulā 5 jauna rinda φ B2 (17,0 / 20,5 / 25,0 %, 1,60 [0,52; 2,67]); 3.6 atkārtotā rindkopa saīsināta līdz vienam teikumam; secinājums par 5,9 % nobīdi; SAGE finansējuma formulējums.
- Sekundārās atsauces: attiecība 2–3,5 ir no Ono (1980, Mokuzai Gakkaishi 26:139–145), ko citē Fukui u. c. [10]; tekstā „as reported in [10]”. Gaisa slāpēšana — Maheri u. c. (2008), „as reported in [23]”. Oriģināli nav lasīti.
- Paraugi: īsās sijas (~235 mm) ir garo siju (~470 mm) puses (piem., 2.2-E-10 → 2.2-E-10-1/-2). A5: paneļi no 2.2 un 2.4, garās sijas no 2.3 un 2.4, īsās no visiem trim.
- Iekraušanas ātrums (Bluehill metodes faili, „Rate 1”): 22.01 un 16.02 — 4 mm/min, 17.02 — 4, 18.02 — 2,6, 25.02 — 5,45 mm/min; tekstā „2.6–5.5 mm/min”.
- Atvērti (autoriem): vējgāzes formulējums, Latvijas Finieris loma, Instron modelis un devējs, sabrukuma veidi, atvērtie dati.

**Autoru atbildes (2026-12-20):** kopšanas cirte pēc vējgāzes; ar Latvijas Finieri nav līguma (pētījums projekta ietvaros, līmpapīra nosaukums netiek atklāts); Instron 3000 elektromehāniskā iekārta, slodze līdz 3 kN; sabrukuma veidi netiek apskatīti; dati tiks deponēti DataverseLV divās datu kopās (statika un dinamika), DOI vēl nav.

**Datu eksports:** `python scripts/22_export_reports.py` → `report/export_reports/static_bending_results.csv` (57 sijas: R_m, E_DIC, r², izmēri, laidums) un `dynamic_LDV_results.csv` (47 paraugi: frekvences, η, E_dyn, κG, φ). Tikai publikācijas sērijas; bez E_S, UK-L, linšķiedru un P-5/P-7.5. README vēl netiek veidots.

**Neapstrādātie dati:** `python scripts/23_export_raw.py` (vajag disku E:) → `static_bending_raw_data.csv` (57 sijas, 15.8 MB: Instron laiks, slodze, traverses pārvietojums un iMetrum laiks, slodze, 11 LVDT tīrās lieces zonā; rindas atšķir `source`, laiks nav sinhronizēts; iMetrum tikai 55 sijām ar publicētu E_DIC; slodze ar Instron zīmi — spiede negatīva) un `dynamic_LDV_FFT_spectra.csv` (112 spektri, 47 paraugi, 6.2 MB: |v| m/s pret f katras formas B1/B2/T1 mērījumam + f_mode_Hz). Instron raw fails pārbaudīts pret F_max ±1 %. DataverseLV vietne automātiskiem pieprasījumiem atbild 403 — formāts pēc vispārīgajām Dataverse vadlīnijām (UTF-8, viena galvenes rinda, vienāds kolonnu skaits); izmēra limits jāpārbauda dataverse.lv.
