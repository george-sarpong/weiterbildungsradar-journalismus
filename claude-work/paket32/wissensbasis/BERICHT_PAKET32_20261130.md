# BERICHT PAKET 32 «Kernliste Deutschland», 30.11.2026

Grundlage: SPEZIFIKATION_PAKET32_20261130.md (Fassung 3, freigegeben E322); Owner-Entscheide E319 (Weiterbildung zuerst), E320 (allgemeine Anbieter bundesweit, auch kleine), E321 (CH-Zugang deutscher Kurse); Befunde E323 (Kandidatenrecherche), E324 (Gegenprüfung).
Arbeitszweig `claude/datenharmonisierung`, gepusht. Kein Release, kein Merge.
Beleg: [GEPRÜFT] von Claude gezählt oder getestet.

## 1. Ergebnis in Kürze

- **Kernliste als Eingangsart** (Spezifikation §4): Ausgangsstand `daten/kernliste.csv` (nur Kopf), Eingangsdatei `NNN_JJJJMMTT_kernliste.csv`, Reihenfolge je Laufnummer Anbieter, Kernliste, Korrekturen, neue Angebote. Regeln L01–L08 in `scripts/eingang.py`; Ausgaben `paket3/out/kernliste_aktuell.csv` und `kernliste_protokoll.csv`; Messung A in `eingang_pruefen.py` je Markt und Bezug. [GEPRÜFT]
- **Lauf 044** (`paket32/scripts/lauf_044.py` aus `paket32/config/kandidaten_de.csv`):
  - Anbieter: 81 neue Anbieter (ANB-1296 ff.), Sitzland DE nach F1 bei 63 Anbietern (Domain-Endung .de der Kursübersicht), sonst «nicht erfasst». Anbieter-Tabelle 1'295 → 1'376.
  - Kernliste DE: 117 Einträge. AUFGENOMMEN 41 (medienspezifisch 34, allgemein 7), PRUEFEN 63, NICHT_AUFGENOMMEN 13 (NUR_AUSBILDUNG, E319).
  - Messung A: 0 von 41 abgedeckt (die Angebote kommen im nächsten Paket).
- **Master und Protokoll bytegleich** mit d1e071c (SHA-256 5d82d9a1…, d5e603fc…). [GEPRÜFT]
- **Prüfblatt für den Owner:** Sheet «Prüfblatt Kernliste Deutschland (P32, Lauf 044)» https://claude.ai/artifact/QJXXuoKV8cRYkeUjnFtPna, Spalte «Dein Entscheid» (ok, aufnehmen, streichen, nur Ausbildung), Spalte «Hinweis Claude» mit 5 möglichen Dubletten-Paaren. Erzeugt mit `paket32/scripts/pruefblatt.py`, Datei `paket32/out/pruefblatt_kernliste_de_2026-11-30.csv`.

## 2. Herkunft der 117 Einträge

- Recherchebericht P32 (Recherche-Agent 30.11.2026, im Chat; Fundorte u. a. bpb-Liste 2020, Newsletter Netzwerk Recherche 255–263, Seminarseiten DJV-Landesverbände und dju, fernstudi.net, fortbildung24.com, volkshochschule.de-Kursfinder, Anbieterseiten): 112 Kandidaten und 17 «nur Ausbildung» = 129 Nennungen.
- Nicht übernommen: 13 Trainer:innen ohne eigenes Angebot (sie leiten Seminare der genannten Akademien; Personen ohne eigene Angebotsseite gehören nicht in die Anbieter-Tabelle), vhs.wissen live (Vortragsreihe ohne Medienpraxis, kein Anbieter), VHS Reutlingen (= ANB-0183). Zusammengelegt, weil zweimal genannt: Henri-Nannen-Schule, Axel Springer Academy, Hanns-Seidel-Stiftung, DW Akademie. Ergibt 110.
- Dazu 7 DE-Anbieter aus dem Master, die der Bericht nicht nennt (Fernseh Akademie Mitteldeutschland, WAVE Akademie, Katrin Röpke, WAM, ProContent, MPIfG, Netzwerk Journalismus): alle PRUEFEN. Zusammen 117; alle 35 DE-Anbieter des Masters stehen in der Kernliste.
- Status nach Beleg: AUFGENOMMEN nur mit belegtem Angebot 2025–2027 und konkretem Kurs; Status ungeprüft (meist bpb 2020), Abgrenzung Aus-/Weiterbildung unklar (Fernlehrgänge «Journalist»), literarische Schreibschulen (Scope E005) oder Zielgruppe unklar → PRUEFEN.

## 3. Abweichungen von der Spezifikation

- Dritter Status PRUEFEN (Spezifikation §4 kannte nur AUFGENOMMEN/NICHT_AUFGENOMMEN): Kandidat ohne ausreichenden Beleg; zählt nicht zur 90-%-Basis, bis der Owner entscheidet.
- Spalte `aufnahme_grund` und Regel L08 der Fassung 3 entfallen, weil die Einschränkung «gross» (F4) mit E320 entfiel; die Regeln sind neu nummeriert (L08 = Quelle, Herkunft, Register).
- Teilläufe 044/045/046: alle Kandidaten in einem Lauf 044, weil der Recherchebericht sie gemeinsam lieferte; das Prüfblatt ist nach Status sortiert.
- Typ MEDIENHAUS ergänzt (Medieninnovationszentren, Landesmedienanstalten).
- K09 (Breite: alle 83 Grossstädte mit Ergebnis zur Volkshochschule) **nicht erfüllt**: belegt sind erst 8 Volkshochschulen; mit E320 gehören auch kleine dazu. Nächster Teillauf.

## 4. Tests [GEPRÜFT]

| Test | Ergebnis |
|---|---|
| `paket32/tests/test_paket32.py` (K03–K06) | 22/22: Fehlfälle L01–L08, Ausgangsstand ungültig (H3), Kursübersicht keine Adresse (H4), DJA ohne DE-Angebot (K05), Gutfall mit Messung A von Hand nachgerechnet (2 von 42) |
| K01 Master, Protokoll | bytegleich mit d1e071c |
| K02 Fortschreibung zweimal, Lauf 044 zweimal erzeugt | bytegleich |
| F1-Gegenprobe | 63 Sitzland-Belege, Host = Host der Kursübersicht, 0 Abweichungen |
| `eingang_pruefen.py` | 28 Dateien ohne Fehler |
| P24, Nachträge, P26 (mit jsdom), P30 | 14/14, 14/14, 14/14, 34/34 |
| P27 `test_paket27.py` | bricht ab (KeyError OFFER-HEVS-006): schon vor P32 auf d1e071c gleich; das Testgerüst kennt die neuen Angebote aus Lauf 035 (24.11.) nicht. Nicht Teil von P32 |

## 5. Gegenprüfung (getrennter Agent, F3) und Einarbeitung

Urteil zuerst FAIL wegen B1; alles eingearbeitet:
- B1 Blocker: Sitzland bei 15 Anbietern aus der Domain der Quelle statt der Kursübersicht (F1 verletzt). Behoben: nur Kursübersicht; Lauf 044 neu erzeugt (Sitzland DE 78 → 63).
- H2 Generator nicht wiederholbar: liest jetzt den festen Stand `paket32/config/anbieter_vor_044.csv` (= d1e071c).
- H3 Ausgangsstand ungeprüft: `daten/kernliste.csv` wird jetzt gegen L02, L03, L05–L08 geprüft; 2 Tests.
- H4 Kursübersicht: nur http(s)-Adresse oder «nicht erfasst»; 1 Test.
- H5 L07-Meldung: nennt jetzt die gesperrten bzw. doppelten Angebote.
- H6 mögliche Dubletten (Reporterfabrik/CORRECTIV.Lokal, Evangelische Medienakademie/Evangelische Journalistenschule, dju/dju Berlin-Brandenburg, Medienakademie Ruhr/onlinejournalismus.de, Kulmbach/ABP): im Prüfblatt markiert, Owner entscheidet.
- H7 schwache Belege: IHK-Akademie Ostwestfalen, publicon, Netzwerk Recherche, Media Lab Bayern, MIZ Babelsberg, Reporterfabrik → PRUEFEN.
- H8 Zahlen: Herleitung in §2; der Recherchebericht liegt im Chat, die Fundstellen stehen je Zeile in `quelle`.

## 6. Offen

1. **Owner:** Prüfblatt ausfüllen (rund 30–40 Min.); Übernahme als Folgelauf.
2. **Nächster Teillauf Kernliste DE:** Volkshochschulen breit (Grossstädte, grenznah Lörrach, Weil am Rhein, Waldshut-Tiengen, Freiburg, Friedrichshafen, auch kleine mit Medienprogramm), weitere DJV-Landesverbände, WPK, VDS, Rosa-Luxemburg- und Bosch-Stiftung, Landeszentralen, Hochschul-Zertifikate, private Foto-, Audio-, Sprech-, Lektoratsschulen (Lücken laut Recherchebericht).
3. Danach Recherchepaket Angebote DE über `eingang/` (CH-Zugang nach E321), Prüfung der 111 DE-Zeilen (E178).
4. Test P27 an die Angebote aus Lauf 035 anpassen (Owner-Entscheid über Testanpassung, wie E199).
