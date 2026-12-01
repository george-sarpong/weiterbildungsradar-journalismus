# Gegenprüfung Lauf 046 (P33, getrennter Agent nach E336), 01.12.2026

**Urteil: FAIL** – 6 Blocker, 12 Hinweise.

Geprüft: `paket33/scripts/lauf_046.py`, `stapel.py`, `zusammenfuehren.py`; `eingang/046_20261201_kernliste.csv` (329 Zeilen), `eingang/046_20261201_anbieter.csv` (196 Zeilen) gegen `paket33/arbeit/ergebnis_046.csv`, `pruefung_01–18.csv` (216 kid) und die Seitentexte in `/home/claude/p33_lokal/stapel/` (nur gelesen). Am Repo wurde nichts geändert. Der Wiederholungslauf lief in einer Kopie ausserhalb des Repos.

## Kurzbefund

| Bereich | Ergebnis |
|---|---|
| Vollständigkeit Bestand | 117/117 Bestandseinträge haben eine Zeile `B:` (113 geprüft, 4 «nicht nachgeprüft: keine Adresse»: ANB-1372, -1373, -1375, -1376). Keine Doppelzeilen. |
| Vollständigkeit Kandidaten | 314 Kandidaten: 250 mit eigener Zeile `K:`; die 64 mit `in_kernliste_de = JA` stehen über ihre Zeile `B:` in der Liste (alle 64 vorhanden). Keine `K:`-Zeile ohne Kandidat. 216 Abruf-kid = 216 Prüfungen. |
| Zitate | Alle 418 Zitate stehen wörtlich im Seitentext (eigene Nachprüfung). 391 stehen auf `beleg_url`, 27 nur auf einer anderen Seite desselben kid (H3). |
| Wiederholbarkeit | `lauf_046.py` in einer Kopie neu gestartet: Ergebnis bytegleich mit beiden Eingangsdateien und `ergebnis_046.csv`. |
| `python3 -I scripts/eingang_pruefen.py` | Exit 0: 31 Dateien ohne Fehler, Kernliste 183 Einträge (124 AUFGENOMMEN). |
| `python3 -I paket33/tests/test_paket33.py` | 7/7 PASS (K01, K03). Die Entscheidlogik von `lauf_046.py` hat keine Tests (H12). |

## Blocker

**B1 – Bei offener Owner-Frage wird trotzdem endgültig entschieden.** Die Regel lautet «PRUEFEN nur mit Owner-Frage», und der Docstring von `lauf_046.py` verlangt: «Frage an den Owner → Prüfblatt, keine Änderung». Der Code prüft die Frage aber erst nach allen Ausschlussgründen: In `entscheid()` kommen KEIN_CH_ZUGANG und AUSSERHALB_SCOPE vor `frage_owner`, und der Bestandszweig fragt `frage_owner` gar nicht ab. In 9 Fällen hat der Prüfer genau die Entscheidung dem Owner vorgelegt, die der Code dann selbst trifft:
- `B:ANB-0172` RTL Journalistenschule → AUFGENOMMEN (E331). Frage: «Soll die RTL Journalistenschule … entgegen dem bisherigen Status NUR_AUSBILDUNG aufgenommen werden?»
- `K:D:publix.de` → KEIN_CH_ZUGANG (siehe B2)
- `K:N:hochschule angewandte wissenschaften kiel` → KEIN_CH_ZUGANG (siehe B2)
- `K:D:lmsaar.de`, `K:D:th-koeln.de`, `K:N:bundesverband medientraining in deutschland bmtd`, `K:N:hochschule fresenius inkl amd akademie mode design`, `K:N:hochschule karlsruhe technik wirtschaft`, `K:N:zevedi tu darmstadt stiftung mercator` → AUSSERHALB_SCOPE. Gefragt war jeweils, ob E332 greift, z. B. ob Medienmanagement oder Medienpraxis vorliegt oder ob es ein Fellowship mit Lernanteil ist.

Folge: Diese 9 Fälle gehören auf PRUEFEN, der Bestand RTL bleibt unverändert im Prüfblatt. Inhaltlich wäre RTL nach dem Beleg vertretbar («Professionell Projekte pitchen 3.-4.12.2026», «Spannende Workshops für alle Journalist:innen»), entschieden hat das aber der Code und nicht der Owner.

**B2 – Alle drei neuen KEIN_CH_ZUGANG halten der Regel E333 nicht stand.** E333 verlangt eine belegte Beschränkung *aller* Weiterbildungen auf DE-Staatsangehörigkeit, Wohnsitz oder Arbeitsort in DE, Mitarbeit bei deutschen Medien oder eine geschlossene Mitgliedschaft.
- `K:D:publix.de` (ANB-1399): Das Zitat ist mitten im Satz abgeschnitten. Der Seitentext geht so weiter: «… fest oder frei für deutsche Redaktionen (öffentlich-rechtliche oder private Medien), in Nachrichtenagenturen **oder mit eigenen Formaten auf Online- und Social-Media-Plattformen** tätig sind». Die dritte Variante ist nicht an Deutschland gebunden, eine Beschränkung auf DE-Medien ist also nicht belegt. Dazu kommt die Owner-Frage (B1).
- `K:D:reporter-ohne-grenzen.de` (ANB-1400): Die Beschränkung «Journalist*innen aus Ländern mit eingeschränkter Presse- und Informationsfreiheit» ist keine E333-Kategorie; die Bemerkung des Prüfers sagt selbst «nicht DE-gebunden». Das Jahr ist nur rückblickend belegt («Bis Ende 2025 …»), eine Ausschreibung für 2026 oder 2027 fehlt. Der Code KEIN_CH_ZUGANG ist hier also falsch. Richtig wäre PRUEFEN mit Owner-Frage oder ein anderer Grund mit Beleg.
- `K:N:hochschule angewandte wissenschaften kiel` (ANB-1421): Vorausgesetzt wird ein Volontariat bei einem Vertragsunternehmen der HAW Kiel. Dass das nur deutsche Medien sind, ist nicht belegt (Bemerkung: «im Text nicht genannt»). Der zweite Master wurde nicht abgerufen, BESCHRAENKT_ALLE ist also nicht für alle Programme belegt. Dazu kommt die Owner-Frage (B1).

**B3 – Doppelte Anbieter in der Anbieter-Tabelle und in der Kernliste DE.** `lauf_046.py` gleicht neue Anbieter nur über den normalisierten Namen ab, nicht über die Domain der Kursübersicht. Das Zusammenlegen («Neue Domain-Gruppen mit gleichem Namen zusammenlegen») steht in `zusammenfuehren.py` nur als Kommentar, der Code dazu fehlt. Und ein Kandidat mit dem Schlüssel `MEHRDEUTIG:` erhält eine neue ID, statt auf «offen» zu gehen. Folgen in Lauf 046:
- `K:N:sgd` → **ANB-1428 «SGD»** AUFGENOMMEN ist doppelt zu **ANB-1342 SGD Studiengemeinschaft Darmstadt** (Bestand AUFGENOMMEN; im selben Lauf erhält ANB-1342 die Kursübersicht sgd.de). Der Prüfer vermerkt selbst «vermutlich gleicher Anbieter wie B:ANB-1342». Ausserdem nennt der Text kein Jahr («Start jederzeit»).
- `K:MEHRDEUTIG:ANB-0177,ANB-1314` → **ANB-1407** «Deutsche Journalistinnen- und Journalisten-Union in ver.di» (PRUEFEN) ist doppelt zu **ANB-0177 dju in ver.di** (Bestand AUFGENOMMEN, dju.verdi.de). Der Suchhinweis lautet sogar «BEKANNT ANB-0177».
- **ANB-1377 / ANB-1408**: beide Akademie Überlingen (akademie-ueberlingen.de).
- **ANB-1379 / ANB-1410**: beide Allensbach Hochschule (allensbach-hochschule.de).
- **ANB-1393 / ANB-1427**: beide LVQ (lvq.de), mit widersprüchlichem Status: einmal AUSSERHALB_SCOPE, einmal PRUEFEN.

**B4 – Sitzregel F1 verletzt: Das Sitzland kommt aus der Domain einer fremden Seite.** Gleiche Fehlerart wie B1 der Gegenprüfung P32. Ursache: Ist `kursuebersicht` leer, nimmt `lauf_046.py` ersatzweise `beleg_url` und leitet daraus Sitzland DE (DOMAIN_P32) ab. Der Code prüft nicht, ob der Host dem Anbieter gehört.
- **ANB-1383 DJV Niedersachsen** (`K:D:djv-niedersachsen.de`): Kursübersicht und Sitzland stammen von **djv-nrw.de/weiterbildung/**, also von der Kursübersicht des Bestandsanbieters ANB-1310 DJV-NRW. Die Frage «Bestand» ist UNKLAR (eigene Seite HTTP 500), trotzdem steht der Eintrag auf AUFGENOMMEN.
- **ANB-1416 Deutsche POP**: Sitzland aus dem Portal mystipendium.de.
- **ANB-1429 Süddeutsche Zeitung**: Sitzland und Kursübersicht aus einem Artikel auf turi2.de.
- **ANB-1418 Filmuniversität Babelsberg**: Sitzland und Kursübersicht von uni-potsdam.de, also von einer anderen Hochschule.

**B5 – Zwei AUFGENOMMEN ohne tragfähigen Beleg.**
- `K:N:sgd` (ANB-1428): kein Jahr 2025–2027 im Text («Journalist/in (SGD)», «jederzeit anmelden»); zusätzlich doppelt (B3).
- `K:D:djv-niedersachsen.de` (ANB-1383): Der Termin («03.12.2026 … Angebot des DJV Niedersachsen») steht nur auf der Seite des DJV NRW; die eigene Seite ist nicht belegt (Bestand UNKLAR). Der Eintrag gehört auf offen (Lauf 047) und nicht auf AUFGENOMMEN mit fremder Kursübersicht.

**B6 – Kandidaten mit OUT-Vermerk aus der Vorprüfung ohne Prüfung endgültig ausgeschlossen.** `stapel.py auftrag` ruft jeden Kandidaten mit `OUT_VORPRUEFUNG` nicht ab, und `lauf_046.py` schreibt dazu «kein Eintrag: OUT laut Suche». Die ANLEITUNG_SUCHE sieht OUT-Hinweise aber nur vor, «damit die Prüfung den Grund belegen kann». Bei 25 dieser Kandidaten stützt sich das OUT nur auf den ersten Kurstitel aus mein NOW, mit dem Vermerk «andere Kurse nicht gesichtet». Darunter sind Anbieter mit vielen Treffern zu «Journalismus/Redakteur» und Titeln, die unter E332 als Medienpraxis gelten können (Social Media, Texten):
- `K:N:alfatraining bildungszentrum` (15 Angebote; derselbe Anbieter ist über `K:D:alfatraining.de` AUFGENOMMEN!)
- `K:N:distart education` (12; «Content Marketing für Redakteure»)
- `K:N:talentspring academy group` (11; «Copywriting»)
- `K:N:xdi experience design institut` (17)
- `K:N:smd performance media` (27)
- `K:N:ecomex` («Social Media Marketing für Redakteure»)
- `K:N:sae institute` (3; SAE bietet Audio und Video an, also Medienproduktion)
- `K:N:code s academy ramona sander`, `K:N:indisoft`, `K:N:kisa akademie`, `K:N:lutz grub academy`, `K:N:mentify learn`, `K:N:velptec`, `K:N:learnix`, `K:N:hecker consulting` (je 2–4 Angebote)

Diese Fälle gehören auf «offen (Lauf 047)» oder in die Prüfung. Wo «1 Angebote» vermerkt ist (Technische Redaktion, Sprachkurse) und bei den Fällen mit Sitz AT, CH oder NL ist der Ausschluss vertretbar.

## Hinweise

- **H1 Falsche Herkunft «Impressum».** Ist `zitat_sitz` gefüllt, schreibt `lauf_046.py` immer «Impressum: «…»» in `sitzland_beleg`. Laut den Bemerkungen der Prüfer stammt das Zitat aber oft aus einem Kontaktblock, einer Postadresse, einem Veranstaltungsort, einer Fusszeile oder einem Portal. Betroffen: ANB-1395 MADSACK, -1399 Publix, -1403 VDS, -1414 BMTD, -1421 HAW Kiel, -1422 Fresenius (Portal aubi-plus.de), -1424 HdM («Sitz aus Veranstaltungsort»), -1426 LMU, -1432 THWS («THWS location: Würzburg, Campus Münzstraße»). Der Wert DE stimmt, das Etikett nicht. Vorschlag: «Adressangabe: «…» (URL)».
- **H2 Defekte CSV `abruf_046_ohne_abruf.csv`.** `stapel.py` schreibt die kid ohne Anführungszeichen, und kid mit Kommas (`K:MEHRDEUTIG:ANB-0004,…`, `K:MEHRDEUTIG:ANB-0110,ANB-0111`) werden zerlegt. Darum stehen Donau-Uni (AT) und MAZ (CH) in `ergebnis_046.csv` als «offen (Lauf 047): keine eigene Adresse gefunden» statt «kein Eintrag: OUT laut Suche». An den Eingangsdaten ändert das nichts.
- **H3 Zitatprüfung zu weit.** `stapel.py zitate` sucht im Text aller Seiten eines kid und nicht, wie der Docstring sagt, «im Seitentext der Beleg-Adresse». 27 Zitate stehen nur auf einer anderen Seite. `quelle()` in `lauf_046.py` nennt aber immer `beleg_url`, auch für `zitat_zugang` und `zitat_sitz` von anderen Seiten.
- **H4 Schwache Belege für Jahr oder Kurs bei AUFGENOMMEN (vertretbar, besser ersetzen):**
  - `K:D:alfatraining.de`: Die Kursstarts gelten allgemein, ein Medienkurs mit Termin ist nicht genannt (Bemerkung des Prüfers).
  - `K:D:djv-sachsen.de`: «am 12. Dezember» ohne Jahr; das Jahr ergibt sich nur aus dem Beitragsdatum 25.11.2026.
  - `K:D:sportjournalist.de`: «am 1. Dezember» ohne Jahr; das Jahr ergibt sich aus dem Seitenkontext 2026/2027.
  - `K:N:albert ludwigs universität freiburg im breisgau`: Das Zitat enthält kein Jahr; das Jahr steht nur indirekt auf fz.uni-freiburg.de («Semestereröffnung der DFH-geförderten Studiengänge … 22.10.2026»).
  - HdM, THWS, Uni Potsdam: nur allgemeine Bewerbungstermine bzw. Info-Tag.
  - `K:N:universität hamburg`: Das Jahr stammt aus dem Datum einer Ordnung (18.07.2025), nicht aus einem Termin.
- **H5 Sitzland unbelegt bei Einträgen der Kernliste DE.** ANB-1405 WPK (wpk.org, AUFGENOMMEN) und ANB-1415 DCI stehen mit Sitzland «nicht erfasst» in der Kernliste DE. Bei WPK wurde ausserdem nicht geprüft, ob Nichtmitglieder teilnehmen können.
- **H6 Kursübersicht auf einem Portal.** Bestand ANB-1353 IHK-Akademie Ostwestfalen → studysmarter.de, obwohl `stapel.py` diese Domain selbst als Portal führt. ANB-1422 Fresenius → aubi-plus.de. ANB-1411 Bauer → Artikel auf autozeitung.de (eine Marke des Konzerns). Vorschlag: Portal-Hosts als Kursübersicht ablehnen und «nicht erfasst» lassen.
- **H7 Wissenschafts-Master ohne Owner-Frage werden zu «offen (Lauf 047)».** Betroffen: TU Dresden, TU Ilmenau, Universität Duisburg-Essen, Universität Jena, Universität Bamberg, TU Braunschweig (`scope = PRUEFEN_WISSENSCHAFT`). Lauf 047 ist aber für fehlende Seiten vorgesehen. Diese Fälle gehören mit einer Owner-Frage ins Prüfblatt.
- **H8 Widersprüchliche Ergebnisse für denselben Anbieter in `ergebnis_046.csv`.** Kandidaten wurden nicht zusammengelegt (siehe B3). Betroffen: alfatraining (AUFGENOMMEN / kein Eintrag), cimdata, DJV Niedersachsen, ebam, IU, Macromedia, Fresenius (je einmal mit Entscheid, einmal «offen: keine eigene Adresse»), SAE (`K:ANB-0124` / `K:N:sae institute`). DJV Hessen: `K:D:djv-hessen.de` PRUEFEN neben `K:N:djv hessen` offen.
- **H9 LMU IEC (ANB-1392, NUR_AUSBILDUNG).** Das Zitat in der Quelle ist der Titel des Bootcamps; der Grund («designed for researchers and students») steht nur in der Bemerkung. Ausserdem ist das IEC eine Einrichtung der LMU (ANB-1426, AUFGENOMMEN) und keine eigene Gesellschaft. Ein eigener Anbieter ist nach F5 fraglich.
- **H10 Bestandszweig ohne Schutzprüfung.** Der Wechsel nach E331 prüft weder `bestand` (NEIN/UNKLAR) noch `frage_owner`. Der Wechsel auf KEIN_CH_ZUGANG im Bestand prüft `frage_owner` ebenfalls nicht. In diesem Lauf betrifft das nur RTL (B1), künftige Läufe sind aber nicht geschützt.
- **H11 Kandidaten ohne Adressrecherche.** Von den 80 Kandidaten mit «offen: keine eigene Adresse gefunden» sind 43 in `adressen_R*.csv` als «nicht gefunden» vermerkt. 37 kamen nie in die Adressrecherche, vor allem Einträge aus DAAD und bpb (z. B. Universität Leipzig, Hochschule Hannover, Macromedia University). Diese Fälle sollte Lauf 047 übernehmen.
- **H12 Tests.** `test_paket33.py` prüft nur Codes im Eingang (K01, K03). Für `entscheid()` (Reihenfolge der Regeln, Owner-Frage), für Dubletten (Domain, MEHRDEUTIG) und für F1 (Host der Kursübersicht gleich Anbieter, keine Ersatz-URL aus `beleg_url`) gibt es keine Tests. Die Wiederholbarkeit (K02) habe ich selbst bestätigt: bytegleich.

## Stichprobe (alle verlangten Fälle)

| kid | Ergebnis | Zitat trägt? | Jahr 2025–2027 | Medienbezug | Befund |
|---|---|---|---|---|---|
| B:ANB-0172 RTL Journalistenschule | AUFGENOMMEN (E331) | ja | 3.-4.12.2026 | ja | B1 (Owner-Frage übergangen) |
| B:ANB-1336 HS Magdeburg-Stendal | AUFGENOMMEN (E331) | ja (Master Journalismus) | WS 2027/28 | ja | in Ordnung |
| K:D:alfatraining.de | AUFGENOMMEN | schwach | allgemein 2026 | Kategorie Medien | H4, H8 |
| K:D:cimdata.de | AUFGENOMMEN | ja | 7.12.2026 | Video | in Ordnung |
| K:D:djv-niedersachsen.de | AUFGENOMMEN | fremde Seite | 03.12.2026 | ja | B4, B5 |
| K:D:djv-sachsen.de | AUFGENOMMEN | ja | indirekt 2026 | ja | H4 |
| K:D:ebam.de | AUFGENOMMEN | ja | 12.02.2027 | Online-Journalismus | in Ordnung |
| K:D:filmschule.de | AUFGENOMMEN | ja | Kohorte 2026 | Film/TV-Produktion | in Ordnung |
| K:D:macromedia-fachhochschule.de | AUFGENOMMEN | ja | SoSe 2027 | Medienmanagement (mit PR-Anteil) | in Ordnung, H8 |
| K:D:sportjournalist.de | AUFGENOMMEN | ja | indirekt 2026 | ja | H1, H4 |
| K:D:wpk.org | AUFGENOMMEN | ja | 15.01.2027 | ja | H5 |
| K:N:albert ludwigs universität freiburg | AUFGENOMMEN | Titel ohne Jahr | indirekt 2026 | ja | H4 |
| K:N:bauhaus universität weimar | AUFGENOMMEN | ja | 15/07/2027 | Medienmanagement | in Ordnung |
| K:N:hochschule medien stuttgart | AUFGENOMMEN | allgemein | 15.01.2027 | ja | H1, H4 |
| K:N:ludwig maximilians universität münchen | AUFGENOMMEN | ja | WiSe 2025/26 | ja | H1 |
| K:N:sgd | AUFGENOMMEN | Titel ohne Jahr | nein | ja | B3, B5 |
| K:N:technische hochschule würzburg schweinfurt | AUFGENOMMEN | allgemein | 15.01.2027 | Journalismus als eigener Teil | H1, H4 |
| K:N:technische universität dortmund | AUFGENOMMEN | ja | WiSe 2026/27 | ja | in Ordnung |
| K:N:universität hamburg | AUFGENOMMEN | ja | Ordnung 2025 | Praxismodul Recherche | H4 |
| K:N:universität potsdam | AUFGENOMMEN | allgemein | 12.03.2027 | Film/TV-Management | H4 |
| K:D:publix.de | KEIN_CH_ZUGANG | nein (Zitat abgeschnitten) | 2026 | ja | B1, B2 |
| K:D:reporter-ohne-grenzen.de | KEIN_CH_ZUGANG | nein (keine E333-Kategorie) | nur rückblickend 2025 | ja | B2 |
| K:N:hochschule angewandte wissenschaften kiel | KEIN_CH_ZUGANG | nein (DE-Bindung unbelegt) | WS 2026/27 | ja | B1, B2 |
| K:D:lmu.de (IEC) | NUR_AUSBILDUNG | Grund nur in Bemerkung | 2026 | Media Innovation | H9 |
| K:N:bauer journalistenschule | NUR_AUSBILDUNG | ja (18 Monate Grundausbildung) | Artikel 2025 | ja | H6 |
| K:N:süddeutsche zeitung | NUR_AUSBILDUNG | ja (Volontariat ab April 2027) | 2027 | ja | B4 (Sitz turi2.de) |
| K:D:madsack-medien-campus.de | NUR_INTERN | ja («begleiten wir Mitarbeitende») | – | ja | H1 |

## Nachprüfung (Fassung 2 von `lauf_046.py`, 01.12.2026)

**Urteil: FAIL** – B1–B6 sind erledigt, es gibt 1 neuen Blocker (N1) und 3 neue Hinweise (NH1–NH3).

Geprüft: `lauf_046.py` Fassung 2, `abruf_046_ohne_abruf.csv`, `zitate_046.csv` (neue Spalte `url`), die neu erzeugten Dateien `eingang/046_*` und `ergebnis_046.csv`. Der Wiederholungslauf in einer Kopie ausserhalb des Repos ist bytegleich. `eingang_pruefen.py`: Exit 0, Kernliste 180 Einträge (118 AUFGENOMMEN). `test_paket33.py`: 7/7. Vollständigkeit: 367 Zeilen, keine Doppelzeilen; alle 117 Bestandseinträge und alle 314 Kandidaten sind vertreten.

| Blocker | Stand | Beleg |
|---|---|---|
| B1 Owner-Frage | erledigt | `entscheid()` prüft die Frage gleich nach ERLOSCHEN. Der Bestand ändert sich nur bei `bestand = JA` und ohne Frage. RTL (`B:ANB-0172`): Status unverändert, nur die Kursübersicht ist gesetzt. Die 8 Kandidaten aus B1 stehen auf PRUEFEN. |
| B2 KEIN_CH_ZUGANG | erledigt | Publix (ANB-1405), Reporter ohne Grenzen (ANB-1406) und HAW Kiel (ANB-1390) stehen auf PRUEFEN mit Frage; KEIN_CH_ZUGANG kommt nicht mehr vor. |
| B3 Dubletten | erledigt | SGD → «schon in Kernliste DE (ANB-1342)». dju → «offen (Lauf 047): mehrdeutiger Abgleich». Überlingen, Allensbach, LVQ und LMU-IEC sind je zu einem Anbieter zusammengelegt, der Rest steht als «Dublette von …». Unter den 63 neuen Anbietern teilt keiner eine Domain mit einem anderen neuen oder mit einem Bestandseintrag. |
| B4 Sitzregel F1 | erledigt bis auf N1 | Deutsche POP, Süddeutsche Zeitung, Filmuniversität, Fresenius und Bauer haben keine Kursübersicht mehr auf einer fremden Domain; das Sitzland steht auf «nicht erfasst» bzw. kommt aus der Fundstelle der Prüfung. |
| B5 Jahr | erledigt | Alle 14 AUFGENOMMEN (13 Kandidaten und Magdeburg) haben ein Jahr 2025–2027 im Zitat zur Weiterbildung. SGD, DJV Sachsen, VDS und Freiburg stehen auf PRUEFEN mit Frage (SGD über den Bestand ANB-1342). |
| B6 Vorprüfung | erledigt | 25 Kandidaten stehen auf «offen (Lauf 047): Vorprüfung nur erster Kurstitel (B6)». |
| H2 CSV | erledigt | Die kid mit Komma stehen jetzt in Anführungszeichen. |

**N1 (neuer Blocker) – DJV Niedersachsen fälschlich mit DJV NRW zusammengelegt.** `eigene_domain("https://www.djv-nrw.de/weiterbildung/", "DJV Niedersachsen")` erkennt djv-nrw.de als eigene Domain, weil der Domain-Teil «djv» im Namen vorkommt. Über `dom_bestand` wird `K:D:djv-niedersachsen.de` dann ANB-1310 (DJV-NRW) zugeordnet und steht als «schon in Kernliste DE (ANB-1310, über Bestand geprüft)». Ein eigener Anbieter (eigene Domain djv-niedersachsen.de, eigener Landesverband) verschwindet so, und der falsche Grund «über Bestand geprüft» verdeckt das. Richtig wäre «offen (Lauf 047)», weil die eigene Seite HTTP 500 lieferte. Vorschlag: Bei Kandidaten mit Schlüssel `D:` nur diese Domain als eigene gelten lassen, und gemeinsame Kürzel (z. B. «djv») nicht als Namensbeleg werten. Weitere Fälle dieser Art habe ich nicht gefunden: Bei allen anderen Kandidaten mit Schlüssel `D:` stimmt die gewählte Domain mit dem Schlüssel überein.

**NH1** – Umlaute werden nicht umgeschrieben. Domains wie th-nuernberg.de und th-koeln.de passen darum nicht zu «Nürnberg» bzw. «Köln», und Kürzel unter 3 Zeichen (iu.de, h-ka.de) werden ignoriert. Folge: TH Nürnberg (ANB-1438), TH Köln (ANB-1439), IU (ANB-1435) und HKA (ANB-1434) haben keine Kursübersicht und kein Sitzland. Das ist vorsichtig und kein Datenfehler, kostet aber belegbare Felder (ü→ue, ö→oe ergänzen).

**NH2** – `JAHR` gilt auch, wenn das Jahr nur im Zitat zu Scope oder Zugang steht. In diesem Lauf betrifft das keinen AUFGENOMMEN-Fall, alle haben das Jahr im Zitat zur Weiterbildung. Vorschlag: das Jahr nur aus `zitat_weiterbildung` nehmen.

**NH3** – Hinweise aus der ersten Prüfung, die bleiben (nicht verlangt): H4 alfatraining (allgemeine Kursstarts, kein Medienkurs genannt), H5 WPK und DCI mit Sitzland «nicht erfasst», H11 und H12 (Tests für die neue Logik fehlen weiterhin).

## Nachprüfung 2 (N1, neue `eigene_domain()`, 01.12.2026)

**Urteil: PASS** – N1 ist erledigt, die Änderung bringt keine neuen Blocker, aber 1 neuen Hinweis (NH4).

Geprüft: `eigene_domain()` (jeder Domain-Teil muss zum Namen passen, Umlaut-Umschrift, Initialen), die neue Regel «AUFGENOMMEN nur mit Zitat zur Weiterbildung auf eigener Domain» und die neu erzeugten Dateien `eingang/046_*` und `ergebnis_046.csv`.
- Der Wiederholungslauf in einer Kopie ist bytegleich.
- `eingang_pruefen.py`: Exit 0, Kernliste 181 Einträge. `test_paket33.py`: 7/7.
- Vollständigkeit: 367 Zeilen, keine Doppelzeilen; alle 117 Bestandseinträge und alle 314 Kandidaten sind vertreten.

- **N1 erledigt:** `K:D:djv-niedersachsen.de` ist jetzt der eigene Anbieter ANB-1433 «DJV Niedersachsen». Status PRUEFEN mit der Frage «Kursbeleg nur auf fremder Seite (djv-nrw.de) …». Sitzland «nicht erfasst», keine Kursübersicht. Es gibt keine Zuordnung mehr zu ANB-1310.
- **Keine neuen Dubletten:**
  - Keiner der 64 neuen Anbieter teilt eine Domain mit einem anderen neuen oder mit einem Bestandseintrag.
  - Es gibt keine gleichen Namen.
  - SGD wird weiterhin ANB-1342 zugeordnet.
  - Überlingen, Allensbach, LVQ und LMU-IEC bleiben zusammengelegt.
- **AUFGENOMMEN unverändert:** dieselben 13 Kandidaten wie in Nachprüfung 1, dazu Magdeburg im Bestand. Alle haben ein Jahr 2025–2027 im Zitat zur Weiterbildung, und das Zitat steht auf der eigenen Domain.
- **NH4 (Hinweis, kein Blocker):** Die strengere Regel verwirft auch echte eigene Domains, deshalb erhalten 9 Bestandseinträge keine Kursübersicht mehr. Das ist vorsichtig und ergibt keine falschen Daten, kostet aber belegbare Felder. Betroffen:
  - ANB-0180 DJS (djs-online.de)
  - ANB-1316 ver.di-Bildungszentren (bildungsportal.verdi.de)
  - ANB-1336 Magdeburg-Stendal (h2.de; der Teil hat unter 3 Zeichen, die Liste der Teile ist also leer)
  - ANB-1343 FEB (fernakademie-klett.de)
  - ANB-1349 VHS Jülicher Land (vhs-juelicher-land.de; «vhs» passt nicht zu «Volkshochschule»)
  - ANB-1352 VHS Hochschwarzwald
  - ANB-1353 IHK OWL (Portal, richtig verworfen)
  - ANB-1370 DW Akademie (dw.com, Teil unter 3 Zeichen)
  - ANB-1374 Evangelische Journalistenschule

  Vorschlag für Lauf 047: Bekannte Abkürzungen (vhs, dw, h2) und Markennamen (klett) als Liste von Ausnahmen führen, oder den Host der Kursübersicht aus dem Bestand übernehmen.
