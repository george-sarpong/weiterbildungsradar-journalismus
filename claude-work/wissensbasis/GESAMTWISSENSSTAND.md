# GESAMTWISSENSSTAND mediaskills.ch – Kurzfassung, Stand 30.11.2026 (E324)

Einstieg für jeden neuen Chat. Enthält nur, was gilt und was offen ist. Die Geschichte (Nachträge, Paketverläufe, frühere Zählstände, erledigte Owner-Punkte) steht unverändert in `CHRONIK_GESAMTWISSENSSTAND_BIS_20261130.md`; dort nachlesen, wenn ein früherer Stand oder Beleg gebraucht wird.
Lesereihenfolge: dieses Dokument → `ENTSCHEIDUNGSREGISTER.csv` (Vorrang: jüngster datierter Owner-Entscheid) → jüngster Bericht (`BERICHT_PAKET32_20261130.md`) → bei Bedarf `ERLEDIGT.md`, die Chronik, ältere Berichte und Spezifikationen, `FACHROLLEN.md`, `QUELLENVERZEICHNIS.md`, `WIDERSPRUECHE.md`.
Archiv (Beleg, kein Auftrag): Projektbibel, Control Plane, MS_S00, Claim-Register, Handoff Phase A, CP01, ChatGPT-Übergabe, frühere Übergaben; Drive-IDs in der Chronik §8.
Nachträge brauchen keine Owner-Bestätigung (E257); Claude nennt sie im Abschluss eines Pakets. Beleg: [OWNER] · [GEPRÜFT] · [GELESEN] · E… = Register-ID.

## 1. Projekt

mediaskills.ch ist ein nicht-kommerzieller Weiterbildungsradar für Schweizer Medienschaffende. Owner und einziger Entscheider: George Sarpong. Claude baut, testet, harmonisiert Daten und Wissen; ChatGPT nur Zweitmeinung; George entscheidet und lädt auf Infomaniak hoch (E033). Ablauf: Daten harmonisieren → Website überarbeiten → Beta → BOSW (E034, E046). Pilot ohne Technik- und Hostingbudget (E166).

## 2. Geltende Leitentscheide

**Arbeitsweise und Release**
- GitHub nur auf `claude/datenharmonisierung`, nie `main`, Merge nur mit Freigabe (E041); Schreibrecht auf den Arbeitszweig dauerhaft (E230), in jeder Sitzung neu anzuhängen.
- Release: getestetes, versioniertes Paket; kein Rückweg, bei Fehlern neues Release (E173; Projektregel 7 nennt noch «mit Rollback», Anpassung durch den Owner offen). Release und Upload nur mit eigener Freigabe (E227). Upload durch den Owner im Infomaniak-Web-FTP: Hauptordner einmal leeren ausser `.ftpquota` und `.htaccess`, dann alle Dateien aus `website/` in einem Schritt (E146, E147, E163); `.htaccess` bleibt auf dem Server unverändert (E246); Änderungen daran als `htaccess.txt`. `SHA256SUMS.txt` liegt neben `website/` und wird nicht hochgeladen (E296).
- Hosting bis auf weiteres Infomaniak Starter: 10 MB Speicher, 1 GB Verkehr/Monat, FTP ohne SSH (E148, E167); Paket höchstens 9 MB (E148, E258 E).
- Kostenpflichtige Läufe (Firecrawl, APIs) nur mit ausdrücklicher Freigabe (E027, E047).
- Prüfperspektiven nach `FACHROLLEN.md` Fassung 3 (E184); Gegenprüfung durch getrennten Agenten, Zweitmeinung ChatGPT nur, wenn die Spezifikation es vorsieht.
- Vorgehen je Paket: Spezifikation mit Testliste → Freigabe → Umsetzung → Tests → Bericht → Nachtrag hier.

**Scope**
- Ausbau nach Priorität: 1. DACH, LI, FR, IT komplett oder Annäherung; 2. USA; 3. übriges Europa; 4. übrige Welt (E168). Annäherung = Kernliste je Land plus private Anbieter, Abdeckung 90–100 % (E171); Neurecherche DE erlaubt (E178). Schweizer Website, ausländische Kurse nur unter dem Aspekt Teilnahme aus der Schweiz (E046); kuratiert, keine Vollständigkeitsbehauptung (E006).
- Inhalt: Journalismus inkl. übertragbarer Praxis-Skills; reines PR/Marketing, fiktional-spezialisierte Gewerke, Hersteller-Academies OUT (E004, E005). Zielgruppen: Journalist:innen fest und frei, Fachleute und Wissenschaftler, Creator-Journalist:innen, Freie mit Nebenmandaten; Kurs muss auf den Journalismus einzahlen, Grenzfälle begründen (E179); Geschäftskurse für Freie nur mit Medienbezug (E180).
- Weiterbildung zuerst in allen Ländern, Ausbildung danach; Anbieter nur mit Ausbildung in der Kernliste als NICHT_AUFGENOMMEN; sehr breit suchen (Volkshochschulen, private Schulen, Fernschulen, Bildungswerke, Trainer:innen) (E319); allgemeine Anbieter mit Medienpraxis-Kursen bundesweit, auch nur mit Präsenzkursen und auch kleine (E320).
- Beta-Ausstieg, wenn in einem Monatsbuild A–E erfüllt sind (E181, E258): A Abdeckung je Land (CH, DE, AT, LI, FR, IT) ≥ 90 % der Kernliste; B 0 sichtbare Kurse mit vergangenem Enddatum, Linkquote ≥ 95 %, Prüfliste abgearbeitet; C Stichprobe 30 Einträge einmalig vor dem Ausstieg, danach 10 je Monat (E259); D feste Testfragenliste mit 50 Anfragen (noch vorzulegen); E Build reproduzierbar, Paket ≤ 9 MB, axe ohne «critical»/«serious», Lighthouse mobil ≥ 90. Nutzertests und BOSW später (E182).

**Daten**
- Nichts erfinden, Unbekanntes sichtbar, Herkunft je Feld, keine stillen Überschreibungen (E031, E047). Objektklassen trennen (E029); ein Angebot = ein Eintrag, Ort, Kursform, Sprache, Datum sind Eigenschaften der Durchführung (E138). Neue Angebote nur mit Angaben der Anbieterseite (E143). Vergangene Durchführungen bleiben, Angebote ohne aktuelle Kurse werden archiviert (HOLD, bleibt im Master, umkehrbar) (E014, E015).
- Master `claude-work/paket3/out/master_3818_aktuell.csv` ist die einzige Quelle der Website (P24, P25); Generator `scripts/generator_website.py`.
- Jede Änderung nur über `claude-work/eingang/` (E203), Kurzanleitung `eingang/LIESMICH.md`. Vier Dateiarten je Laufnummer in dieser Reihenfolge: `NNN_JJJJMMTT_anbieter.csv` (Regeln B01–B08), `…_kernliste.csv` (L01–L08, P32), `…_korrekturen.csv` (K01–K16), `…_neue_angebote.csv` (N01–N11, Scope-Code Pflicht, E205). Prüfen mit `python3 -I scripts/eingang_pruefen.py` (schreibt nichts), fortschreiben mit `python3 -I scripts/master_nachtraege.py --out paket3/out`. «wie oben» verboten (E204), Dubletten nur mit Owner-Entscheid (E206). Nächste freie Laufnummer: 045.
- Anbieter-Tabelle: Ausgangsstand `daten/anbieter.csv`, aktueller Stand `paket3/out/anbieter_aktuell.csv` (E214, E219); K15: Anbieterland = Sitzland der Kennung oder «nicht erfasst» (E218). Sitzland = Sitz des Anbieters mit Beleg (E065, E118): Domain-Endung .ch/.at/.li bzw. für deutsche Anbieter .de der Kursübersicht (E322 F1), Impressum geht vor (E123); Zweigniederlassung im CH-Handelsregister = CH (E132), Vereine und Stiftungen nach Impressum (E133).
- Kernliste je Markt: Ausgangsstand `daten/kernliste.csv`, aktueller Stand `paket3/out/kernliste_aktuell.csv` (E222, P32); Status AUFGENOMMEN / PRUEFEN / NICHT_AUFGENOMMEN mit Grund, Abdeckung OFFEN / ERFASST / KEIN_PASSENDES_ANGEBOT mit Datum; Messung A in `eingang_pruefen.py`.
- Länder: `release_markt`, `anbieter_land`, `durchfuehrungsort` (+ Sicherheitsgrad), `ch_zugang`, ISO-3166-1 (E043). CH-Zugang nie aus dem Anbieterland (E030); genannter CH-Durchführungsort = CH-Zugang JA (E066); deutsche Kurse: JA bei offener Anmeldung ohne Beschränkung (Wohnsitz, Mitgliedschaft, Arbeitgeber, Förderung), NEIN bei genannter Beschränkung, sonst «nicht erfasst»; Präsenz in Deutschland gilt als zugänglich (E321). Ort ohne Angabe: Schulregel MAZ Luzern, CFJM Lausanne, ZHdK Zürich, cap fotoschule Bern-Liebefeld, Canal9 Sierre (E134, E135), sonst nur mit Quelle (E136).
- Aktualisierung: monatlicher Build mit Prüfliste (E177), Abruf aller Kurslinks über GitHub Actions auf dem Arbeitszweig per Push von `claude-work/pruefung/auftrag.txt` (E260, E261); Routinefälle trägt Claude über `eingang/` ein, Zweifelsfälle entscheidet der Owner (E262); `pruefen_ab` = Abruf + 180 Tage, höchstens Termin − 21, frühestens Abruf + 1 (E292); 401/403/429/451 = NICHT_LESBAR (E293); Dawan nach RFC 9309 gesperrt. Kurstexte nur verschlüsselt, privater Schlüssel nur in der Arbeitsumgebung, je Sitzung neues Schlüsselpaar. Owner-Aufwand rund 1,5 Std. je Monat (E186).

**Website, Preis, Suche** (Einzelheiten im Register)
- Anzeige: fehlende Angaben «keine Angabe» (E093), «Niveau/Sprache: keine Angabe» (E100, E102); Karte zeigt Ort und CH-Zugang, kein Anbieterland (E122); Filter nach Durchführungsort, Schweiz zuerst, dann alphabetisch (E081, E242); keine redaktionelle Rangfolge, Sortierung «Zuletzt geprüft» (E020).
- Preis: CHF/EUR/USD 1:1 mit Hinweis, Originalwährung zeigen, Restbetrag in Budgetwährung (E037, E079, E080); nur Kursgebühren (E054); direkter Budgettreffer nur bei vollem unbedingtem Preis, Tarife bedingt markiert (E010, E039); Spanne nach E051/E084; «Kostenlos» / «Kostenlos mit Bedingung: …» / «Preis unbestätigt» (E052, E057); ohne MWST-Hinweis inkl. MWST (E108); Zahlenformat E115; Budgetfähigkeit nach Regel E289.
- Suche: im Browser, kein Speichern des Eingabetexts, kein Tracking, Suchtext nicht in der Adresse (E012, E091); Suche nur über Anzeigetexte (E243, E250, E251); «oder» trennt Themen (E106); Regeln aus den Nutzertests (E110).
- Datenschutz hat Vorrang, in der Beta keine Messung (E056, E075). Kein KI-Training: `robots.txt` sperrt Trainings-Crawler, Bytespider gesperrt, CCBot und MistralAI offen (E125, E130, E131). Sicherheits-Header und HTTPS-Weiterleitung per `.htaccess` (E124, E128), nur von aussen prüfen (E150); Cache-Regel (E176). Kursliste im HTML der Startseite, darf wachsen, keine Seite je Kurs auf dem Starter-Hosting (E151, E174); «Stand der Angaben» = Build-Stichtag auf allen Seiten (E154, E312). Methodik mit Prüfabruf und «Einsatz von KI» (E311, E314); keine Offenlegung der SFJ-Rolle (E299). Search Console eingerichtet (E160).

## 3. Aktueller Stand [GEPRÜFT, 30.11.2026]

| Bestand | Wert |
|---|---|
| Live (seit 30.11., E316, E317) | Paket `mediaskills_monatsbuild_20261130_v3.zip`, Stichtag 30.11.: 1'016 Angebote (CH 936, AT 76, LI 4), 15 Dateien in `website/` (Daten- und Suchdatei je Markt, `app-v44.js`, `styles-v24.css`), Bauprotokoll `paket29/out/release_20261130/` |
| Release-Bau | `paket29/scripts/release_monat.py <Stichtag> <Ziel>` (Bau, Optimierung, Seiten, Prüfsummen, ZIP; zwei Bauten bytegleich, E314) |
| Master | 3'823 Zeilen × 130 Spalten (CH 1'228, AT 124, LI 5, DE 111, US 2'355; HOLD 203), Protokoll 14'337 Zeilen; SHA-256 5d82d9a1… |
| Anbieter-Tabelle | 1'376 Anbieter (nach Lauf 044) |
| Kernliste | DE 117 Einträge: AUFGENOMMEN 41, PRUEFEN 63, NICHT_AUFGENOMMEN 13; Abdeckung 0 von 41; CH, AT, LI, FR, IT noch ohne Kernliste |
| DE im Master | 111 Zeilen bei 35 Anbietern, Stand R4/V112, nicht auf der Website; vor Übernahme Nachfolge- und Dublettenprüfung (E178) |
| Aktualisierung | Vollauf 24.11.: Linkquote 95,6 %; offen für den Vollauf Ende Dezember: 125 GEAENDERT, 116 WERT_FEHLT, 133 CHROME (E310); 21 + 9 Angebote auf nicht lesbaren Websites (E281, E306) |
| Letzter Commit | `claude/datenharmonisierung` nach P32 (siehe Bericht P32 §5 und Git-Log) |

Tests, die vor jedem Write laufen: `eingang_pruefen.py`, `scripts/test_paket24.py`, `scripts/test_nachtraege.py`, `paket30/tests/test_paket30.py`, `paket32/tests/test_paket32.py`, bei Bedarf `paket26/tests/test_paket26.py` (braucht jsdom über `NODE_PATH`). Release zusätzlich Stufe 1 (`paket28/tests/test_paket8_p28.js`), Anzeige und Suche (`paket29/tests/`), Unterseiten (`test_optimierung.js`).

## 4. Nächster Schritt

1. Owner füllt das Prüfblatt Kernliste DE aus: https://claude.ai/artifact/QJXXuoKV8cRYkeUjnFtPna (Spalte «Dein Entscheid»; fünf mögliche Dubletten markiert). Claude übernimmt die Entscheide als Folgelauf.
2. Nächster Teillauf Kernliste DE (BERICHT_PAKET32 §6): Volkshochschulen breit (Grossstädte, grenznah Lörrach, Weil am Rhein, Waldshut-Tiengen, Freiburg, Friedrichshafen, auch kleine), weitere DJV-Landesverbände, WPK, VDS, Rosa-Luxemburg- und Bosch-Stiftung, Landeszentralen, Hochschul-Zertifikate, private Foto-, Audio-, Sprech-, Lektoratsschulen.
3. Danach Angebote DE je Anbieter der Kernliste über `eingang/` (CH-Zugang nach E321) und Prüfung der 111 DE-Zeilen (E178); DE auf der Website braucht einen eigenen Entscheid vor dem ersten DE-Release (Build, Methodik «Schweiz, Österreich und Liechtenstein», Länderfilter).
4. Kernlisten FR, IT (und CH, AT, LI für Kriterium A).
5. Ende Dezember Monatsbuild mit neuem Vollauf.
Später: Seiten je Kurs, Sitemap mit Kursadressen, JSON-LD erst mit einem Hosting-Wechsel (E151, E157); Ladezeit der wachsenden Startseite prüfen (E174); «knapp über Budget» (E053), Dauer-Trefferklassen (E058), Merkliste (E059), Messung (E075), eigene 404-Seite (E099), Textschicht für Landessprachen (E244).

## 5. Offen für den Owner

1. Prüfblatt Kernliste DE (rund 30–40 Min.).
2. Projektregel 7 an E173 anpassen (kein Rollback mehr; Projektanweisungen).
3. Testfragenliste D mit 50 Anfragen für den Beta-Ausstieg (E258; Claude legt vor).
4. Test P27 (`paket27/tests/test_paket27.py`) an die Angebote aus Lauf 035 anpassen (bricht an OFFER-HEVS-006 ab; Testanpassung wie E199).
5. App-Befunde aus dem Monatsbuild (BERICHT_MONATSBUILD §1c, §1f): Preisübersicht bei null Treffern; Smart-Karte «Kursform: keine Angabe» statt nur «keine Angabe»; mit dem Monatsbuild Dezember vorlegen.
6. Status der Sitemap in der Search Console kontrollieren (seit 20.11.).

## 6. Offene fachliche Befunde (Warteschlange)

WDA-04 (Online-Kursform selten belegt), WDA-05 (AT-PROD-OFFER-208), W3, W8, CAD-005, Holds FAM04-C07, FAM05-C04, FAM14-C05 (E055), c79eb56 («exkl. MWST» in Smart-Ergebnissen); 15 Restfälle «keine Angabe» (E282); OFFER-ZB-005 Widerspruch im Fliesstext; Kursbeschreibungen in Originalsprache (später). Einzelheiten: Chronik §6, Bericht P31.
