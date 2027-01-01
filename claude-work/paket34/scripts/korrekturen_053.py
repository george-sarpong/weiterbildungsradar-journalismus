"""P34 Lauf 053: neue Termine bestehender AT-Angebote (Routine E262, Beleg der Anbieterseite wörtlich im Abruftext) und Abdeckung der Kernliste.
Aufruf (aus claude-work/): python3 -I paket34/scripts/korrekturen_053.py <abruf_*.jsonl …>
Schreibt eingang/053_20270101_korrekturen.csv und eingang/053_20270101_kernliste.csv"""
import csv, datetime as D, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]; TAG = "2027-01-01"; NE = "nicht erfasst"; T, L, ST = {}, {}, {}
for p in sorted(sys.argv[1:]):
    for l in open(p, encoding="utf-8"):
        x = json.loads(l); t = (x.get("volltext") or {}).get("text") if x.get("url") else None
        if t: T[x["url"]] = re.sub(r"\s+", " ", t.replace("\u00ad", "")).strip(); L[x["url"]] = re.search(r"(\d{6,})", pathlib.Path(p).name)[1]
rd = lambda p: list(csv.DictReader(open(R / p, encoding="utf-8-sig")))
M = {x["id"]: x for x in rd("paket3/out/master_3818_aktuell.csv")}
FJ = next(u for u in T if u.endswith("/alle-angebote/0/01.01.2027-01.01.2028")); W = "https://www.fjum-wien.at/workshops/"; OE = "https://oema.at/seminare/"
def o(b, **k):
    d = dict(amountType="EXACT", amount=b, minAmount=None, maxAmount=None, currency="EUR", tariffClass="REGULAR", tariffLabel=None, eligibilityType="NONE", eligibilityValue=None, billingBasis="TOTAL", billingCount=None, priceScope="FULL_OFFER",
             taxMode="UNSPECIFIED", taxRate=None, validFrom=None, validThrough=None, components=[]); d.update(k); return d
C = dict(tariffClass="CONDITIONAL")
def mehr(*q): return json.dumps([dict(startDate=a, endDate=b, label=l) for a, b, l in q], ensure_ascii=False)
ALT = " (Preis der letzten Durchführung 2026; für 2027 nicht gelesen)"
def reihe(q):   # Termine gleichen Jahres → Text und JSON
    f = lambda a, b: f"{a[8:]}.–{b[8:]}.{b[5:7]}.{b[:4]}" if a[:7] == b[:7] else f"{a[8:]}.{a[5:7]}.–{b[8:]}.{b[5:7]}.{b[:4]}"
    return f(*q[0]) + "; weitere Termine " + ", ".join(f(*x) for x in q[1:]), mehr(*[(a, b, f(a, b)) for a, b in q])
RF = reihe([("2027-02-26", "2027-02-27"), ("2027-04-23", "2027-04-24"), ("2027-05-28", "2027-05-29"), ("2027-08-27", "2027-08-28"), ("2027-09-24", "2027-09-25")])
OR = reihe([("2027-01-23", "2027-01-29"), ("2027-02-13", "2027-02-19"), ("2027-03-06", "2027-03-12"), ("2027-04-24", "2027-04-30"), ("2027-05-29", "2027-06-04"), ("2027-06-19", "2027-06-25")])
REGEL = "Anmeldung offen, keine Beschränkung auf Wohnsitz, Mitgliedschaft, Arbeitgeber oder Förderung genannt (E321, für AT E351)"
def LF(c):   # wie lieferform() in lauf_053.py
    if not c: d = dict(evidenceTier="UNKNOWN", structure="UNKNOWN", channels=[], variants=[], scheduleSummary="", temporalSummary="", sourceText="", materialisationStatus="NEEDS_DELIVERY_REVIEW")
    else: d = dict(evidenceTier="PROVISIONAL", structure="SINGLE_CHANNEL", channels=[c], variants=[dict(deliveryVariantId="A", attendanceChannels=[c], temporalMode="UNKNOWN", scheduleMode="UNKNOWN", instructionFormats=[])], scheduleSummary="UNKNOWN", temporalSummary="UNKNOWN", sourceText="", materialisationStatus="PROVISIONAL_LEGACY_DERIVED")
    return json.dumps(d, ensure_ascii=False)
# id → Quelle, Belegstelle, Felder
K = {
 "008": (FJ, "Florian Bauer 15.04.2027, 09:30 – 16:30 16.04.2027, 09:30 – 16:30 28.04.2027, 09:30 – 16:30 Online (Zoom)", dict(url=W + "interviewtraining-f%C3%BCr-journalistinnen-2027", termin_text="15., 16. und 28.04.2027, 09.30–16.30 Uhr", start_datum="2027-04-15", end_datum="2027-04-28", preis_text="+" + ALT)),
 "138": (FJ, "York Pijahn 05.05.2027, 09:30 – 17:00 Online (Zoom)", dict(url=W + "advanced-prompting-fuer-journalistinnen-3", termin_text="05.05.2027, 09.30–17.00 Uhr", start_datum="2027-05-05", end_datum="2027-05-05", preis_text="+" + ALT)),
 "212": (FJ, "Magdalena Kauz 13.04.2027, 09:30 – 17:00 14.04.2027, 09:30 – 17:00 fjum Seminarraum", dict(url=W + "auftritt-vor-der-kamera-2025-3-2-2", termin_text="13.–14.04.2027, 09.30–17.00 Uhr", start_datum="2027-04-13", end_datum="2027-04-14", preis_text=NE)),
 "215": (FJ, "LinkedIn für Journalist:innen: Wie Sie Ihre Expertise sichtbar machen Doris Steiner 03.06.2027, 09:30 – 16:30 fjum-Seminarraum", dict(url=W + "linkedin-aus-der-anderen-perspektive-wie-journalistinnen-ihre-sichtbarkeit-strategisch-nutzen-2", titel="LinkedIn für Journalist:innen: Wie Sie Ihre Expertise sichtbar machen", termin_text="03.06.2027, 09.30–16.30 Uhr", start_datum="2027-06-03", end_datum="2027-06-03", preis_text=NE)),
 "218": (FJ, "Peter Berger 19.05.2027, 09:30 – 16:30 20.05.2027, 09:30 – 16:30 fjum Seminarraum", dict(url=W + "seo-2027", termin_text="19.–20.05.2027, 09.30–16.30 Uhr", start_datum="2027-05-19", end_datum="2027-05-20", preis_text=NE)),
 "222": (FJ, "Erzählformen für mehr Reichweite Simon Pycha 16.02.2027, 09:30 – 13:00 Online (Zoom)", dict(url=W + "kurzvideos-auf-social-media-optimieren-5-2", titel="Storytelling auf Social Media: Erzählformen für mehr Reichweite", termin_text="16.02.2027, 09.30–13.00 Uhr", start_datum="2027-02-16", end_datum="2027-02-16", preis_text="+" + ALT)),
 "015": ("https://www.commit.at/veranstaltungen/details/deine-sendung-als-erfolgreicher-podcast-1", ["Online-Workshop am 20. Jänner 2027", "Teilnahmegebühr für Nicht-Mitglieder: € 44,- (inkl. 10% Ust)"], dict(url="https://www.commit.at/veranstaltungen/details/deine-sendung-als-erfolgreicher-podcast-1", termin_text="20.01.2027", start_datum="2027-01-20", end_datum="2027-01-20",
    preis_text="EUR 44 inkl. 10% USt.; kostenlos für Mitarbeitende von Freien Radios und Community-TVs", preis_kategorie="MEHRERE_TARIFE", preis_optionen=[o(44.0, taxMode="INCLUDED", taxRate=10), o(0.0, amountType="FREE", currency=None, tariffLabel="Sendungsmacher:innen und Mitarbeitende von Freien Radios und Community-TVs", eligibilityType="UNKNOWN", **C)])),
 "049": ("https://o94.at/de/workshops/grundkurs", ["Termine Jänner ENGLISCH 23.01.27 10:00–18:00 Module 1/4", "Je nach Preiskategorie zwischen €11 und €222", "zwei Tage in Präsenz/Radio und zwei Tage online/Zoom", "Juni 19.06.27 10:00–18:00 Module 1/4"], dict(url="https://o94.at/de/workshops/grundkurs", termin_text=OR[0].replace("23.–29.01.2027", "23.–29.01.2027 (auf Englisch)"), start_datum="2027-01-23", end_datum="2027-01-29", durchfuehrungen=OR[1],
    dauer="4 Tage (22 Stunden)", format="HYBRID", lieferform_json=LF(None), ort_text="Wien, online", preis_text="EUR 11–222 je nach Preiskategorie", preis_kategorie="MEHRERE_TARIFE", preis_optionen=[o(None, amountType="RANGE", minAmount=11.0, maxAmount=222.0, tariffLabel="Je nach Preiskategorie")])),
 "275": ("https://www.bfi.wien/kurs/2766/KB000923/fotografie-und-videografie-fuer-social-media", "BFI", dict(zugang_text="Öffentlich ausgeschrieben, Anmeldung beim Anbieter; keine Beschränkung auf der Kursseite gefunden.", ch_zugang="JA", ch_zugang_regel=REGEL, lieferform_json=LF("IN_PERSON"), dauer="14 Unterrichtseinheiten", format="PRÄSENZ", preis_text="EUR 460", preis_kategorie="BIS_500", preis_optionen=[o(460.0)])),
 "084": ("https://www.bfi.wien/kurs/2740/KB002033/podcast-und-radio-geschichten-hoerbar-machen", "Kurstermin wählen 10.06.2027 bis 11.06.2027", dict(url="https://www.bfi.wien/kurs/2740/KB002033/podcast-und-radio-geschichten-hoerbar-machen", termin_text="10.–11.06.2027", start_datum="2027-06-10", end_datum="2027-06-11")),
 "028": ("https://www.apa-campus.at/de/c/workshops", "Moderation und Interviews professionell führen Andreas Maurer Wien, 06.04.2027 680,00 €", dict(url="https://www.apa-campus.at/de/e/moderation-und-interviews-professionell-f%C3%BChren-672", titel="Moderation und Interviews professionell führen", termin_text="06.04.2027", start_datum="2027-04-06", end_datum="2027-04-06")),
 "051": ("https://radiofabrik.at/workshops/radio-basics/basisworkshop/", ["Fr 26. & Sa 27. Februar 2027 Fr 23. & Sa 24. April 2027 Fr 28. & Sa 29. Mai 2027 Fr 27. & Sa 28. August 2027 Fr 24. & Sa 25. September 2027", "immer Fr von 15-20 Uhr & Sa von 10-18 Uhr", "Workshopbeitrag € 50 für Mitglieder € 70 für Nichtmitglieder"], dict(url="https://radiofabrik.at/workshops/radio-basics/basisworkshop/", termin_text=RF[0] + "; freitags 15–20 Uhr, samstags 10–18 Uhr", start_datum="2027-02-26", end_datum="2027-02-27", durchfuehrungen=RF[1], dauer="2 Tage",
    preis_text="EUR 70; Mitglieder EUR 50", preis_kategorie="MEHRERE_TARIFE", preis_optionen=[o(70.0), o(50.0, tariffLabel="Mitglieder", eligibilityType="MEMBERSHIP", **C)])),
 "036": (OE + "lehrgang-ki-kompakt/", "Datum: 20.4.-16.6.2027 Ort: Online", dict(termin_text="20.04.–16.06.2027, 5 Module", start_datum="2027-04-20", end_datum="2027-06-16", dauer="5 Module", preis_text="+" + ALT)),
 "135": (OE + "bildgenerierung-videoproduktion-und-ki/", "Datum 3. und 4.6.2027 Uhrzeit Jeweils 9-16 Uhr (inkl. Mittagspause) Ort Online", dict(termin_text="03. und 04.06.2027, jeweils 09.00–16.00 Uhr", start_datum="2027-06-03", end_datum="2027-06-04")),
 "204": (OE + "effizient-schreiben_1/", "Datum 29.-30.4.2027 Uhrzeit Jeweils 9-13 Uhr (gesamt: 8 UE) Ort Online Anmeldeschluss 8.4.2027 Teilnahmegebühr 199 €, Begünstigte 159 €", dict(url=OE + "effizient-schreiben_1/", termin_text="29.–30.04.2027, jeweils 09.00–13.00 Uhr", start_datum="2027-04-29", end_datum="2027-04-30", dauer="2 Halbtage (8 UE)",
    preis_text="EUR 199; Begünstigte EUR 159, inkl. 10% MwSt.", preis_kategorie="MEHRERE_TARIFE", preis_optionen=[o(199.0, taxMode="INCLUDED", taxRate=10), o(159.0, tariffLabel="Begünstigte", eligibilityType="UNKNOWN", taxMode="INCLUDED", taxRate=10, **C)])),
}
aus = []
for i, (u, bel, f) in K.items():
    r = M["AT-PROD-OFFER-" + i]; q = []
    if bel == "BFI":
        v, z = next((v, m[0]) for v, t in T.items() if "bfi.wien" in v for m in [re.search(r"Fotografie und Videografie für Social Media Präsenz[\w -]{0,20}? Nächster Starttermin 22\.04\.2027 Unterrichtseinheiten 14 Unterrichtseinheiten Preis € 460,-", t)] if m); u, bel = v, z
    for b in [bel] if isinstance(bel, str) else bel: assert b in T[u], (i, b); q.append(f"«{b}»")
    s = r["start_datum"] if "start_datum" not in f else f["start_datum"]; d0 = D.date.fromisoformat(TAG)
    f = {**f, "geprueft_am": TAG, "pruefen_ab": max(d0 + D.timedelta(1), min(d0 + D.timedelta(180), D.date.fromisoformat(s) - D.timedelta(21))).isoformat()}
    for k, v in f.items():
        if isinstance(v, list): v = json.dumps(v, ensure_ascii=False)
        if v.startswith("+"): v = r[k] + v[1:]
        if v == r[k]: continue
        url = k == "url"
        aus.append([r["id"], k, r[k], v, "", *(("REGEL_E351", "E351") if k.startswith("ch_zugang") else ("ANBIETERSEITE_P34", "E262")), f"{u} (Runner-Abruf {TAG}, Lauf {L[u]}): " + " / ".join(q), "OK" if url else "", TAG if url else "", "P34 AT Lauf 053"])
with open(R / "eingang/053_20270101_korrekturen.csv", "w", encoding="utf-8", newline="") as g:
    w = csv.writer(g, lineterminator="\n"); w.writerow("id,feld,alt,neu,alt_anzeige,herkunft,register_id,quelle,url_status,url_geprueft_am,ursprung".split(",")); w.writerows(aus)
# Abdeckung: E = ERFASST, K = KEIN_PASSENDES_ANGEBOT; Übersicht (Adresse im Abruf), Begründung
AB = {
 "0011": ("E", "https://oema.at/angebot/seminare-workshops/", ""), "0002": ("E", FJ, ""), "0009": ("E", "https://www.apa-campus.at/de/c/workshops", "Seite 1 von 2, nach Datum sortiert; Seite 2 nur Kurse ohne Termin"), "0003": ("E", "https://www.commit.at/veranstaltungen", ""), "0023": ("E", "https://academy.dossier.at/kurse/", ""), "0021": ("E", "https://www.journalismusakademie.at/", ""),
 "0027": ("E", "https://renner-institut.at/seminare/medienakademie-2027", ""), "0006": ("E", "https://www.fh-joanneum.at/weiterbildung/", ""), "1441": ("E", "journalismusakademie.com/journalismusakademie", ""), "1443": ("E", "https://www.wifi-ooe.at/", "Kurse über die Sitemap des Anbieters gefunden"), "0013": ("E", "https://www.noe.wifi.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "1444": ("E", "https://www.tirol.wifi.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"),
 "1446": ("E", "https://www.stmk.wifi.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "0016": ("E", "https://www.wifiwien.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "1447": ("E", "https://www.bgld.wifi.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "1448": ("E", "https://www.wifisalzburg.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "1449": ("E", "https://www.wifikaernten.at/", "Kategorien Medien, Grafik, Foto, Video, Web, Kommunikation"), "1452": ("E", "https://www.volkshochschule.at/kurse/kunst-kreatives/foto-video", ""),
 "1453": ("E", "https://www.vhs-tirol.at/", "Kategorien Medien, Grafik, Foto, Video, Web"), "1454": ("E", "https://www.bfi.tirol/", "Kategorien Medien, Grafik, Foto, Video, Web"), "0017": ("E", "https://www.bfi.wien/", "Kategorien Medien, Grafik, Foto, Video, Web"), "1455": ("E", "https://www.fotoschule.wien/", ""), "1456": ("E", "https://www.grazerfotoworkshops.at/portfolio_entries/fotoworkshops/", ""), "1457": ("E", "https://academy.goldegg-training.com/", ""), "1458": ("E", "https://www.etc.at/trainings/grafik/", ""), "0012": ("E", "https://www.likakademie.com/", ""), "1462": ("E", "https://www.atelier04.at/", ""), "1464": ("E", "https://www.tectrain.at/kurskatalog", ""),
 "0008": ("E", "https://radiofabrik.at/workshops/", ""), "1473": ("E", "https://www.freirad.at/ausbildung/termine/", ""), "1476": ("E", "https://fs1.tv/workshops/", ""), "0032": ("E", "https://www.fro.at/workshops/", ""), "1479": ("E", "https://ausbildung.helsinki.at/", ""), "0014": ("E", "https://o94.at/de/workshops", ""), "0026": ("E", "https://www.ffi.at/veranstaltungen/", ""), "0015": ("E", "https://donauakademie.at/kurse/", ""), "0031": ("E", "https://datum.at/talente/", ""), "1467": ("E", "https://taobauer.at/kurstermine/", ""),
 "1459": ("K", "https://ninaschachinger.at/tiktok-reels-workshop/", "nur Workshops auf Anfrage, kein Termin, keine öffentliche Buchung"), "1460": ("K", "https://skyline.at/de/workshops", "nur Gruppen ab 4 Personen, kein Termin"), "1461": ("K", "https://www.newsonvideo.at/training/", "nur Trainings auf Anfrage, kein Termin"),
 "1463": ("K", "https://textariat.at/kurse/", "literarisches Schreiben bzw. ausgebucht"), "1465": ("K", "https://www.dasamt.at/termine/", "Terminliste endet 2023"), "1466": ("K", "https://www.photoadventure.at/programm/", "Programm 2026 vorbei, Messe 2027 im November noch ohne Programm"), "1469": ("K", "https://www.podcastsalzburg.com/workshops/", "nur auf Anfrage, kein Termin"),
 "1470": ("K", "https://connybischofberger.com/", "kein Kurs mit Termin"), "1471": ("K", "https://www.alexander-mueller.at/fotokurse/", "keine künftigen Termine zu passenden Kursen"), "1472": ("K", "https://www.zeitungsmacher.org/seminar-angebot", "massgeschneiderte Seminare auf Anfrage, kein öffentlicher Termin"), "1474": ("K", "https://www.freequenns.at/schulungen/", "Schulungen nach Absprache für eigene Sendungsmacher:innen, kein Termin"),
 "1475": ("K", "https://freiesradio.at/Radiogrundkurs/", "nur Herbsttermine 2026, nächster Kurs nicht ausgeschrieben"), "1477": ("K", "https://radiob138.at/info/medienbildung/workshops", "kein Termin"), "1480": ("K", "https://freischreiber.at/", "Reihe läuft über andere Anbieter, kein eigener Termin"), "1492": ("K", "https://www.ndu.ac.at/studium/universitaetslehrgaenge", "nur Werbetext und Design, nicht im Umfang"),
}
KL = {x["anbieter_id"]: x for x in rd("paket3/out/kernliste_aktuell.csv") if x["markt"] == "AT"}; kl = []; ID = {}
for p in sorted(sys.argv[1:]):
    for l in open(p, encoding="utf-8"):
        x = json.loads(l)
        for a in x.get("ids") or []: ID.setdefault(a, []).append(x.get("url"))
for a, (c, u, g) in AB.items():
    i = "ANB-" + a; k = KL[i]; assert k["abdeckung"] == "OFFEN", i
    s = [u] if u in T else sorted([v for v in ID.get(i, []) if v in T and re.search(u, v)], key=len) or sys.exit(f"{i}: keine Seite {u}"); v = s[0]
    n = len([w for w in set(ID.get(i, [])) if w in T]); w = {"E": "ERFASST", "K": "KEIN_PASSENDES_ANGEBOT"}[c]
    qu = f"{v} (Runner-Abruf {TAG}, Lauf {L[v]}): " + ("Kursübersicht gelesen und mit dem Katalog abgeglichen" if c == "E" else "kein passendes buchbares Angebot") + (f"; {g}" if g else "") + f"; {n} Seiten des Anbieters gelesen"
    kl += [["AT", i, "abdeckung", "OFFEN", w, "ANBIETERSEITE_P34", "E355", qu, "P34 AT Lauf 053"], ["AT", i, "abdeckung_am", "", TAG, "ANBIETERSEITE_P34", "E355", qu, "P34 AT Lauf 053"]]
    if k["kursuebersicht"] == NE: kl.append(["AT", i, "kursuebersicht", NE, v, "ANBIETERSEITE_P34", "E355", qu, "P34 AT Lauf 053"])
with open(R / "eingang/053_20270101_kernliste.csv", "w", encoding="utf-8", newline="") as g:
    w = csv.writer(g, lineterminator="\n"); w.writerow("markt,anbieter_id,feld,alt,neu,herkunft,register_id,quelle,ursprung".split(",")); w.writerows(kl)
print(len(aus), "Korrekturzeilen zu", len(K), "Angeboten;", len(AB), "Anbieter mit Abdeckung;", "offen:", ", ".join(x for x in KL if KL[x]["status"] == "AUFGENOMMEN" and KL[x]["abdeckung"] == "OFFEN" and x[4:] not in AB))
for a in kl:
    if a[2] == "kursuebersicht": print(a[1], a[4])
