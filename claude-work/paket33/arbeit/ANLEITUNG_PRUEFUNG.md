# P33 Anleitung für Prüf-Agenten (fünf Fragen je Kandidat)

Grundlage: SPEZIFIKATION_PAKET33 Fassung 5.2 §2 und §4; Regeln wie in `ANLEITUNG_SUCHE.md` (E331 Weiterbildung, E332 Fachgebiet, E333 Zugang).
Eingabe: ein Stapel `stapel_NN.jsonl` ausserhalb des Repos (Pfad im Auftrag). Jede Zeile = ein Kandidat mit `kid`, `name`, `hinweise` und `seiten` (Liste: `url`, `http`, `text`, `titel`). **Nur diese Seitentexte sind Belege.** Kein Webzugriff, ausser eine Seite fehlt ganz (http ≠ 200 oder leerer Text): dann höchstens 2 WebFetch je Kandidat und in `beleg_url` die gelesene Adresse; das Zitat muss dann wörtlich von dieser Seite stammen und `quelle` = WEBFETCH.

## Fünf Fragen
1. **Bestand**: Besteht der Anbieter, und ist die Seite seine eigene? (JA/NEIN/UNKLAR)
2. **Weiterbildung** (E331): Gibt es mindestens ein Weiterbildungsangebot (Master auch Vollzeit, MBA, Zertifikat, CAS/DAS/MAS, Seminar, Kurs, Workshop, Lehrgang, Kammerfortbildung, Fellowship für Berufstätige) mit Termin oder Ausschreibung **2025–2027**? (JA / NUR_AUSBILDUNG / NUR_INTERN / NEIN / UNKLAR). Zitat = Titel und Jahr/Termin.
3. **Scope** (E332): Medien-/Journalismusbezug? (JA / OUT_PR_MARKETING / OUT_ANDERES / PRUEFEN_WISSENSCHAFT). Zitat.
4. **Zugang** (E333): (OFFEN / NICHT_GENANNT / BESCHRAENKT_TEILWEISE / BESCHRAENKT_ALLE). Bei Beschränkung wörtliches Zitat; BESCHRAENKT_ALLE nur, wenn Teilnahmebedingungen, Programmordnung oder **jedes** gelistete Programm die Beschränkung nennen.
5. **Typ/Sitz/Kursübersicht**: Typ (JOURNALISTENSCHULE, MEDIENAKADEMIE, VERBAND, STIFTUNG, BILDUNGSWERK, HOCHSCHULE, FERNSCHULE, VOLKSHOCHSCHULE, PRIVAT, TRAINER, MEDIENHAUS, KAMMER), Bezug (MEDIENSPEZIFISCH / ALLGEMEIN; KAMMER immer ALLGEMEIN), Sitzland laut Impressum (DE oder anders, mit Zitat) oder «nicht erfasst», beste Adresse der Kursübersicht.

## Ausgabe
`paket33/arbeit/pruefung_NN.csv`, Kopf genau:
`kid,bestand,weiterbildung,zitat_weiterbildung,scope,zitat_scope,zugang,zitat_zugang,typ,bezug,sitzland,zitat_sitz,kursuebersicht,beleg_url,quelle,frage_owner,bemerkung`
- Jedes Zitat **wörtlich** aus dem Seitentext (Gross/klein, Satzzeichen), ≤ 200 Zeichen, sonst leer lassen. `beleg_url` = URL der Seite, aus der die Zitate stammen (bei mehreren: die der Weiterbildung; weitere in `bemerkung` als «Zugang: <url>»). `quelle` = RUNNER oder WEBFETCH.
- `frage_owner` nur, wenn eine Owner-Entscheidung nötig ist (ein Satz, als Frage).
- Eine Zeile je `kid`, alle Kandidaten des Stapels. Rückmeldung nur: Anzahl Zeilen, Pfad, Anzahl je weiterbildung-Wert.
