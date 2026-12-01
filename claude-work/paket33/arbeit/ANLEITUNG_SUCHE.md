# P33 Anleitung für Such-Agenten (Kernliste Deutschland erweitern, Lauf 046/047)

Grundlage: SPEZIFIKATION_PAKET33 Fassung 5.2 (Owner-Freigabe E336). Ziel: **Anbieter** finden (nicht Kurse), bei denen eine Medienschaffende aus der Schweiz eine journalistisch nützliche **Weiterbildung** buchen kann. Die Kernliste zählt Anbieter.

## Regeln (kurz)
- **Weiterbildung (E331):** jeder Master (auch Vollzeit, konsekutiv), CAS/DAS/MAS, Hochschulzertifikat, MBA, EMBA, PhD, Seminare, Kurse, Workshops, Lehrgänge, Kammerfortbildungen (Medienfachwirt …), ZFU-Fernlehrgänge, Fellowships für Berufstätige. **Ausbildung (OUT):** Bachelor (auch berufsbegleitend), Volontariat, Journalistenschule als Grundausbildung, Umschulung auf einen Berufsabschluss, studienbegleitende Programme.
- **Fachgebiet (E332):** Medien- und Journalismusbezug nötig: Journalismus, Journalistik, Medienmanagement, Innovation/Leadership in den Medien, Produktentwicklung in den Medien, Innovations- und Creator-Programme, Förder-/Innovationsprogramme **mit Lernanteil** (Fellowship mit Curriculum, Bootcamp, Workshops, Coaching), Medienproduktion; Medienpraxis bei allgemeinen Anbietern (InDesign, Social Media, Lektorat, Texten, Foto, Audio, Video, Sprechen). **OUT:** reine PR, Unternehmenskommunikation, Marketing; reine Geld-/Projektförderung. Kombiniert Journalismus + Kommunikation: aufnehmen, wenn Journalismus eigener Teil/Vertiefung ist. Medien-/Kommunikationswissenschaft ohne Praxisteil → hinweis «PRUEFEN».
- **Zugang (E333):** Kein Zugang bei Beschränkung auf deutsche Staatsangehörigkeit, Wohnsitz/Arbeitsort Deutschland, Mitarbeit bei deutschen Medien, für Schweizer geschlossene Mitgliedschaft (auch Gründungs-/Sitzpflicht in einem Bundesland). Kein Hindernis: Ort in Deutschland, Mitgliedertarif, Förderung nur für Deutsche bei zugelassenen Selbstzahlenden. Gefundene Beschränkung immer zitieren.
- Anbieter in Deutschland (Sitz DE). Eine Marke mehrerer Länder: eigene Gesellschaft = eigener Anbieter.
- Belege nur aus Seiten, die du wirklich gelesen hast. Nichts erfinden. Unbekanntes leer lassen.

## Werkzeuge und Grenzen
- WebSearch (mode standard; extended nur für schwer findbare Fälle), WebFetch für einzelne Seiten. **Nicht:** Firecrawl (kostenpflichtig), Bright Data, ChatGPT. Kein git, keine Änderungen ausserhalb deines Ausgabeordners.
- Höchstens **40 Suchanfragen** (WebSearch + WebFetch zusammen) je Agent. **Sättigung:** aufhören nach 20 geprüften Treffern in Folge ohne neuen Anbieter.

## Ausgabe (Pflicht)
1. `paket33/arbeit/funde_<WEG>.csv` (UTF-8, Komma, Kopf genau so):
   `name,adresse,fundweg,quelle_url,zitat,kategorie,hinweis`
   - `name`: Anbietername wie auf der Seite; `adresse`: Startseite oder Weiterbildungs-/Kursübersicht des Anbieters (eine URL); `fundweg`: dein Weg (z. B. W1-V3); `quelle_url`: Seite, auf der du den Fund gemacht hast; `zitat`: wörtlich aus `quelle_url` oder `adresse`, ≤ 200 Zeichen, belegt Weiterbildung/Medienbezug; `kategorie`: einer von JOURNALISTENSCHULE, MEDIENAKADEMIE, VERBAND, STIFTUNG, BILDUNGSWERK, HOCHSCHULE, FERNSCHULE, VOLKSHOCHSCHULE, PRIVAT, TRAINER, MEDIENHAUS, KAMMER; `hinweis`: kurz (z. B. «nur Bachelor», «Zugang nur DE-Wohnsitz: <Zitat>», «PRUEFEN: …», Abschlussart Master/MBA/Zertifikat/Fellowship/Kammer/ZFU).
   - Auch Treffer aufnehmen, die vermutlich OUT sind (mit Hinweis), damit die Prüfung den Grund belegen kann. Eine Zeile je Anbieter.
2. `paket33/arbeit/abfragen_<WEG>.csv` mit Kopf `datum,werkzeug,abfrage,treffer_gesamt,neue_anbieter` – jede Suchanfrage und jeder Verzeichnisaufruf eine Zeile (Datum 2026-12-01).
3. Rückmeldung an den Auftraggeber **nur**: Anzahl Zeilen in funde, Anzahl Abfragen, Sättigung erreicht ja/nein, Pfade, und höchstens 3 Sätze zu Hindernissen. Keine Listen im Rückgabetext.
