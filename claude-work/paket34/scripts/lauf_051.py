"""P34 Lauf 051 (E347): neue AT-Angebote aus kurse_at_vorbereitet.csv. Termin, Ort und Preis werden aus dem Seitentext (Runner-Abruf)
gelesen oder stehen in HAND (gelesen, Belegstelle wird wörtlich im Text gesucht). Titel, Kurztext, Fokus, Niveau: config/kurse_051.csv.
Aufruf (aus claude-work/): python3 -I paket34/scripts/lauf_051.py <abruf1.jsonl> <abruf2.jsonl>   schreibt eingang/051_20261229_neue_angebote.csv"""
import csv, datetime as D, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]; TAG = "2026-12-29"; NE = "nicht erfasst"
S, LAUF, UEB = {}, {}, ""
for p in sys.argv[1:]:
    for l in open(p, encoding="utf-8"):
        x = json.loads(l)
        if not x.get("url"): continue
        if x["url"].endswith("/de/c/workshops"): UEB = re.sub(r"\s+", " ", x["volltext"]["text"])
        for i in x["ids"]: S[i[5:]] = x; LAUF[i[5:]] = re.search(r"(\d{6,})", pathlib.Path(p).name)[1]
K = {r["kid"][5:]: r for r in csv.DictReader(open(R / "paket34/arbeit/kurse_at_vorbereitet.csv", encoding="utf-8-sig"))}
C = {r["kid"]: r for r in csv.DictReader(open(R / "paket34/config/kurse_051.csv", encoding="utf-8"), delimiter="|", quoting=csv.QUOTE_NONE)}
ANB = {a["name"]: a for a in csv.DictReader(open(R / "paket3/out/anbieter_aktuell.csv", encoding="utf-8-sig"))}
ANB.update({"Radio FRO": ANB["Radio FRO – Freier Rundfunk Oberösterreich"]})
T = lambda k: re.sub(r"\s+", " ", ((S[k]["volltext"] or {}).get("text") or "").replace("\u00ad", ""))
iso = lambda s: "-".join(reversed([q.zfill(2) for q in s.strip(".").split(".")]))
eur = lambda s: float(re.sub(r"[ .\u00a0\u202f]", "", s).replace(",", "."))
def geld(b): return "EUR " + (f"{b:,.2f}" if b % 1 else f"{b:,.0f}").replace(",", "'")
def spanne(a, b):
    x, y = a.split("-"), b.split("-")
    if a == b: return f"{x[2]}.{x[1]}.{x[0]}"
    if x[:2] == y[:2]: return f"{x[2]}.–{y[2]}.{y[1]}.{y[0]}"
    return f"{x[2]}.{x[1]}.–{y[2]}.{y[1]}.{y[0]}" if x[0] == y[0] else f"{x[2]}.{x[1]}.{x[0]}–{y[2]}.{y[1]}.{y[0]}"
def opt(b=None, art="EXACT", klasse="REGULAR", label=None, elig="NONE", wert=None, tax="UNSPECIFIED", satz=None, basis="TOTAL", scope="FULL_OFFER", lo=None, hi=None):
    return dict(amountType=art, amount=b, minAmount=lo, maxAmount=hi, currency="EUR" if b or lo else None, tariffClass=klasse, tariffLabel=label, eligibilityType=elig,
                eligibilityValue=wert, billingBasis=basis, billingCount=None, priceScope=scope, taxMode=tax, taxRate=satz, validFrom=None, validThrough=None, components=[])
beg = lambda b, l, e="UNKNOWN", w=None, art="EXACT", **k: opt(b, art, "CONDITIONAL", l, e, w, **k)
# --- Parser je Anbieterseite: liefern (Termine [(von, bis, Ort, Label oder None)], Dauer, Zeit, Preistext, Optionen, Beleg-Muster)
def p_wifi(k):
    t = re.split(r"Vergangene Termine \(|Infotermine \(", T(k))[0]; t = t[t.find("Aktuelle Termine"):] if "Aktuelle Termine" in t else t
    M = list(re.finditer(r"(\d\d\.\d\d\.\d{4})(?: - (\d\d\.\d\d\.\d{4}))? (WIFI (?:- )?(?:St\. )?[A-ZÄÖÜ][\wäöüß]+|Online)(?: Oberland| Campus| Hauptgebäude)? (?=Präsenz|Live Online|Kursverf|Weitere Inf|Detaillierte)", t)); L = []
    for n, m in enumerate(M):
        b = t[m.end():M[n + 1].start() if n + 1 < len(M) else m.end() + 1400]
        if "Nicht verfügbar" in b[:300]: continue
        if not re.search(r"(\d[\d. ]*,\d\d) (?:EUR|eur)", b): raise SystemExit(f"{k}: {m[0]} | {b[:300]}")
        ze = re.search(r"ZEIT ([\d,]+) (\w+)", b); zu = re.search(r"Zusatzinfo: (.{0,100}?) Kostenvor", b)
        uhr = re.search(r"\d{1,2}[:.]\d\d ?(?:bis|-) ?\d{1,2}[:.]\d\d", zu[1]) if zu else None
        L.append((iso(m[1]), iso(m[2] or m[1]), re.sub(r"^WIFI (- )?", "", m[3]), eur(re.search(r"(\d[\d. \u00a0\u202f]*,\d\d) (?:EUR|eur)", b)[1]), ze[1].replace(",00", "") + " " + ze[2], uhr[0] if uhr and len(re.findall(r"\d{1,2}[:.]\d\d ?(?:bis|-) ?\d", zu[1])) == 1 else None, m[0].strip()))
    soll = re.search(r"Aktuelle Termine ?\( ?(\d+)", t); assert not soll or int(soll[1]) == len(M), (k, soll and soll[1], len(M))
    if not L: raise SystemExit(f"{k}: kein Termin")
    ps = sorted({x[3] for x in L}); u = L[0][5]
    if u: u = re.sub(r" ?(bis|-) ?", "–", u).replace(":", ".") + " Uhr"
    return [x[:3] + (None,) for x in L], L[0][4], u, ", ".join(geld(b) for b in ps) if len(ps) == 1 else f"{geld(ps[0])}–{ps[-1]:,.0f} je nach Termin", \
        [opt(ps[0])] if len(ps) == 1 else [opt(None, "RANGE", label="Je nach Termin", lo=ps[0], hi=ps[-1])], L[0][6]
def p_etc(k):
    L = [(a, b) for a, b in re.findall(r"(\d\d\.\d\d\.(?:-\d\d\.\d\d\.)?\d{4}) \d\d\.\d\d\.\d{4} \d Tage? \dT Wien Online ab € ([\d.,]+)", T(k))]; te = []
    for a, _ in L:
        j = a[-4:]; q = a[:-4].split("-"); te.append((iso(q[0] + j), iso(q[-1] + j), "Wien oder online", None))
    b = eur(L[0][1].rstrip(",")); assert len({x[1] for x in L}) == 1
    d = re.search(r"(\d) (Tage?) ab €", T(k)); return te, f"{d[1]} {d[2]}", "09.00–17.00 Uhr", geld(b) + " exkl. MwSt.", [opt(b, tax="EXCLUDED")], L[0][0]
def p_tec(k):
    L = re.findall(r"(\d\d\.\d\d\.\d{4}) - (\d\d\.\d\d\.\d{4}) (?:Für diesen Kurs besteht eine Termingarantie )?(Wien|Graz|Linz|Online) Details", T(k)); te = {}
    for a, b, o in L: te.setdefault((iso(a), iso(b)), []).append(o)
    b = eur(re.search(r"ab € ([\d.,]+)", T(k))[1])
    return [(a, e, " oder ".join(o).replace("Online", "online"), None) for (a, e), o in te.items()], re.search(r"Dauer: (\d Tage)", T(k))[1], "09.00–17.00 Uhr", geld(b) + " zzgl. USt.", [opt(b, tax="EXCLUDED")], f"{L[0][0]} - {L[0][1]}"
def p_at4(k):
    t = T(k); t = t[t.find("Optionen verfügbar"):].split("Ähnliche Kurse")[0]; L = re.findall(r"(\d\d\.\d\d\.\d{4}) - (\d\d\.\d\d\.\d{4}) ([\d.]+),- € ([\d.]+),- €", t)
    a, r = eur(L[0][2]), eur(L[0][3]); assert all((x[2], x[3]) == (L[0][2], L[0][3]) for x in L)
    d = re.search(r"Kursdauer (\d+) ?UE .{0,20}?Kurstage (\d+ Wochen)", T(k))
    return [(iso(x[0]), iso(x[1]), "Wien oder online", None) for x in L], f"{d[2]} ({d[1]} UE)", None, f"{geld(r)}; befristeter Aktionspreis {geld(a)}", [opt(r), opt(a, klasse="PROMOTIONAL", label="Befristete Aktion")], f"{L[0][0]} - {L[0][1]}"
def p_oema(k):
    t = T(k); m = re.search(r"Datum ([\d.& und]+?20\d\d) Uhrzeit (.{4,70}?) Ort (.{3,90}?) Anmeldeschluss ([\d.]+) Teilnahmegebühr (\d+) €, (Begünstigte|Mitglieder des \w+ \w+) (\d+) €", t)
    j = m[1].strip()[-4:]; q = [iso(x + j) for x in re.findall(r"\d{1,2}\.\d{1,2}\.", m[1])]; o = "Online" if m[3] == "Online" else "Wien"
    lab = None if len(q) == 1 else f"{q[0][8:]}.{q[0][5:7]}. und {q[1][8:]}.{q[1][5:7]}.{j}"; a, b = float(m[5]), float(m[7]); tx = dict(tax="INCLUDED", satz=10)
    uhr = re.sub(r" ?- ?", "–", m[2]).replace("Jeweils", "jeweils"); return [(q[0], q[-1], o, lab)], None, uhr, f"{geld(a)}; Begünstigte {geld(b)} (inkl. 10% MwSt.)", [opt(a, **tx), beg(b, "Begünstigter Preis", **tx)], "Datum " + m[1]
frei = lambda *q: [(a, a, o, None) for a, o in q]
APA = dict(tax="EXCLUDED")
HAND = {
 "002": ([("2027-01-28", "2027-02-25", "Wien", None)], "Mehrere Module", "Module teils 9.30–16.30 Uhr; Anmeldung bis 20.01.2027", "Kostenlos", [opt(0.0, "FREE")], "Datum: 28.1.- 25.2.2027"),
 "016": ([("2027-03-31", "2027-04-13", "Wien und online", "31.03. (Wien, 9.30–16.30 Uhr) und 13.04.2027 (online, 10–12 Uhr)")], None, None, "EUR 99 Journalist:innen; EUR 149 andere (inkl. 10% MwSt.)",
         [beg(99.0, "Journalist:innen-Tarif", "PROFESSION", "JOURNALIST", tax="INCLUDED", satz=10), beg(149.0, "Nicht-Journalist:innen", "PROFESSION", "NON_JOURNALIST", tax="INCLUDED", satz=10)], "Datum 31.3.&13.4.2027"),
 "067": ([("2027-02-22", "2027-03-05", "Wien", None)], "2 Wochen", "Montag bis Freitag, ganztägig; Bewerbung bis 10.01.2027", "Kostenlos", [opt(0.0, "FREE")], "von 22. Februar bis 5. März 2027"),
 "108": ([("2027-01-29", "2027-01-30", "Salzburg", None)], "2 Termine", "Fr 18.00–20.30 Uhr, Sa 09.00–13.00 Uhr", "EUR 88", [opt(88.0)], "Fr. 29.01.2027, 18:00 - 20:30 Uhr"),
 "139": ([("2027-04-16", "2027-04-17", "Salzburg", None)], "2 Termine", "Fr 15.00–18.00 Uhr, Sa 09.00–13.00 Uhr", "EUR 93", [opt(93.0)], "Fr. 16.04.2027, 15:00 - 18:00 Uhr"),
 "119": ([("2027-04-16", "2027-04-21", "VHS-Haus", "16., 17. und 21.04.2027")], "3 Termine", None, "EUR 152", [opt(152.0)], "Fr. 16.04.2027, 18:30 - 21:30 Uhr"),
 "110": ([("2027-10-04", "2027-11-22", "BFI Tirol Bildungszentrum", None)], "48 UE", "Mo und Mi 18.00–22.00 Uhr", "EUR 1'480", [opt(1480.0)], "04.10.2027 bis 22.11.2027"),
 "115": ([("2027-04-13", "2027-04-13", None, None)], None, None, None, None, "13.04.2027 bis 13.04.2027"),
 "118": ([("2027-04-22", "2027-04-23", None, None)], None, None, None, None, "22.04.2027 bis 23.04.2027"),
 "134": ([("2027-03-23", "2027-04-08", "Innsbruck", "Teil 1: 23.03.–08.04.2027"), ("2027-04-13", "2027-05-04", "Innsbruck", "Teil 2: 13.04.–04.05.2027")], "48 Lehreinheiten (je Teil 24)", "Di und Do 18.00–21.30 Uhr",
         "EUR 1'071 für beide Teile; EUR 596 je Teil", [opt(1071.0, label="Beide Teile"), opt(596.0, label="Je Teil", basis="MODULE", scope="MODULE")], "23.03.2027 - 04.05.2027"),
 "181": ([("2027-04-27", "2027-06-22", "Schloss St. Martin, Graz", "27.04., 11.05., 25.05., 08.06. und 22.06.2027")], "5 Abende", "18.30–21.30 Uhr (25.05. bis 22.00 Uhr)", "EUR 375; Schüler:innen und Studierende EUR 355",
         [opt(375.0), beg(355.0, "Schüler:innen und Studierende", "STUDENT_STATUS")], "27.04.27; 18 30 Uhr bis 21 30 Uhr"),
 "196": (frei(("2027-02-23", "Online")), "2 Stunden", "10.00–12.00 Uhr", "EUR 60 inkl. MwSt.", [opt(60.0, tax="INCLUDED")], "Di, 23.02.2027 Uhrzeit 10:00 bis 12:00 Uhr"),
 "226": (frei(("2027-04-20", "Salzburg"), ("2027-06-23", "Salzburg"), ("2027-09-21", "Salzburg"), ("2027-11-17", "Salzburg")), "4 Stunden", "17.00–21.00 Uhr", "EUR 50; Mitglieder EUR 30", [opt(50.0), beg(30.0, "Mitgliederpreis", "MEMBERSHIP")], "Di 20. April 2027, 17-21 Uhr"),
 "233": (frei(("2027-03-09", "Salzburg"), ("2027-06-30", "Salzburg"), ("2027-08-31", "Salzburg"), ("2027-11-24", "Salzburg")), "3 Stunden", "17.00–20.00 Uhr", "EUR 20; für Sendungsmacher:innen kostenlos", [opt(20.0), beg(0.0, "Sendungsmacher:innen", "MEMBERSHIP", art="FREE")], "Di 09. März 2027, 17-20 Uhr"),
 "243": ([("2027-03-01", "2027-03-03", "Innsbruck", "01. und 03.03.2027")], "10 Stunden", "jeweils 16.00–21.00 Uhr", "EUR 20 für die ganze Grundausbildung; mit Kulturpass kostenlos", [opt(20.0), beg(0.0, "Mit Kulturpass", art="FREE")], "01. + 03.03.2027, jeweils 16 bis 21 Uhr"),
 "251": (frei(("2027-01-11", "Salzburg")), "4 Stunden", "17.00–21.00 Uhr", "EUR 50; FS1-Mitglieder EUR 37", [opt(50.0), beg(37.0, "Mitgliederpreis", "MEMBERSHIP")], "11. Januar 2027: 17:00 - 21:00"),
 "269": ([("2027-02-27", "2027-03-10", "Linz", "27.02., 02., 03., 09. und 10.03.2027")], "5 Module (23 Stunden)", "Sa 10.00–17.00 Uhr, Di und Mi 17.00–21.00 Uhr", "EUR 44–440, Betrag frei wählbar", [opt(None, "RANGE", label="Betrag frei wählbar", lo=44.0, hi=440.0)], "Samstag, 27. Feber, 10-17 Uhr"),
 "316": (frei(("2027-02-10", "Feldkirch")), "4 Stunden", "16.00–20.00 Uhr", "Für Mitglieder der Wirtschaftskammer Vorarlberg kostenlos; übrige Preise nicht genannt", [beg(0.0, "Mitglieder der Wirtschaftskammer Vorarlberg", "MEMBERSHIP", art="FREE")], "Mi., 10. Feb. 2027"),
 "054": (frei(("2027-01-28", "Online")), None, None, "EUR 350 exkl. USt.; ermässigt ab EUR 297.50 für Mitglieder einzelner Verbände", [opt(350.0, **APA), beg(297.5, "PRVA-Mitglied", "MEMBERSHIP", **APA)], "350,00 €"),
 "055": (frei(("2027-02-25", "Online")), None, None, "EUR 550 exkl. 20% USt.", [opt(550.0, tax="EXCLUDED", satz=20)], "550,00 € Netto exkl. 20% Ust."),
}
KANAL = {"I": '["IN_PERSON"]', "R": '["REMOTE"]'}
UNB = dict(evidenceTier="UNKNOWN", structure="UNKNOWN", channels=[], variants=[], scheduleSummary="", temporalSummary="", sourceText="", materialisationStatus="NEEDS_DELIVERY_REVIEW")
def lieferform(f):
    if f not in ("PRÄSENZ", "ONLINE LIVE"): return UNB
    c = ["IN_PERSON"] if f == "PRÄSENZ" else ["REMOTE"]; s = "UNKNOWN" if f == "PRÄSENZ" else "SYNCHRONOUS"
    return dict(evidenceTier="PROVISIONAL", structure="SINGLE_CHANNEL", channels=c, variants=[dict(deliveryVariantId="A", attendanceChannels=c, temporalMode=s, scheduleMode="UNKNOWN", instructionFormats=[])],
                scheduleSummary="UNKNOWN", temporalSummary=s, sourceText="", materialisationStatus="PROVISIONAL_LEGACY_DERIVED")
FOK = {"J": "JOURNALISMUS", "M": "MEDIENPRAXIS", "G": "MANAGEMENT"}
SC = {"KERN": "KERN_E005", "PRAXIS": "PRAXIS_E005", "GESCHAEFT": "GESCHAEFT_FREIE_E180"}
master = list(csv.DictReader(open(R / "paket3/out/master_3818_aktuell.csv", encoding="utf-8-sig")))
nr = 226; aus, zu = [], []
for k, c in C.items():
    a = ANB[K[k]["anbieter"]]; url = S[k]["url"]; h = url.split("/")[2]
    par = next((f for s, f in (("wifi", p_wifi), ("etc.at", p_etc), ("tectrain", p_tec), ("atelier04", p_at4), ("oema", p_oema)) if s in h), None)
    te, dauer, zeit, ptext, po, beleg = HAND[k] if k in HAND else par(k)
    t = T(k); assert beleg in t, (k, beleg)
    assert all(x[1] >= TAG for x in te), k
    if k == "081":
        assert "Der Normalpreis für dieses Seminar beträgt € 149,00" in t
        po = [opt(149.0), beg(99.0, "Mitglieder der OÖ Berufsfotograf:innen", "MEMBERSHIP")]; ptext = "EUR 149; Mitglieder der OÖ Berufsfotograf:innen EUR 99"
    p0 = t.find(beleg); zit = t[max(0, p0 - 30):p0 + len(beleg) + 70].strip(); zit = zit[zit.find(" ") + 1:zit.rfind(" ")]; assert zit in t
    if k in ("054", "055"):
        z2 = {"054": "Online, 28.01.2027 350,00 €", "055": "Online, 25.02.2027 550,00 €"}[k]; assert z2 in UEB; zit += f"»; Übersicht https://www.apa-campus.at/de/c/workshops: «{z2}"
    orte = []; onl = False
    for x in te:
        for o in re.split(r" oder | und ", x[2] or ""):
            if o.lower() == "online": onl = True
            elif o and o not in orte: orte.append(o)
    form = "PRÄSENZ|ONLINE LIVE" if orte and onl else "PRÄSENZ" if orte else "ONLINE LIVE" if onl else NE
    if k == "016": form = "HYBRID"
    sich = ("MEHRERE_ORTE" if len(orte) > 1 else "ORT_GENANNT") + ("_MIT_ONLINE" if onl else "") if orte else "NUR_ONLINE" if onl else "NICHT_PUBLIZIERT"
    mehr = len({x[2] for x in te}) > 1
    lab = lambda x: (x[3] or spanne(x[0], x[1])) + (f" · {x[2]}" if mehr and x[2] else "")
    start = te[0][0]; d0 = D.date.fromisoformat(TAG); pa = max(d0 + D.timedelta(1), min(d0 + D.timedelta(180), D.date.fromisoformat(start) - D.timedelta(21)))
    tt = lab(te[0]) + (f", {zeit}" if zeit else "") + (("; " if k == "134" else "; weiterer Termin " if len(te) == 2 else "; weitere Termine ") + ", ".join(lab(x) for x in te[1:]) if len(te) > 1 else "") + ("; weitere auf der Kursseite" if "atelier04" in h else "")
    if po is None: po = [opt(None, "NOT_PUBLISHED")]; ptext = NE; kat = NE
    else:
        z = [o for o in po if o["amountType"] != "FREE" and o["billingBasis"] == "TOTAL"]
        kat = "MEHRERE_TARIFE" if len(po) > 1 or po[0]["amountType"] == "RANGE" else "KOSTENLOS" if po[0]["amountType"] == "FREE" and po[0]["tariffClass"] == "REGULAR" else NE if not z else "BIS_500" if z[0]["amount"] <= 500 else "501_2000" if z[0]["amount"] <= 2000 else "UEBER_2000"
    nr += 1; art = "PROGRAMM" if c["art"] == "P" else "KURS"
    zug = {"067": "Aufnahme nach Bewerbung bis 10.01.2027; laut Ausschreibung unabhängig von der Nationalität.", "316": "Anmeldung auf der Veranstaltungsseite bis 07.02.2027; Teilnahme für Nichtmitglieder nicht geregelt.",
           "002": "Für Journalist:innen, die bei der Platzvergabe bevorzugt werden; Ausschreibung nennt vor allem Medien in Österreich.", "196": "Anmeldung öffnet laut Seite in Kürze.", "115": "Kurs beim Anbieter ausgeschrieben; Kursort und Preis im Abruf nicht lesbar.",
           "118": "Kurs beim Anbieter ausgeschrieben; Kursort und Preis im Abruf nicht lesbar."}.get(k, "Öffentlich ausgeschrieben, Anmeldung beim Anbieter; keine Beschränkung auf der Kursseite gefunden.")
    aus.append(dict(market="AT", id=f"AT-PROD-OFFER-{nr}", kohorte="NEU_051", anbieter=a["name"], anbieter_id=a["anbieter_id"], titel=c["titel"] or re.sub(r" [-–] ", " – ", re.sub(r"^\d{4,5} ", "", K[k]["titel"])).rstrip("."),
        beschreibung=c["beschreibung"], url=url, sprache="DE", niveau=c["niveau"] or NE, fokus=FOK[c["fokus"]], angebotsart_roh=art, format=form, dauer=dauer or NE, termin_text=tt, start_datum=start, end_datum=te[0][1],
        durchfuehrungen=json.dumps([dict(startDate=x[0], endDate=x[1], label=lab(x)) for x in te], ensure_ascii=False) if len(te) > 1 else NE,
        ort_text=", ".join(orte + (["online"] if onl and orte else [])) or ("Online" if onl else NE), preis_text=ptext, preis_kategorie=kat, zugang_text=zug, geprueft_am=TAG, pruefen_ab=pa.isoformat(),
        release_herkunft="LAUF_051_AT_E347", country_roh="Österreich", preis_parser_status="AUTO_ACCEPT", preis_budgetfaehig="True", preis_optionen=json.dumps(po, ensure_ascii=False), sammelobjekt="NEIN",
        objektklasse="PROGRAMM" if art == "PROGRAMM" else "STABLE_OFFER", objektklasse_regel=f"offerType {art}", release_markt="AT", anbieter_land=a["sitzland"], anbieter_land_beleg="Sitzland der Anbieter-Tabelle (E118)" if a["sitzland"] == "AT" else NE,
        durchfuehrungsort_land="AT" if orte else NE, durchfuehrungsort_sicherheit=sich, ch_zugang=NE, ch_zugang_regel=NE, url_identitaet="EINDEUTIG", dedupe_status="EINDEUTIG", lieferform_json=json.dumps(lieferform(form), ensure_ascii=False), beta_sichtbar="JA",
        herkunft="ANBIETERSEITE_P34", register_id="E347", quelle=f"{url} (Runner-Abruf {TAG}, Lauf {LAUF[k]}): «{zit}»", url_status="OK", url_geprueft_am=TAG, scope_code=SC[c["scope"]], scope_begruendung="", dedupe_freigabe="", url_geteilt="", ursprung=f"P34 AT Lauf 051 AT-S-{k}"))
    zu.append((k, f"AT-PROD-OFFER-{nr}"))
with open(R / "eingang/051_20261229_neue_angebote.csv", "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(aus[0]), lineterminator="\n"); w.writeheader(); w.writerows(aus)
with open(R / "paket34/arbeit/zuordnung_051.csv", "w", encoding="utf-8", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["kid", "id"]); w.writerows((f"AT-S-{k}", i) for k, i in zu)
print(len(aus), "Angebote")
