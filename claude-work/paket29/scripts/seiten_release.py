"""Monatsbuild 30.11.2026 (E311, E312): Unterseiten im Release nachführen, nach optimiere_release.py.
1. Fusszeile der vier Unterseiten: «Datenstand: 30. September 2026» → «Stand der Angaben: TT.MM.JJJJ» = Build-Stichtag
   aus BAUPROTOKOLL.json (wie die Startseite, E154, E312).
2. methodik.html: Satz zum Prüfabruf am Schluss von «Aktualisierung und abgelaufene Angebote» und neuer Abschnitt
   «Einsatz von KI» direkt danach (Wortlaut vom Owner freigegeben, E311, E188; Satz zur Dokumentation präzisiert, E314).
   Satz zum CH-Zugang nach E351/E353 (offene Anmeldung bei Kursen im Ausland und online).
3. sitemap.xml: lastmod der Methodik = Build-Stichtag.
4. SHA256SUMS.txt neben website/ neu; Nachweis SEITEN.json (Dateien vorher/nachher mit SHA-256).
Bricht ab, ohne etwas zu ändern, wenn eine Fundstelle nicht genau einmal vorkommt.
Aufruf (aus claude-work/): python3 -I paket29/scripts/seiten_release.py <release-ordner nach optimiere_release.py>"""
import datetime, hashlib, json, pathlib, sys

sys.dont_write_bytecode = True
SEITEN = ("404.html", "datenschutz.html", "impressum.html", "methodik.html")
FUSS_ALT = '<p class="footer-meta">Datenstand: 30. September 2026 · '
FUSS_NEU = '<p class="footer-meta">Stand der Angaben: {d} · '
PRUEF_ANKER = ("<p>Preise, Termine, Bewerbungsfristen und freie Plätze können sich nach der Prüfung ändern. "
               "Deshalb ist die offizielle Angebotsseite vor einer Anmeldung nochmals zu kontrollieren.</p>\n")
PRUEF_SATZ = ("        <p>Einmal im Monat ruft ein Prüfprogramm die Kursseiten aller sichtbaren Angebote ab und vergleicht "
              "Titel, Termin und Preis mit dem Katalog. Es hält die robots.txt der Anbieter ein, fragt jede Website "
              "höchstens alle zwei Sekunden an und meldet sich als «mediaskills-pruefung». Das Programm ändert nichts "
              "am Katalog; Abweichungen prüfen wir, bevor wir sie übernehmen.</p>\n")
KI_ANKER = '      <section class="content-section" aria-labelledby="klassifikation">\n'
KI_ABSCHNITT = ('      <section class="content-section" aria-labelledby="ki">\n'
                '        <h2 id="ki">Einsatz von KI</h2>\n'
                "        <p>Recherche, Datenpflege und Programmierung erledigt zu grossen Teilen ein KI-System (Claude von "
                "Anthropic); eine zweite KI (ChatGPT von OpenAI) prüft ausgewählte Schritte gegen. Zu jedem Eintrag sind "
                "Kurslink und Prüfdatum festgehalten, zu jeder Angabe ihre Herkunft. Über Aufnahme, Zweifelsfälle und "
                "Veröffentlichung entscheidet der Betreiber.</p>\n"
                "      </section>\n\n")
CH_ALT = "«CH-Zugang: ja» steht, wenn ein Durchführungsort in der Schweiz genannt ist."
CH_NEU = ("«CH-Zugang: ja» steht, wenn ein Durchführungsort in der Schweiz genannt ist oder wenn die Anmeldung zu einem Kurs "
          "im Ausland oder online offen ist und der Anbieter keine Beschränkung nennt, etwa auf Wohnsitz oder Mitgliedschaft.")
SITEMAP_ALT = "<loc>https://mediaskills.ch/methodik.html</loc><lastmod>"


def sha(b): return hashlib.sha256(b).hexdigest()


def einmal(t, a, name):
    if t.count(a) != 1: sys.exit(f"ABBRUCH: Fundstelle in {name} {t.count(a)}-mal statt einmal: {a[:60]!r}")


def main():
    rel = pathlib.Path(sys.argv[1]).resolve(); web = rel / "website"
    st = datetime.date.fromisoformat(json.loads((rel / "BAUPROTOKOLL.json").read_text(encoding="utf-8"))["stichtag"])
    d = st.strftime("%d.%m.%Y"); neu = {}
    for s in SEITEN:
        t = (web / s).read_text(encoding="utf-8"); einmal(t, FUSS_ALT, s); t = t.replace(FUSS_ALT, FUSS_NEU.format(d=d))
        if s == "methodik.html":
            for a in (PRUEF_ANKER, KI_ANKER, CH_ALT): einmal(t, a, s)
            t = t.replace(PRUEF_ANKER, PRUEF_ANKER + PRUEF_SATZ).replace(KI_ANKER, KI_ABSCHNITT + KI_ANKER).replace(CH_ALT, CH_NEU)
        neu[s] = t
    sm = (web / "sitemap.xml").read_text(encoding="utf-8"); einmal(sm, SITEMAP_ALT, "sitemap.xml")
    i = sm.index(SITEMAP_ALT) + len(SITEMAP_ALT); alt_lm = sm[i:i + 10]; datetime.date.fromisoformat(alt_lm)
    neu["sitemap.xml"] = sm[:i] + st.isoformat() + sm[i + 10:]
    vorher = {f: sha((web / f).read_bytes()) for f in neu}
    for f, t in neu.items(): (web / f).write_text(t, encoding="utf-8", newline="")
    summen = "".join(f"{sha(p.read_bytes())}  website/{p.name}\n" for p in sorted(web.iterdir()) if p.is_file())
    (rel / "SHA256SUMS.txt").write_text(summen, encoding="utf-8", newline="")
    (rel / "SEITEN.json").write_text(json.dumps({"auftrag": ["E311", "E312", "E314", "E353"], "stichtag": st.isoformat(), "fusszeile": f"Stand der Angaben: {d}",
        "sitemap_methodik_lastmod": [alt_lm, st.isoformat()], "vorher": vorher,
        "nachher": {f: sha((web / f).read_bytes()) for f in neu}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"OK Seiten nachgeführt: Fusszeile «Stand der Angaben: {d}» in {len(SEITEN)} Seiten, Methodik +2 Absätze und Satz CH-Zugang, sitemap {alt_lm} → {st}")


if __name__ == "__main__":
    main()
