# Podsumowanie brancha `banacchini/sumo-setup`

Dokument dla zespołu: co zostało zrobione, dlaczego, co jeszcze trzeba zrobić przed czyszczeniem OSM we wszystkich strefach RING 1 i jakie wyniki z tego brancha będziemy wykorzystywać dalej.

Zakres: 33 commity (24.10.2026 – 02.11.2026), ok. 125 plików. Szczegóły liczbowe są w `reports/*.md`, a decyzje w `docs/decisions.md`. Ten dokument jest streszczeniem, a nie źródłem prawdy.

> **Status w jednym zdaniu:** sieć OSM dla RING 1 jest przygotowana (cechy, obszar, własność obiektów, podział na 11 stref w wersji tymczasowej), a narzędzia do edycji w JOSM, zgłaszania zmian i scalania są przetestowane na prawdziwych plikach JOSM. **Pilotaż czasowy jeszcze się nie odbył**, więc wagi pracy i ostateczny podział na strefy nie istnieją.

---

## Spis treści

1. [Etap 0 – Środowisko i dane wejściowe](#etap-0--środowisko-i-dane-wejściowe)
2. [Etap 1 – Warstwy cech OSM dla RING 1–3](#etap-1--warstwy-cech-osm-dla-ring-13)
3. [Etap 2 – Wielokąt RING 1 i reguła przynależności](#etap-2--wielokąt-ring-1-i-reguła-przynależności)
4. [Etap 3 – Jednostki pracy i poziomy walidacji](#etap-3--jednostki-pracy-i-poziomy-walidacji)
5. [Etap 4 – Podział RING 1 na 11 stref (v0 → v0.2)](#etap-4--podział-ring-1-na-11-stref-v0--v02)
6. [Etap 5 – Własność obiektów OSM](#etap-5--własność-obiektów-osm)
7. [Etap 6 – Workflow edycji i scalania (JOSM)](#etap-6--workflow-edycji-i-scalania-josm)
8. [Etap 7 – Przygotowanie pilotażu czasowego](#etap-7--przygotowanie-pilotażu-czasowego)
9. [Co jeszcze trzeba zrobić przed czyszczeniem wszystkich stref](#co-jeszcze-trzeba-zrobić-przed-czyszczeniem-wszystkich-stref)
10. [Podsumowanie outputów do dalszego użycia](#podsumowanie-outputów-do-dalszego-użycia)

---

## Etap 0 – Środowisko i dane wejściowe

**Co zrobiono**
- `docs/SETUP.md` (instalacja, wartości kontrolne), `AGENTS.md` (zasady pracy agenta), `pyproject.toml` + `uv.lock`, `.gitignore`.
- `scripts/verify_inputs.sh` – sprawdza sumę sha256 zamrożonego snapshotu OSM przed każdym zadaniem.
- Zamrożone wejścia: snapshot `dolnoslaskie_2026-10-23.osm.pbf`, wycinek `wroclaw_r123.osm.pbf` (RING 1–3), dane KBR 2018.

**Dlaczego**
- Wszyscy muszą pracować na tych samych danych i tych samych wersjach narzędzi (SUMO/netconvert 1.28.0, osmium 1.16.0, Python 3.12). Bez tego wyniki nie są porównywalne, a merge edycji jest niemożliwy.

---

## Etap 1 – Warstwy cech OSM dla RING 1–3

*Zadanie 01, `src/10_build_features.py`, `src/12_compare_netconvert.py`, `reports/01_features.md`, `reports/01_netconvert_comparison.md`.*

**Co zrobiono**
- Zbudowano warstwy GeoPackage (EPSG:2177): drogi (56 485 way'ów), węzły sygnalizacji (3251), klastry sygnalizacji (900), węzły i klastry skrzyżowań (38 708 / 28 050), przejazdy tramwajowe (754), punkty KBR (164).
- Policzono km dróg wg klas `highway` (łącznie 4422,8 km) i torów tramwajowych (223,5 km).
- Porównano nasze klastry sygnalizacji z sygnalizacjami z `netconvert --junctions.join --tls.join` (1332).

**Wynik kontroli:** wszystkie kontrole twarde PASS (1207 węzłów `traffic_signals`, 23/30/22 punkty KBR R1/R2/R3, 0 niepoprawnych geometrii).

**Dlaczego**
- To baza do wszystkiego dalej: żeby podzielić pracę, trzeba wiedzieć, co jest w sieci i ile.
- Porównanie z `netconvert` pokazało, że nasze 900 klastrów sygnalizacji to **nie** liczba sygnalizacji w modelu SUMO (1332) – inna metoda łączenia. Nie jest to prawda referencyjna (zapisano jako INFO).

---

## Etap 2 – Wielokąt RING 1 i reguła przynależności

*Decyzje D2, D3. `reports/02_ring1_membership.md`, `src/11_ring1_membership.py`.*

**Co zrobiono**
- Ręcznie zdigitalizowany w QGIS wielokąt RING 1 (23 wierzchołki, ok. 7,1 km², obwód 10,9 km) obejmujący wszystkie 23 punkty KBR R1 z marginesem min. ok. 55 m (r1_19).
- **D3:** skrzyżowanie (klaster) należy do RING 1, gdy jego centroid leży w wielokącie; odcinek należy do RING 1, gdy co najmniej jeden jego koniec należy.
- Sprawdzono wrażliwość na regułę (centroid / any / all): różnice znikome (204,3 / 204,8 / 203,4 km), tylko 3 klastry z 28 050 zależą od wyboru.

**Dlaczego**
- Punkty R1 KBR nie tworzą czystego pierścienia, więc obszar musiał być narysowany ręcznie.
- Klastry skrzyżowań są niepodzielne, więc wielokąt pełni tylko rolę selektora. Odcinki z jednym końcem na zewnątrz ("boundary stubs") dają naturalny jednoodcinkowy zakład na szwie.

**Wynik:** 2039 klastrów skrzyżowań, 215 klastrów sygnalizacji i 190 przejść tramwajowych w RING 1.

---

## Etap 3 – Jednostki pracy i poziomy walidacji

*Decyzja D4. `reports/03_ring1_work_units.md`, `src/13_ring1_ownership.py`, `config/tiers.yaml`.*

**Co zrobiono**
- Fragmenty dróg scalono w **krawędzie** (przez węzły stopnia 2): 89 499 fragmentów → 69 640 krawędzi. Sklasyfikowano je: `inside_through`, `boundary_stub`, `dead_end_spur`, `isolated`.
- Zdefiniowano **jednostki pracy** (7018 w RING 1): krawędzie drogowe (5804), samodzielne odcinki tramwajowe (451) i **miejsca (sites)** – skupiska jednostek przy skrzyżowaniach (341 miejsc, 763 jednostki), które są niepodzielne.
- Zaproponowano trzy poziomy walidacji (`tier_tag`): **A** pełna (secondary i wyżej, linki, cycleway) – 119,4 km, z czego tramwaj 43,3 km; **B** podstawowa (residential, living_street, unclassified, przelotowe service) – 85,3 km; **C** próbkowana (dojazdy, parkingi, ślepe odnogi, track, footway) – 86,5 km.

**Dlaczego**
- RING 1 ma ok. 291 km odcinków; bez zróżnicowania głębokości walidacji praca byłaby nieproporcjonalna do wartości dla modelu. Wersje `tier` i `tier_topo` odrzucono (zbyt dużo km w B, praktycznie brak różnicy).
- Jednostka "miejsce" zapobiega rozcięciu dużego skrzyżowania między dwie osoby.

**Uwaga:** poziomy to wciąż PROPOSED. Nie jest zdefiniowane, co dokładnie znaczy "pełna" i "podstawowa" walidacja pod względem atrybutów (to definiuje protokół pilotażu).

---

## Etap 4 – Podział RING 1 na 11 stref (v0 → v0.2)

*Decyzje D6, D7. `reports/06_zones_v0.md`, `reports/10_zones_v02.md`, `src/16_partition_v0.py`, `src/22_partition_blocks.py`.*

**Co zrobiono**
- **v0** – pierwszy podział (grafowy) z pięcioma scenariuszami stabilności. Wady: "języki" stref, strefy przekraczające Odrę, cięcie dużych skrzyżowań.
- **v0.2** – podział na **bloki uliczne** z Odrą jako barierą (cechy wodne w `reports/water_features.csv`). Wyspy łączone z regionami przez mosty, **grupa mostowa ma dokładnie jednego właściciela**. Alokacja stref: **8 na większym brzegu + 3 na mniejszym** (strefy 1, 2, 11).
- Balans (max/średnia): **1,094** na blokach, **1,116** po przypisaniu własności (cel 1,10 / 1,12).
- 15 grup mostowych z właścicielami (np. Grunwaldzki → strefa 3, Mostowa → strefa 10).

| Strefa | Jednostki | Minuty S0 | Uwaga |
|---|---|---|---|
| 1 | 464 | 1494 | mały brzeg |
| 2 | 564 | 1628 | mały brzeg |
| 3 | 671 | 2219 | najcięższa, **pilotaż** |
| 4 | 705 | 2158 | **pilotaż** |
| 5–10 | 646–737 | 2083–2181 | |
| 11 | 522 | 1647 | mały brzeg |
| **razem** | **7018** | **21 883** | |

**Dlaczego**
- Strefy mają być zwarte, spójne, nie mogą dzielić miejsc ani grup mostowych, a każdy obiekt ma mieć jednego właściciela.
- Koszt: krawędzi szwowych przybyło (101 → 252; 9,4 → 16,7 km). Mały brzeg jest strukturalnie lżejszy (75–82% średniej) i trzeba to wyrównać przy przydziale w RING 2.

**Ważne:** minuty S0 to **niezmierzone zgadywane wagi**. Podział jest tymczasowy. **Tylko strefy 3 i 4 są zamrożone** (D6, pilotaż). Pozostałe 9 zostanie podzielone ponownie po pilotażu. Stabilność v0.2 względem zmiany wag jest umiarkowana (w scenariuszach S1–S4 tylko 72–92% minut zachowuje strefę).

---

## Etap 5 – Własność obiektów OSM

*Decyzja D8. `reports/09_real_josm_files.md`, `src/13_ring1_ownership.py`, `src/21_ownership_check.py`, `data/derived/zones_v02/ownership_*.csv`.*

**Co zrobiono**
- Każdy obiekt OSM w RING 1 ma **dokładnie jednego właściciela-strefę**: way (strefa z największym udziałem długości; grupa mostowa wg właściciela grupy), węzeł (strefa jego klastra / miejsca / najdłuższego way'a), relacja (zakaz skrętu → właściciel członka `via`).
- Tabele: `ownership_ways.csv` (ok. 20 tys.), `ownership_nodes.csv` (ok. 67 tys.), `ownership_relations.csv` (ok. 420).
- Skrypt kontrolny `21_ownership_check.py` klasyfikuje każdą zmianę jako `ok` / `warning` / `violation`.
- Siedem węzłów z białej listy (`shared_editable_nodes.csv`) mogą edytować dwie strefy (z ostrzeżeniem).
- **Paczki stref** (`src/23_zone_packages.py`) w wersji 2: wielokąt strefy + 60 m kontekstu tylko do odczytu + **wszystkie obiekty należące do strefy**, także poza wielokątem (bufory `owned_outside_polygon`).

**Dlaczego**
- Jeden właściciel na obiekt oznacza brak konfliktów przy scalaniu. Zasada dla edytorów: edytujesz tylko to, co należy do Twojej strefy; zmiany obcych obiektów zgłaszasz w `notes`.
- Dotyczy to 223 way'ów (1,3%) obejmujących dwie strefy i 614 węzłów wspólnych.

---

## Etap 6 – Workflow edycji i scalania (JOSM)

*Decyzje D9, D11. `docs/workflow/osm_editing.md`, `reports/07_workflow_spike.md`, `reports/09_real_josm_files.md`, `reports/09b_josm_operations.md`, `reports/11_merge.md`.*

**Co zrobiono**
- **Spike** (symulowani edytorzy, 17/17 testów): jak działają `osmium derive-changes`, `merge-changes`, `apply-changes`, `check-refs`.
- **Test na prawdziwych plikach JOSM 19613** (strefy 3 i 4): zweryfikowano 10 faktów o formacie pliku (cudzysłowy, ujemne ID, wersje, usunięte obiekty itd.), przypadki podłożone celowo i 22 przypadki syntetyczne.
- **Operacje JOSM** (Split Way, Combine Ways, Merge Nodes, relacje, obiekty nieprawidłowe/osierocone): nowe reguły w `21_ownership_check.py` i `osm_io.py`, 22/22 przypadków i 11/11 scenariuszy zgodne z przewidywaniem, a `netconvert` buduje sieć po zmianach.
- **Narzędzia dla edytorów:** `josm_pilot.sh` (JOSM offline), `submit_edits.sh` (sprawdzenie + zip do wysłania), `19_osm_submit.py` (plik `.osm` → zmiany `.osc`, przenumerowanie ID).
- **Narzędzia dla scalającego:** `merge_submissions.sh` (+ `28_merge_submissions.py`): bierze najnowsze zgłoszenie danej strefy, wykrywa cofnięcia, odrzuca strefy z naruszeniami, tworzy `merged.osc`, `merged.osm`, `MERGE_REPORT.md` (z listą zmian obiekt po obiekcie), a opcjonalnie sieć `netconvert` przed/po. Wynik jest deterministyczny (powtórka daje identyczne sumy sha256). Testy: `29_merge_tests.py`, `reports/11_merge.md` (69/69 wierszy ok).
- **D9:** JOSM pracuje wyłącznie offline (`--offline=osm_api`); plik z metadanymi serwera jest **odrzucany**, a nie naprawiany.
- **D11 (tymczasowa):** obrazy tylko do podglądu stanu w terenie, nic nie kopiujemy z produktów Google; zmiany pozostają lokalne, niczego nie wysyłamy do OSM.

**Dlaczego**
- Przypadkowe "Update data" w teście dodało 6 usunięć z serwera i metadane do ponad 10 000 obiektów. Dlatego JOSM jest zablokowany offline, a skrypty odrzucają skażone pliki.
- Cofnięcie (Undo) w JOSM potrafi po cichu usunąć wcześniejszą edycję. Dlatego jest `--dry-run` i porównanie liczby zmienionych obiektów z notatkami.
- Wybraliśmy wariant "lokalne łatki" (zmiany `.osc` na zamrożonej bazie). **To nadal nie jest formalnie zamknięta decyzja** o sposobie edycji OSM.

---

## Etap 7 – Przygotowanie pilotażu czasowego

*Decyzje D4, D6. `docs/pilot/`, `reports/04_pilot_sample.md`, `05_pilot_assignments.md`, `05c_pilot_zones.md`, `08b_package_completeness.md`, `10_onboarding.md`; `src/14_pilot_sample.py`, `src/26_pilot_zones.py`.*

**Co zrobiono**
- **Próba warstwowa** (strata: miejsca wg składu, krawędzie A / B-core / B-service / C, boundary stub, tramwaj, duże miejsca), z odstępem min. 100 m między jednostkami i ziarnem losowania (`config/14_pilot_sample.yaml`).
- Wersja końcowa (`05c`) losuje próbę **wewnątrz zamrożonych stref 3 i 4**: ok. 29 jednostek w strefie 3 i 33 w strefie 4, plus 6 jednostek rozgrzewkowych dla R2 i po 3 jednostki "kalibracyjne" (overlap), które obaj oceniający przetwarzają, aby oddzielić prędkość oceniającego od trudności strefy.
- **Protokół** (`docs/pilot/protocol.md`, v4): sesja pracy, zasady własności w praktyce, procedura na jednostkę, definicje "pełnej", "podstawowej" i "skanowania", checklisty, mierzenie czasu (skan i naprawy osobno, arkusz `Fixes`).
- **Kity** dla R1 (strefa 3) i R2 (strefa 4): `units_R*.xlsx` z linkami do JOSM i Street View, arkuszem `Record` i `Fixes`; warstwy referencyjne z obszarami pracy.
- **Onboarding** (`ONBOARDING.md`), ściągawka tagów OSM, `check_setup.sh` (27 testów PASS), `make_handoff.sh` i `selftest_handoff.sh` (czysty klon + zip + dry run, PASS dla R1 i R2), przypięty JOSM 19613 (sha256 w `josm.sha256`), tag pilotażu `pilot-v2`.

**Dlaczego**
- Wagi pracy (minuty na jednostkę wg strata) są potrzebne do zbalansowania pozostałych 9 stref, a dziś są zgadywane. Pilotaż zamienia je w pomiary. Praca pilotażowa **nie jest wyrzucana**: to prawdziwe czyszczenie stref 3 i 4.
- Wstępna projekcja czasu (2,24 min na jednostkę, tylko skan) jest **dolną granicą**, bo nie uwzględnia napraw.

**Znane odchylenie:** w `04_pilot_sample.md` i `05_pilot_assignments.md` wiersz "large sites drawn" ma wynik FAIL (3 zamiast 5). To skutek tego, że w RING 1 jest tylko 14 dużych miejsc. Ten wariant próby został zastąpiony wersją `05c` dla stref 3 i 4. Warto to wiedzieć, żeby nie wywołało to zdziwienia przy czytaniu raportów.

---

## Co jeszcze trzeba zrobić przed czyszczeniem wszystkich stref

### A. Pilotaż (blokuje wszystko poniżej)

1. **Przeprowadzić pilotaż** – R1 w strefie 3 i R2 w strefie 4 (ok. 5 h na osobę, w tym ok. 1 h rozgrzewki), wypełnić `Record` i `Fixes`. **Na dziś nie ma żadnych zmierzonych czasów.**
2. Uzupełnić w onboardingu kanał wyników (`<TODO: channel>` w `ONBOARDING.md`, w innym miejscu wpisano `#josm-files` na Discordzie – ujednolicić) i potwierdzić, że tag `pilot-v2` jest wypchnięty i dostępny dla oceniających. Lokalnie istnieje.
3. Ocenić pilotaż: tabela minut na jednostkę i strata (skan oraz naprawy osobno), korekta względem prędkości oceniającego dzięki jednostkom kalibracyjnym.

### B. Decyzje zespołu (nie zamykał ich agent)

| Decyzja | Stan | Dlaczego blokuje |
|---|---|---|
| **D1** – czy sygnalizowane przejścia dla pieszych (`crossing=traffic_signals`, 2012 węzłów) to sygnalizacje w modelu | OPEN | zmienia liczbę sygnalizacji (3220 vs 1332 po join) i to, co sprawdzają czyszczący |
| **D10** – konfiguracja importu `netconvert` (type map, rowery, usuwanie krawędzi pieszych) | OPEN | domyślny import daje `maxspeed` 80 km/h dla drogi z samym `PL:urban`; od tego zależy, czy brak numerycznego `maxspeed` to defekt |
| **D4** – głębokość walidacji A / B / C (co dokładnie sprawdzamy) | PROPOSED | po pilotażu do potwierdzenia |
| **D6, D7** – strefy 3 i 4 zamrożone, v0.2 tymczasowe | PROPOSED | potwierdzić po pilotażu |
| **D8** – zasady własności obiektów | PROPOSED | zamrozić przed rozdaniem stref |
| **D11** – źródła obrazów i licencje (Geoportal2, GEOBID) | PROVISIONAL | uzgodnić z opiekunem, które warstwy i jakich dostawców używamy |
| Zakres torów innych niż tramwaje | OPEN | wpływa na zakres czyszczenia |
| Sposób edycji OSM (lokalne łatki vs live OSM) | OPEN | przetestowano wariant lokalny, ale decyzji brak |
| Wagi pracy i kryterium balansu | po pilotażu | wejście do ponownego podziału |

### C. Prace techniczne po pilotażu

1. **Ponownie podzielić 9 niezamrożonych stref** (1, 2, 5–11) na zmierzonych wagach (`22_partition_blocks.py` z nowym configiem). Uwzględnić, że mały brzeg (strefy 1, 2, 11) jest strukturalnie lżejszy.
2. **Przeliczyć własność obiektów i paczki** dla nowych stref (`13_ring1_ownership.py`, `23_zone_packages.py`), wygenerować pakiety wersji 2 dla wszystkich 11 stref.
3. **Zamrozić wielokąt RING 1** i zaktualizować `zones_v02_frozen.sha256` (D3: punkt zamrożenia przed startem czyszczenia).
4. **Zdecydować, jak postępować z rozbieżnością z żywym OSM:** snapshot z 23.10 rozjeżdża się z serwerem (D9). Rebase jest osobną decyzją.
5. Rozdzielić strefy między osoby, nadać numery edytorów (`--editor-index`, jednorazowo, nigdy ponownie) i wykonać onboarding pozostałych osób (`ONBOARDING.md`, `check_setup.sh`).
6. Ustalić kadencję scalania (kto, jak często uruchamia `merge_submissions.sh`) i miejsce przechowywania zgłoszeń (`submissions/zone_<N>/<data>/`).
7. Obsłużyć rzeczy zgłoszone w raportach "do ręcznego przeglądu": wyspy złączone z regionami (13 wysp, w tym 3 bez mostu – "nearest region"), spójność miejsc z węzłami (`05c`, sekcja 9) i węzły z białej listy w obszarach pilotażowych.
8. Przetestować scalanie dla ≥ 3 stref naraz (dotąd testowane na dwóch: 3 i 4).

### D. Porządek w repozytorium

- Wyniki w `data/interim/`, paczki `*.osm`, kity `pilot_kit/` i `pilot_zones.gpkg` **nie są w gicie** (są w `.gitignore`). Przekazuje się je zipem (`make_handoff.sh`), a ich sumy sha256 są w `SHA256SUMS`. Trzeba je odtwarzać skryptami albo przechowywać w uzgodnionym miejscu.
- `data/derived/zones_v02/legacy_v1/` jest oznaczony `LEGACY_DO_NOT_USE`.

---

## Podsumowanie outputów do dalszego użycia

### Dane (`data/derived/`, w gicie)

| Plik | Zawartość | Użycie dalej |
|---|---|---|
| `ring_polygons.gpkg` (warstwa `ring1`), `ring1.geojson` | wielokąt RING 1 (EPSG:2177 / 4326) | granica obszaru; po zamrożeniu podstawa podziału |
| `zones_v02_frozen.gpkg` + `.sha256` | wielokąty 11 stref v0.2 (zamrożone: 3 i 4) | strefy pilotażowe; pozostałe tymczasowe |
| `zones_v02/ownership_ways.csv`, `ownership_nodes.csv`, `ownership_relations.csv` | właściciel każdego obiektu OSM w RING 1 | kontrola własności przy zgłoszeniach, budowa paczek |
| `zones_v02/shared_editable_nodes.csv`, `pilot_pair_shared_nodes.csv` | węzły wspólne / z białej listy | wyjątki w kontroli własności |
| `zones_v02/zone_3/`, `zone_4/` (`.json`, `.geojson`, `_units.csv`, `_seams.csv`, `_bridges.csv`, `_bridge_ways.csv`) | opis stref pilotażowych | pilotaż, wzorzec dla pozostałych stref |
| `pilot_assignments*.csv`, `pilot_zone_units*.csv`, `pilot_v1/` | próba i przydział pilotażowy (wersje historyczne i końcowa) | ocena pilotażu |
| `config/overrides/*.csv`, `config/*.yaml`, `config/tiers.yaml`, `config/scope.yaml` | parametry i ręczne korekty podziału | ponowny podział, powtarzalność |

### Dane lokalne (poza gitem)

| Plik | Uwaga |
|---|---|
| `data/interim/features.gpkg`, `ring1_membership.gpkg`, `ring1_ownership.gpkg`, `ring1_work_units.csv`, `ring1_roads.osm` | baza do podziału, odtwarzana skryptami `10`–`13` |
| `data/derived/zones_v02/zone_N/zone_N.osm`, `_reference.osm` | paczki stref do JOSM (sha256 w sidecar `.json`) |
| `data/derived/pilot_kit/R1`, `R2` | kity pilotażowe (`units_R*.xlsx`, obszary pracy) |
| `handoff_R1.zip`, `handoff_R2.zip` | paczki dla oceniających (`make_handoff.sh`) |

### Skrypty i narzędzia

| Narzędzie | Do czego |
|---|---|
| `src/10`–`13` | cechy, przynależność, jednostki pracy, własność |
| `src/16`, `src/22` | podział na strefy (v0, v0.2); `22` użyjemy ponownie po pilotażu |
| `src/23_zone_packages.py` | paczki stref dla JOSM |
| `src/19_osm_submit.py`, `src/21_ownership_check.py`, `src/18_osm_conflicts.py`, `src/osm_io.py`, `src/30_intake_submission.py` | zgłaszanie, kontrola własności, konflikty, odbiór zgłoszeń |
| `src/28_merge_submissions.py` + `scripts/merge_submissions.sh` | scalanie zgłoszeń wszystkich stref |
| `scripts/submit_edits.sh`, `josm_pilot.sh`, `check_setup.sh`, `make_handoff.sh`, `selftest_handoff.sh`, `intake_submission.sh`, `prepare_pilot_osm.sh`, `verify_inputs.sh` | obsługa oceniających i kontrola środowiska |
| `src/29_merge_tests.py`, `src/25_josm_ops.py`, `src/24_real_workflow.py` | testy regresyjne workflow (uruchamiać po każdej zmianie reguł) |

### Dokumentacja

| Dokument | Zawartość |
|---|---|
| `docs/decisions.md` | rejestr decyzji D1–D11 ze statusami |
| `docs/workflow/osm_editing.md` | pełny workflow edycji i scalania |
| `docs/pilot/protocol.md`, `ONBOARDING.md`, `osm_tags_cheatsheet.md` | instrukcje dla oceniających; protokół i checklisty będą punktem wyjścia dla pozostałych stref |
| `docs/SETUP.md` | środowisko i wartości kontrolne |
| `reports/*.md` | raporty z uruchomień (01–11) jako dowody i wartości referencyjne |

### Kluczowe liczby referencyjne

- RING 1: 7,1 km², 2039 klastrów skrzyżowań, 215 klastrów sygnalizacji, 190 przejść tramwajowych, 7018 jednostek pracy (5804 krawędzie drogowe, 451 odcinków tramwajowych, 341 miejsc / 763 jednostki w miejscach).
- Km: A 119,4 (w tym tramwaj 43,3), B 85,3, C 86,5.
- Podział v0.2: 11 stref, balans 1,116 (po własności), 252 krawędzie szwowe (16,7 km), 15 grup mostowych.
- Pilotaż: strefy 3 i 4, 29 + 33 jednostki w próbie, 6 jednostek kalibracyjnych (po 3 w każdej strefie), `pilot-v2`.
