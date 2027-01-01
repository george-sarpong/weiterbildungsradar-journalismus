"""P34 Lauf 054: Owner-Antworten vom 01.01.2027 (E356–E358): 6 archivierte AT-Kurse mit neuem Termin zurück, 5 neue Angebote, Abdeckung Krems und PLUS.
Belegstellen werden wörtlich im Seitentext geprüft. Aufruf (aus claude-work/): python3 -I paket34/scripts/lauf_054.py <abruf_*.jsonl …>  schreibt eingang/054_20270101_*.csv"""
import csv, datetime as D, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]; TAG = "2027-01-01"; NE = "nicht erfasst"; T, L = {}, {}
for p in sorted(sys.argv[1:]):
    for l in open(p, encoding="utf-8"):
        x = json.loads(l); t = (x.get("volltext") or {}).get("text") if x.get("url") else None
        if t: T[x["url"]] = re.sub(r"\s+", " ", t.replace("\u00ad", "")).strip(); L[x["url"]] = re.search(r"(\d{6,})", pathlib.Path(p).name)[1]
M = {x["id"]: x for x in csv.DictReader(open(R / "paket3/out/master_3818_aktuell.csv", encoding="utf-8-sig"))}
OE = "https://oema.at/seminare/"; REGEL = "Anmeldung offen, keine Beschränkung auf Wohnsitz, Mitgliedschaft, Arbeitgeber oder Förderung genannt (E321, für AT E351)"
def o(b, **k):
    d = dict(amountType="EXACT", amount=b, minAmount=None, maxAmount=None, currency="EUR", tariffClass="REGULAR", tariffLabel=None, eligibilityType="NONE", eligibilityValue=None, billingBasis="TOTAL", billingCount=None, priceScope="FULL_OFFER", taxMode="UNSPECIFIED", taxRate=None, validFrom=None, validThrough=None, components=[])
    d.update(k); return d
def zwei(a, b, lab="Begünstigte"):
    s = dict(taxMode="INCLUDED", taxRate=10)
    return dict(preis_text=f"EUR {a}; {lab} EUR {b}, inkl. 10% MwSt.", preis_kategorie="MEHRERE_TARIFE", preis_optionen=json.dumps([o(float(a), **s), o(float(b), tariffClass="CONDITIONAL", tariffLabel=lab, eligibilityType="UNKNOWN", **s)], ensure_ascii=False))
PRAES = json.dumps(dict(evidenceTier="PROVISIONAL", structure="SINGLE_CHANNEL", channels=["IN_PERSON"], variants=[dict(deliveryVariantId="A", attendanceChannels=["IN_PERSON"], temporalMode="UNKNOWN", scheduleMode="UNKNOWN", instructionFormats=[])], scheduleSummary="UNKNOWN", temporalSummary="UNKNOWN", sourceText="", materialisationStatus="PROVISIONAL_LEGACY_DERIVED"))
TAGE = lambda d: dict(start_datum=d, end_datum=d)
def pruefen(s): d = D.date.fromisoformat(TAG); return max(d + D.timedelta(1), min([d + D.timedelta(180)] + ([D.date.fromisoformat(s) - D.timedelta(21)] if s != NE else []))).isoformat()
def zitat(u, b):
    for q in b: assert q in T[u], (u, q)
    return f"{u} (Runner-Abruf {TAG}, Lauf {L[u]}): " + " / ".join(f"«{q}»" for q in b)
A = "auf-den-ton-kommt-es-an-wie-sie-ihre-stimme-besser-nutzen/"
ZUR = {   # id → Adresse, Belege, Felder
 "134": (OE + "social-media-ki-2/", ["Datum 24.5.2027 Uhrzeit 9-16 Uhr (inkl. Mittagspause) Ort Online", "390 € (für Journalistinnen und Journalisten) bzw. 490 €"], dict(url=OE + "social-media-ki-2/", termin_text="24.05.2027, 09.00–16.00 Uhr", **TAGE("2027-05-24"))),
 "186": (OE + "tiktok-erfolgreich-nutzen/", ["Datum 19.3.2027 Uhrzeit 10-16 Uhr Ort Online (Zoom)", "Teilnahmegebühr 249 €, Begünstigte 199 €"], dict(termin_text="19.03.2027, 10.00–16.00 Uhr", **TAGE("2027-03-19"))),
 "191": (OE + "journalistisches-schreiben-kompakt/", ["Datum 29.11.2027 Uhrzeit 9.30 Uhr bis 17.00 Uhr Ort Österreichische Medienakademie (Schottenring 12, 1010 Wien)", "Teilnahmegebühr 279 €, Begünstigte und JournalistInnen 229 €"],
    dict(termin_text="29.11.2027, 09.30–17.00 Uhr", **TAGE("2027-11-29"), format="PRÄSENZ", lieferform_json=PRAES, ort_text="Wien", durchfuehrungsort_land="AT", durchfuehrungsort_sicherheit="ORT_GENANNT", **zwei(279, 229, "Begünstigte und Journalist:innen"))),
 "198": (OE + A, ["Datum 29.4.2027 Uhrzeit 9.00 - 16.30 Uhr Ort Österreichische Medienakademie (Schottenring 12, 1010 Wien)", "Teilnahmegebühr 349 €, Begünstigte 299€"],
    dict(termin_text="29.04.2027 · Wien, 09.00–16.30 Uhr; weiterer Termin 13.10.2027 · Linz, 09.30–17.30 Uhr", **TAGE("2027-04-29"), durchfuehrungen=json.dumps([dict(startDate="2027-04-29", endDate="2027-04-29", label="29.04.2027 · Wien"), dict(startDate="2027-10-13", endDate="2027-10-13", label="13.10.2027 · Linz")], ensure_ascii=False),
         format="PRÄSENZ", lieferform_json=PRAES, ort_text="Wien, Linz", durchfuehrungsort_land="AT", durchfuehrungsort_sicherheit="MEHRERE_ORTE", **zwei(349, 299))),
 "201": (OE + "magazinkritik/", ["Datum 25.5.2027 Uhrzeit 9 bis 16 Uhr Ort Online", "299 € (für Journalistinnen und Journalisten ) bzw. 349 €"], dict(termin_text="25.05.2027, 09.00–16.00 Uhr", **TAGE("2027-05-25"), durchfuehrungsort_sicherheit="NUR_ONLINE")),
 "168": ("https://www.plus.ac.at/universitaetslehrgang-sportjournalismus/", ["Der nächste Lehrgang beginnt im Oktober 2027 – Eine Bewerbung ist jederzeit möglich!"],
    dict(termin_text="Nächster Lehrgang ab Oktober 2027; Bewerbung jederzeit möglich", start_datum=NE, ort_text="Universitäts- und Landessportzentrum Rif, Hallein-Rif", durchfuehrungsort_land="AT", durchfuehrungsort_sicherheit="ORT_GENANNT")),
}
ko = []
for i, (u, b, f) in ZUR.items():
    r = M["AT-PROD-OFFER-" + i]; q = zitat(u, b)
    if i == "198": q += "; " + zitat(OE + A[:-1] + "-2/", ["Datum 13.10.2027 Uhrzeit 9.30-17.30 Uhr Ort Oberösterreichischer Presseclub, Landstrasse 31, 4020 Linz"])
    f = {**f, "geprueft_am": TAG, "pruefen_ab": pruefen(f["start_datum"]), "publikationsstatus": NE, "publikationsgrund": NE, "beta_sichtbar": "JA", "ch_zugang": "JA", "ch_zugang_regel": REGEL}
    for k, v in f.items():
        if v == r[k]: continue
        h, g = ("REGEL_E351", "E351") if k.startswith("ch_zugang") else ("OWNER_E356", "E356") if k in ("publikationsstatus", "publikationsgrund", "beta_sichtbar") else ("ANBIETERSEITE_P34", "E356")
        ko.append([r["id"], k, r[k], v, "", h, g, q, "OK" if k == "url" else "", TAG if k == "url" else "", "P34 AT Lauf 054"])
with open(R / "eingang/054_20270101_korrekturen.csv", "w", encoding="utf-8", newline="") as g:
    w = csv.writer(g, lineterminator="\n"); w.writerow("id,feld,alt,neu,alt_anzeige,herkunft,register_id,quelle,url_status,url_geprueft_am,ursprung".split(",")); w.writerows(ko)
N53 = {x["id"]: x for x in csv.DictReader(open(R / "eingang/053_20270101_neue_angebote.csv", encoding="utf-8"))}
N52 = list(csv.DictReader(open(R / "eingang/052_20261230_neue_angebote.csv", encoding="utf-8")))[0]
W = "https://www.wifi-ooe.at/kurs/"; S = "https://www.wifisalzburg.at/kurs/"; TX = [("2027-01-19", "2027-04-06", "19.01.–06.04.2027 · online"), ("2027-04-05", "2027-04-28", "05.–28.04.2027 · Gmunden"), ("2027-04-07", "2027-06-02", "07.04.–02.06.2027 · Linz"), ("2027-04-13", "2027-06-16", "13.04.–16.06.2027 · Steyr")]
def preis(b, zus=""): return dict(preis_text="EUR " + f"{b:,.0f}".replace(",", "'") + zus, preis_kategorie="501_2000" if b <= 2000 else "UEBER_2000", preis_optionen=json.dumps([o(float(b))], ensure_ascii=False))
ON = next(x for x in N53.values() if x["format"] == "ONLINE LIVE")["lieferform_json"]; UN = N52["lieferform_json"]
LINZ = next(x for x in N53.values() if x["anbieter_id"] == "ANB-1443"); SBG = next(x for x in N53.values() if x["anbieter_id"] == "ANB-1448")
gem = dict(fokus="MEDIENPRAXIS", durchfuehrungen=NE, durchfuehrungsort_land="AT", durchfuehrungsort_sicherheit="ORT_GENANNT", scope_code="GRENZFALL_E179", register_id="E357")
BEG = "Adobe-Kurs mit Werbetitel: Bildbearbeitung und Layout auf journalistische Gestaltung übertragbar; Owner-Entscheid E357"
NEU = [
 (LINZ, W + "3535-lehrgang-print-und-onlinewerbung-mit-adobe-tools", ["19.01.2027 - 06.04.2027 Online Live Online Kurs Verfügbar 2.370,00 eur inkl. Unterlagen und Prüfung", "05.04.2027 - 28.04.2027 WIFI Gmunden", "07.04.2027 - 02.06.2027 WIFI Linz", "13.04.2027 - 16.06.2027 WIFI Steyr"],
  dict(titel="Lehrgang Print- und Onlinewerbung mit Adobe-Tools", beschreibung="Gestalten für Print und Online mit Photoshop, InDesign und Illustrator, mit Abschlussprüfung.", niveau=NE, angebotsart_roh="PROGRAMM", objektklasse="PROGRAMM", objektklasse_regel="offerType PROGRAMM", format="PRÄSENZ|ONLINE LIVE", dauer="92 Trainingseinheiten",
       termin_text=TX[0][2] + "; weitere Termine " + ", ".join(x[2] for x in TX[1:]), start_datum=TX[0][0], end_datum=TX[0][1], durchfuehrungen=json.dumps([dict(startDate=a, endDate=b, label=c) for a, b, c in TX], ensure_ascii=False), ort_text="Gmunden, Linz, Steyr, online", durchfuehrungsort_sicherheit="MEHRERE_ORTE_MIT_ONLINE", lieferform_json=UN, scope_begruendung=BEG, **preis(2370, " inkl. Unterlagen und Prüfung"))),
 (LINZ, W + "3540-lehrgang-print-und-onlinewerbung-mit-adobe-tools-advanced", ["20.04.2027 - 24.06.2027 Online Live Online Kurs Verfügbar 2.160,00 eur inkl. Unterlagen", "20.4. bis 24.6.2027, Di, Do 8:30 bis 12 Uhr"],
  dict(titel="Lehrgang Print- und Onlinewerbung mit Adobe-Tools Advanced", beschreibung="Photoshop, Illustrator und InDesign vertiefen: Typografie, Layout und KI-gestützte Abläufe.", niveau="VERTIEFUNG", angebotsart_roh="PROGRAMM", objektklasse="PROGRAMM", objektklasse_regel="offerType PROGRAMM", format="ONLINE LIVE", dauer="72 Trainingseinheiten",
       termin_text="20.04.–24.06.2027, Di und Do 08.30–12.00 Uhr", start_datum="2027-04-20", end_datum="2027-06-24", ort_text="Online", durchfuehrungsort_land=NE, durchfuehrungsort_sicherheit="NUR_ONLINE", lieferform_json=ON, scope_begruendung=BEG, **preis(2160, " inkl. Unterlagen"))),
 (SBG, S + "83770x-werbematerial-gestalten-i-adobe-photoshop-indesign-acrobat-kompakt", ["01.03.2027 - 18.03.2027 WIFI Salzburg Kursverfügbarkeit: Verfügbar 1.295,00 EUR", "Mo-Do 9.00-17.00"],
  dict(titel="Werbematerial gestalten I – Adobe Photoshop, InDesign und Acrobat kompakt", beschreibung="Fotos bearbeiten, Layouts gestalten und Druckdaten vorbereiten; ohne Vorkenntnisse.", niveau="EINSTIEG", format="PRÄSENZ", dauer="64 Lehreinheiten", termin_text="01.–18.03.2027, 09.00–17.00 Uhr", start_datum="2027-03-01", end_datum="2027-03-18", ort_text="Salzburg", lieferform_json=PRAES, scope_begruendung=BEG, **preis(1295))),
 (SBG, S + "83771x-werbematerial-gestalten-ii-fotografie-adobe-illustrator-photoshop-indesign", ["12.04.2027 - 27.04.2027 WIFI Salzburg Kursverfügbarkeit: Verfügbar 1.195,00 EUR", "jeweils 9.00-17.00 Uhr"],
  dict(titel="Werbematerial gestalten II – Fotografie, Adobe Illustrator, Photoshop und InDesign", beschreibung="Bildbearbeitung und Layout vertiefen, Einstieg in Vektorgrafik und Fotografie.", niveau="VERTIEFUNG", format="PRÄSENZ", dauer="64 Lehreinheiten", termin_text="12.–27.04.2027, 09.00–17.00 Uhr", start_datum="2027-04-12", end_datum="2027-04-27", ort_text="Salzburg", lieferform_json=PRAES, scope_begruendung=BEG, **preis(1195))),
 (N52, "https://www.donau-uni.ac.at/de/studium/write-your-true-story.html", ["Dauer 3 Tage, berufsbegleitend Start 6. Mai 2027 Sprache Deutsch oder Englisch", "6 ECTS €280 €580 €980"],
  dict(titel="Write Your True Story", beschreibung="Weiterbildungsmodul mit 6 ECTS zu Formen des Erzählens, Wahrheit und Wissensvermittlung, auch mit Blick auf KI; keine Vorkenntnisse nötig.", termin_text="Start 06.05.2027, Donnerstag bis Sonntag", start_datum="2027-05-06", register_id="E358", scope_begruendung="Storytelling und Wissensvermittlung wie AT-PROD-OFFER-320 (E350); Owner-Entscheid E358")),
]
aus = []
for n, (v, u, b, f) in enumerate(NEU):
    s = next((x for x in T if x.split("?")[0] == u))
    x = {**v, **gem, **f, "market": "AT", "id": f"AT-PROD-OFFER-{547 + n}", "kohorte": "NEU_054", "url": u, "geprueft_am": TAG, "pruefen_ab": pruefen(f["start_datum"]), "url_geprueft_am": TAG, "ursprung": "P34 AT Lauf 054", "quelle": zitat(s, b), "dedupe_freigabe": "", "url_geteilt": ""}
    x["release_herkunft"] = "LAUF_054_AT_" + x["register_id"]; aus.append(x)
with open(R / "eingang/054_20270101_neue_angebote.csv", "w", encoding="utf-8", newline="") as g: w = csv.DictWriter(g, list(N53["AT-PROD-OFFER-321"]), lineterminator="\n"); w.writeheader(); w.writerows(aus)
kl = []
for a, u, t in (("1490", "https://www.donau-uni.ac.at/de/studium/write-your-true-story.html", "Programme gelesen und mit dem Katalog abgeglichen, offene Owner-Frage mit E358 entschieden"), ("0030", "https://www.plus.ac.at/universitaetslehrgang-sportjournalismus/", "einziges passendes Programm im Katalog (AT-PROD-OFFER-168, E356)")):
    for k, al, ne in (("abdeckung", "OFFEN", "ERFASST"), ("abdeckung_am", "", TAG)): kl.append(["AT", "ANB-" + a, k, al, ne, "ANBIETERSEITE_P34", "E358" if a == "1490" else "E356", f"{u} (Runner-Abruf {TAG}, Lauf {L[u]}): {t}", "P34 AT Lauf 054"])
with open(R / "eingang/054_20270101_kernliste.csv", "w", encoding="utf-8", newline="") as g:
    w = csv.writer(g, lineterminator="\n"); w.writerow("markt,anbieter_id,feld,alt,neu,herkunft,register_id,quelle,ursprung".split(",")); w.writerows(kl)
print(len(ko), "Korrekturzeilen,", len(aus), "neue Angebote,", len(kl), "Kernlistezeilen")
