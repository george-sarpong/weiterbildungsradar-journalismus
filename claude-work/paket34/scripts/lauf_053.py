"""P34 Lauf 053 (E355): fehlende Kurse aus den Kursübersichten der AT-Anbieter. Auswahl und Kurztexte: config/kurse_053.csv, vorlagen_053.csv;
Termin, Ort, Preis aus dem Seitentext (Runner-Abruf) oder HAND (gelesen, Belegstelle wird wörtlich im Text gesucht).
Aufruf (aus claude-work/): python3 -I paket34/scripts/lauf_053.py <abruf_*.jsonl …>   schreibt eingang/053_20270101_neue_angebote.csv"""
import csv, datetime as D, json, pathlib, re, sys, urllib.parse as U
R = pathlib.Path(__file__).resolve().parents[2]; TAG = "2027-01-01"; NE = "nicht erfasst"
S, LAUF = {}, {}
for p in sorted(sys.argv[1:]):
    for l in open(p, encoding="utf-8"):
        x = json.loads(l)
        if x.get("url") and x.get("status") == 200 and (x.get("volltext") or {}).get("text"): S[x["url"]] = x; LAUF[x["url"]] = re.search(r"(\d{6,})", pathlib.Path(p).name)[1]
T = {u: re.sub(r"\s+", " ", x["volltext"]["text"].replace("\u00ad", "")).strip() for u, x in S.items()}
rd = lambda p, **k: list(csv.DictReader(open(R / p, encoding="utf-8-sig"), **k))
Q = dict(delimiter="|", quoting=csv.QUOTE_NONE)
VOR = {v["code"]: v for v in rd("paket34/config/vorlagen_053.csv", **Q)}
ANB = {a["anbieter_id"]: a for a in rd("paket3/out/anbieter_aktuell.csv")}
HOST = {"noe.wifi": "0013", "wifiwien": "0016", "wifi-ooe": "1443", "tirol.wifi": "1444", "stmk.wifi": "1446", "bgld.wifi": "1447", "wifisalzburg": "1448", "wifikaernten": "1449", "bfi.wien": "0017", "bfi.tirol": "1454", "etc.at": "1458",
        "tectrain": "1464", "atelier04": "1462", "fjum": "0002", "apa-campus": "0009", "vhskurs.linz": "1451", "vhs-tirol": "1453", "lik": "0012", "fotoschule.wien": "1455", "grazerfoto": "1456", "goldegg": "1457", "journalismusakademie.com": "1441", "commit.at": "0003", "helsinki": "1479"}
iso = lambda s: "-".join(reversed([q.zfill(2) for q in s.strip(".").split(".")]))
eur = lambda s: float(re.sub(r"[ .\u00a0\u202f]", "", s).replace(",", ".").rstrip("."))
geld = lambda b: "EUR " + (f"{b:,.2f}" if b % 1 else f"{b:,.0f}").replace(",", "'")
def spanne(a, b):
    x, y = a.split("-"), b.split("-")
    if a == b: return f"{x[2]}.{x[1]}.{x[0]}"
    if x[:2] == y[:2]: return f"{x[2]}.–{y[2]}.{y[1]}.{y[0]}"
    return f"{x[2]}.{x[1]}.–{y[2]}.{y[1]}.{y[0]}" if x[0] == y[0] else f"{x[2]}.{x[1]}.{x[0]}–{y[2]}.{y[1]}.{y[0]}"
def opt(b=None, art="EXACT", klasse="REGULAR", label=None, elig="NONE", wert=None, tax="UNSPECIFIED", satz=None, basis="TOTAL", scope="FULL_OFFER", lo=None, hi=None):
    return dict(amountType=art, amount=b, minAmount=lo, maxAmount=hi, currency="EUR" if b is not None or lo else None, tariffClass=klasse, tariffLabel=label, eligibilityType=elig, eligibilityValue=wert, billingBasis=basis, billingCount=None,
                priceScope=scope, taxMode=tax, taxRate=satz, validFrom=None, validThrough=None, components=[])
def beg(b, l, e="UNKNOWN", w=None, **k): return opt(b, "EXACT", "CONDITIONAL", l, e, w, **k)
def orte(s):
    """Ortsangabe der Seite → (Orte, online?)"""
    o, on = [], False
    for q in re.split(r" \+ | oder ", s or ""):
        q = re.sub(r"^WIFI (- )?|^BFI |,.*$| Hauptgebäude| Oberland| Campus| \d+$", "", q.strip()).strip()
        if re.fullmatch(r"(?i)(live[ -])?online|zoom", q): on = True
        elif q: o.append("AirportCity Academy (WIFI Niederösterreich)" if q.startswith("AirportCity") else q)
    return o, on
# Parser je Anbieterseite → (Termine [(von, bis, Ort)], Dauer, Uhrzeit, Preistext, Optionen, Beleg)
def preis(ps, label="Je nach Termin", zus="", **k):
    ps = sorted({p for p in ps if p})
    if not ps: return None, None
    return (geld(ps[0]) + zus, [opt(ps[0], **k)]) if len(ps) == 1 else (f"{geld(ps[0])}–{geld(ps[-1])[4:]}{zus} {label[0].lower() + label[1:]}", [opt(None, "RANGE", label=label, lo=ps[0], hi=ps[-1], **k)])
def p_wifi(u):
    t = re.split(r"Vergangene Termine \(|Infotermine \(", T[u])[0]; t = t[t.find("Aktuelle Termine"):] if "Aktuelle Termine" in t else t; L = []
    M = list(re.finditer(r"(\d\d\.\d\d\.\d{4})(?: - (\d\d\.\d\d\.\d{4}))? ((?:Online \+ |Live[ -])?[A-ZÄÖÜ][^\d:|]{2,45}?) (?=Präsenz|Live[ -]?Online|Online[ -]?[Kk]urs|Hybrid|Blended|Kursverf|Weitere Informationen zum|Detaillierte)", t))
    soll = re.search(r"Aktuelle Termine ?\( ?(\d+)", t); soll = int(soll[1]) if soll else len(M)
    if soll > len(M): raise SystemExit(f"{u}: {soll} Termine erwartet, {len(M)} gelesen")
    M = M[:soll]   # danach folgen teils Prüfungstermine
    for n, m in enumerate(M):
        b = t[m.end():M[n + 1].start() if n + 1 < len(M) else m.end() + 1400]
        if "Nicht verfügbar" in b[:300]: continue
        p = re.search(r"(\d[\d. ]*,\d\d) (?:EUR|eur)", b)
        if not p or (re.search("28223x|21851x", u) and eur(p[1]) <= 300): continue   # Prüfungstermin
        ze = re.search(r"ZEIT ([\d.,]+) (\w+)", b); zu = re.search(r"Zusatzinfo: (.{0,100}?) Kostenvor", b); uh = re.findall(r"\d{1,2}[:.]\d\d ?(?:bis|-) ?\d{1,2}[:.]\d\d", zu[1]) if zu else []
        L.append((iso(m[1]), iso(m[2] or m[1]), m[3], eur(p[1]), ze and re.sub(r",00$", "", ze[1]) + " " + ze[2], uh[0] if len(uh) == 1 else None, m[0].strip()))
    if not L: raise SystemExit(f"{u}: kein Termin")
    z = L[0][5]; z = re.sub(r" ?(bis|-) ?", "–", z).replace(":", ".") + " Uhr" if z and len({x[5] for x in L}) == 1 else None
    return [x[:3] for x in L], L[0][4] if len({x[4] for x in L}) == 1 else None, z, *preis([x[3] for x in L], "Je nach Modul" if "10252x" in u else "Je nach Termin"), L[0][6]
def p_etc(u):
    L = re.findall(r"(\d\d\.\d\d\.(?:-\d\d\.\d\d\.)?\d{4}) \d\d\.\d\d\.\d{4} (\d Tage?) \dT Wien Online ab € ([\d.,]+)", T[u]); te = []
    for a, *_ in L: q = a[:-4].split("-"); te.append((iso(q[0] + a[-4:]), iso(q[-1] + a[-4:]), "Wien oder Online"))
    return te, L[0][1], None, *preis([eur(x[2]) for x in L], zus=" exkl. MwSt.", tax="EXCLUDED"), L[0][0]
def p_tec(u):
    te, bel = {}, None
    for a, b, o in re.findall(r"(\d\d\.\d\d\.\d{4})(?: - (\d\d\.\d\d\.\d{4}))? (?:Für diesen Kurs besteht eine Termingarantie )?(Wien|Graz|Linz|Online|Salzburg|Innsbruck|Klagenfurt) Details", T[u]):
        te.setdefault((iso(a), iso(b or a)), []).append(o); bel = bel or (f"{a} - {b}" if b else a)
    d = re.search(r"Dauer: (\d+ Tage?)", T[u]); return [(a, b, " oder ".join(o)) for (a, b), o in te.items()], d and d[1], None, *preis([eur(re.search(r"ab € ([\d.,]+)", T[u])[1])], zus=" zzgl. USt.", tax="EXCLUDED"), bel
def p_at4(u):
    s = T[u]; s = s[s.find("Optionen verfügbar"):].split("Ähnliche Kurse")[0]; L = re.findall(r"(\d\d\.\d\d\.\d{4})(?: - (\d\d\.\d\d\.\d{4}))? ([\d.]+),- €(?: ([\d.]+),- €)?", s); d = re.search(r"Kursdauer (\d+) ?UE .{0,20}?Kurstage (\d+ \w+)", T[u])
    a, r = eur(L[0][2]), eur(L[0][3]) if L[0][3] else None; assert all(x[2:] == L[0][2:] for x in L)
    po = [opt(r), opt(a, klasse="PROMOTIONAL", label="Befristete Aktion")] if r else [opt(a)]
    return [(iso(x[0]), iso(x[1] or x[0]), "Wien oder Online" if re.search(r"(?i)online", T[u]) else "Wien") for x in L], d and f"{d[2]} ({d[1]} UE)", None, f"{geld(r)}; befristeter Aktionspreis {geld(a)}" if r else geld(a), po, L[0][0] + (" - " + L[0][1] if L[0][1] else "")
BFI = {"Präsenz": "BFI", "Online": "Online", "Live-Online": "Online"}
def p_bfi(u):
    m = re.search(r"Kurstermin wählen ((?:\d\d\.\d\d\.\d{4}(?: bis \d\d\.\d\d\.\d{4})? ?)+)", T[u]); L = re.findall(r"(\d\d\.\d\d\.\d{4})(?: bis (\d\d\.\d\d\.\d{4}))?", m[1]); h = re.sub(r"\s+", " ", S[u]["volltext"]["h1"]).strip()
    bl = next((re.search(re.escape(h) + r" (Präsenz|Live-Online|E-Learning|Blended Learning|Hybrid|Online)[\w -]{0,20}? Nächster Starttermin \d\d\.\d\d\.\d{4} Unterrichtseinheiten (\d+) Unterrichtseinheiten Preis € ([\d.]+),-", t) for v, t in T.items() if "bfi.wien" in v and h + " " in t and re.search(re.escape(h) + r" (Präsenz|Live-Online|E-Learning|Blended Learning|Hybrid|Online)[\w -]{0,20}? Nächster Start", t)), None)
    te = [(iso(a), iso(b or a), None) for a, b in L]; FORM[u] = bl and {"Präsenz": "PRÄSENZ", "Live-Online": "ONLINE LIVE"}.get(bl[1])
    if (bl and bl[1] == "E-Learning") or "elearning" in u: FORM[u] = "ONLINE SELBSTLERNEN"
    return te, bl and f"{bl[2]} Unterrichtseinheiten", None, *preis([eur(bl[3])] if bl else []), L[0][0] + (" bis " + L[0][1] if L[0][1] else "")
def p_bft(u):
    L = re.findall(r"(\d\d\.\d\d\.\d{4})(?: - (\d\d\.\d\d\.\d{4}))? (Live Online|[A-ZÄÖÜ][a-zäöü]+) (Verfügbar|Ausgebucht|Warteliste|\w+) Preis: € ([\d.,]+)", T[u]); L = list(dict.fromkeys(L))
    return [(iso(a), iso(b or a), o) for a, b, o, *_ in L], None, None, *preis([eur(x[4]) for x in L]), L[0][0] + (" - " + L[0][1] if L[0][1] else "")
def p_fjum(u):
    h = re.sub(r"\s+", " ", S[u]["volltext"]["h1"]).strip(); t = T[FJ]; i = t.find(h + " " + h); assert i > 0; b = t[i:i + 500]; L = re.findall(r"(\d\d\.\d\d\.\d{4}), (\d\d:\d\d) – (\d\d:\d\d)", b[:b.find("Mehr Info") if "Mehr Info" in b else 500]); o = "Online" if "Online (Zoom)" in b[:300] else "Wien"
    d = [iso(x[0]) for x in L]; lab = None if len(d) < 2 else " und ".join(f"{q[8:]}.{q[5:7]}." for q in d) + d[0][:4]
    return [(d[0], d[-1], o) + ((lab,) if lab else ())], f"{len(d)} Tag" + ("e" if len(d) > 1 else ""), f"{L[0][1]}–{L[0][2]} Uhr".replace(":", "."), None, None, L[0][0]
FORM = {}; FJ = next(u for u in S if u.endswith("/alle-angebote/0/01.01.2027-01.01.2028"))
PARSER = (("wifi", p_wifi), ("etc.at", p_etc), ("tectrain", p_tec), ("atelier04", p_at4), ("bfi.wien", p_bfi), ("bfi.tirol", p_bft), ("fjum", p_fjum))
SEM = dict(basis="SEMESTER", scope="PARTIAL")
APA = lambda b, r: (f"{geld(b)} exkl. 20% USt.; ermässigt {geld(r)} für Mitglieder einzelner Verbände", [opt(b, tax="EXCLUDED", satz=20), beg(r, "PRVA-Mitglied", "MEMBERSHIP", tax="EXCLUDED", satz=20)])
TN = lambda *q: [(a, a, o) for a, o in q]
# Schlüssel → Titel, Text, Fokus, Niveau, Art, Scope, Termine, Dauer, Uhrzeit, Preistext, Optionen, Beleg, Zusatz
HAND = {
 "apa-campus.*-572$": ("Texte schreiben und optimieren mit KI", "KI-Werkzeuge beim Schreiben und Überarbeiten von Texten einsetzen.", "J", "", "", "KERN", TN(("2027-01-27", "Wien")), None, None, *APA(480.0, 408.0), "Di. 26. Januar 2027", {"ueb": "Wien, 27.01.2027 480,00 €"}),
 "apa-campus.*-99$": ("Videoproduktion am Smartphone: Filmen und Schneiden leicht gemacht", "Mit dem Smartphone Videos drehen und schneiden.", "M", "EINSTIEG", "", "PRAXIS", TN(("2027-03-03", "Wien")), None, None, *APA(480.0, 408.0), "Di. 2. März 2027", {"ueb": "Wien, 03.03.2027 480,00 €"}),
 "apa-campus.*-584$": ("KI als Sparringspartner für Text, Bild, Video und Musik", "Praxisworkshop: Texte, Bilder, Videos und Musik mit KI-Werkzeugen erstellen.", "M", "", "", "PRAXIS", TN(("2027-03-18", "Wien")), None, None, *APA(680.0, 578.0), "Mi. 17. März 2027", {"ueb": "Wien, 18.03.2027 680,00 €"}),
 "knr=26.26055": ("Filmen und Videoschnitt mit dem Smartphone/iPhone", "Mit dem Smartphone filmen und schneiden; richtet sich auch an Sendungsmacher:innen.", "M", "EINSTIEG", "", "PRAXIS", TN(("2027-04-10", "Linz")), "4 Stunden", "09.30–13.30 Uhr", "EUR 40", [opt(40.0)], "Sa. 10.04.2027 09:30 - 13:30 Uhr", {}),
 "knr=26.26060": ("Filmen und Videoschnitt mit dem Smartphone/iPhone für Frauen", "Mit dem Smartphone filmen und schneiden: Ton, bewegte Kamera, Licht und Schnitt; Kurs für Frauen.", "M", "EINSTIEG", "", "PRAXIS", [("2027-02-26", "2027-03-05", "Linz", "26.02. und 05.03.2027")], "2 Termine (6 Stunden)", "13.00–16.00 Uhr", "EUR 50", [opt(50.0)], "Fr. 26.02.2027 13:00 - 16:00 Uhr", {"zugang": "Öffentlich buchbar; richtet sich an Frauen."}),
 "knr=26.67157": ("Lernen Sie Ihre Kamera kennen", "Kamerafunktionen wie ISO, Blende und Zeit verstehen und Bilder gestalten.", "M", "EINSTIEG", "", "PRAXIS", [("2027-04-08", "2027-04-15", "Linz", "08. und 15.04.2027")], "2 Abende (6 Stunden)", "18.30–21.30 Uhr", "EUR 50", [opt(50.0)], "Do. 08.04.2027 18:30 - 21:30 Uhr", {}),
 "knr=26.67128": ("Fotowalk Architekturfotografie «Donaulände»", "Architektur im Stadtraum fotografieren, mit Nachbesprechung nach Vereinbarung.", "M", "", "", "PRAXIS", TN(("2027-03-13", "Linz")), "3 Stunden", "09.00–12.00 Uhr", "EUR 33", [opt(33.0)], "Sa. 13.03.2027 09:00 - 12:00 Uhr", {}),
 "knr=26.67126": ("Fotowalk Architekturfotografie «Tabakfabrik»", "Industriearchitektur fotografieren, mit Nachbesprechung nach Vereinbarung.", "M", "", "", "PRAXIS", TN(("2027-04-10", "Linz")), "3 Stunden", "09.00–12.00 Uhr", "EUR 33", [opt(33.0)], "Sa. 10.04.2027 09:00 - 12:00 Uhr (Zusatz)", {}),
 "multimedia/.*/D18-4015": ("Photo Walk: Innsbruck mit dem Handy neu entdecken", "Mit dem Smartphone Motive, Details und Licht in der Stadt einfangen.", "M", "", "", "PRAXIS", [("2027-04-22", "2027-06-24", "Innsbruck", "3 Termine, 22.04.–24.06.2027")], "3 × 120 Minuten", None, "EUR 80", [opt(80.0)], "Do. 22.04.2027, 16:00 - 18:00 Uhr", {}),
 "D21-6401": ("Fotografieren mit dem Smartphone: Schwarzweiss-Fotografie", "Mit dem Smartphone in Schwarzweiss fotografieren: Motivsuche in der Kufsteiner Altstadt.", "M", "", "", "PRAXIS", [("2027-05-21", "2027-05-23", "Kufstein")], "3 Tage (9,6 Unterrichtseinheiten)", None, "EUR 110", [opt(110.0)], "Fr. 21.05.2027, 14:30 - 17:30 Uhr", {}),
 "likakademie.com/lik-akademie-wien-jg-32-foto": ("Diplomlehrgang Digitale Fotografie (Jahrgang 32)", "Berufsbegleitender Diplomlehrgang in digitaler Fotografie, in Wien oder live online, auch in Graz und Linz.", "M", "", "P", "PRAXIS", [("2027-03-08", "2027-12-13", "Wien oder Online", "Gruppe A: 08.03.–13.12.2027"), ("2027-03-20", "2027-12-12", "Wien oder Graz oder Linz oder Online", "Gruppe B: 20.03.–12.12.2027")], "2 Semester", None, None, None, "Gr. A WIEN / 8. März bis 13. Dezember 2027", {}),
 "termine-filmen-jahrgang-32": ("Diplomlehrgang Digitaler Film (Jahrgang 32)", "Diplomlehrgang Film mit Praxisaufgaben zwischen den Kurstagen; auch live online möglich.", "M", "", "P", "PRAXIS", [("2027-03-12", "2028-01-07", "Wien oder Online")], "2 Semester", None, "EUR 980 pro Semester, zuzüglich EUR 90 Prüfungsgebühr", [opt(980.0, label="Pro Semester", **SEM)], "12. März 2027 bis 7. Jänner 2028", {}),
 "fotografieren-und-filmen-fuer-social-media": ("Fotografieren und Filmen für Social Media", "Onlinekurs: Fotos und Videos für soziale Medien aufnehmen und bearbeiten; Start jederzeit.", "M", "", "", "PRAXIS", [], "30 Stunden Onlineunterricht", None, "EUR 590", [opt(590.0)], "Online on Demand - jederzeit starten", {"termin": "Start jederzeit (online on Demand)", "form": "ONLINE SELBSTLERNEN", "ort": "Online"}),
 "meisterklasse-digitale-fotografie-mk-32": ("LIK Meisterklasse Digitale Fotografie (Jahrgang 32)", "Zertifikatslehrgang für Fortgeschrittene mit Projekten in mehreren Bereichen der Fotografie.", "M", "FORTGESCHRITTEN", "P", "PRAXIS", [("2027-01-29", "2027-01-29", "Wien")], "2 Semester", None, "EUR 1'290 pro Semester", [opt(1290.0, label="Pro Semester", **SEM)], "Start: 29. Jänner 2027", {"start": True}),
 "lik.academy/ai-content-creator": ("Diplomlehrgang AI Content Creator und Creative Producer", "Lehrgang zur Produktion von Inhalten mit KI-Werkzeugen, in Wien oder im Live-Stream.", "M", "", "P", "PRAXIS", [("2027-02-22", "2027-06-02", "Wien oder Online")], None, None, "EUR 3'900", [opt(3900.0)], "Mo 22. Februar 2027 bis Mi 2. Juni 2027", {}),
 "lik.academy/diplomlehrgang-fotodesign-adobe-ki": ("Diplomlehrgang Professional Photo Design und AI", "Lehrgang zu Fotodesign mit Adobe-Programmen und KI, in Wien oder live online.", "M", "", "P", "PRAXIS", [("2027-10-19", "2027-10-19", "Wien oder Online", "Gruppe A: Start 19.10.2027"), ("2027-10-24", "2027-10-24", "Wien oder Online", "Gruppe B: Start 24.10.2027")], None, None, "EUR 1'690 inkl. Prüfungsgebühr", [opt(1690.0)], "Gruppe A: Dienstag, 19. Oktober 2027", {"start": True}),
 "sommerakademie-digitale-fotografie": ("Sommerakademie für digitale Fotografie", "Fotowoche mit Workshops und gemeinsamer Bildanalyse.", "M", "", "", "PRAXIS", [("2027-07-10", "2027-07-17", "Wien")], "1 Woche", None, "EUR 700; Frühzahler:innen bis Ende März EUR 650", [opt(700.0), opt(650.0, klasse="PROMOTIONAL", label="Frühzahler:innen bis Ende März")], "10.07.-17.07.2027", {}),
 "sommerakademie-analoge-fotografie": ("Sommerakademie für analoge Fotografie", "Fotowoche mit analoger Kamera und Ausarbeitung in der Dunkelkammer.", "M", "", "", "PRAXIS", [("2027-07-11", "2027-07-17", "Wien")], "1 Woche", None, "EUR 750", [opt(750.0)], "11.07. - Samstag, 17.07.2027", {}),
 "workshop-digitale-sw-fotografie-2": ("Fotoworkshop Schwarzweiss-Fotografie", "Zweitägiger Workshop zur Schwarzweiss-Fotografie mit Praxistag im Freilichtmuseum Gerersdorf.", "M", "", "", "PRAXIS", [("2027-06-05", "2027-06-06", "Graz und Gerersdorf")], "2 Tage", None, "EUR 325; Schüler:innen und Studierende EUR 295", [opt(325.0), beg(295.0, "Schüler:innen und Studierende", "STUDENT_STATUS")], "Sa. 05. Juni 2027", {}),
 "goldegg.*-27551": ("Erfolgreich als freie:r Lektor:in: Positionierung, Akquise und Verkauf", "Selbständigkeit im freien Lektorat: Positionierung, Akquise und rechtliche Grundlagen.", "G", "", "", "FREIE", [], "5 Sessions", None, "EUR 650 inkl. 20% USt.", [opt(650.0, tax="INCLUDED", satz=20)], "Buchbar bis Di. 23. März 2027", {"termin": "Live-Webinare, 5 Sessions; buchbar bis 23.03.2027", "form": "ONLINE LIVE", "ort": "Online"}),
 "journalismusakademie.com/journalismusakademie$": ("Grundlehrgang der Tiroler Journalismusakademie 2027", "Fünfwöchiger Grundlehrgang für Print, Online, Radio und TV mit anschliessenden Praktika; Aufnahmeverfahren.", "J", "EINSTIEG", "P", "KERN", [("2027-08-16", "2027-09-17", "Innsbruck")], "5 Wochen", "ganztags; Bewerbung bis 20.05.2027", "EUR 500", [opt(500.0)], "Teilnahmebeitrag: EUR 500,-", {"zugang": "Öffentliche Bewerbung mit Aufnahmeverfahren bis 20.05.2027.", "ch": False, "bel2": "Grundlehrgang: 16. August bis 17. September 2027"}),
 "inklusive-medienarbeit-7": ("Inklusive Medienarbeit – Online-Austausch", "Austausch über Teilhabe und Inklusion in der Medienarbeit, mit Beispielen aus freien Radios und Community-TV.", "J", "", "", "KERN", TN(("2027-03-11", "Online")), None, None, "Kostenlos", [opt(0.0, "FREE")], "Online-Austausch am 11. März 2027", {}),
 "ausbildung.helsinki.at/$": ("Basisworkshop Radio Helsinki: Einstieg ins Radiomachen und Podcasting", "Einstieg ins Radiomachen und Podcasting, mit Zugang zu Studio und Schnittplätzen.", "J", "EINSTIEG", "", "KERN",
    [("2027-03-05", "2027-03-07", "Graz"), ("2027-05-07", "2027-05-09", "Graz"), ("2027-07-09", "2027-07-11", "Graz"), ("2027-09-10", "2027-09-12", "Graz"), ("2027-11-05", "2027-11-07", "Graz")], "3 Tage", None, "Betrag frei wählbar («Zahle, was es Dir wert ist»)", [opt(None, "NOT_PUBLISHED")], "BWS Live 05.–07.03.", {"kat": NE}),
}
def lieferform(f):
    if f not in ("PRÄSENZ", "ONLINE LIVE"): return dict(evidenceTier="UNKNOWN", structure="UNKNOWN", channels=[], variants=[], scheduleSummary="", temporalSummary="", sourceText="", materialisationStatus="NEEDS_DELIVERY_REVIEW")
    c = ["IN_PERSON"] if f == "PRÄSENZ" else ["REMOTE"]; s = "UNKNOWN" if f == "PRÄSENZ" else "SYNCHRONOUS"
    return dict(evidenceTier="PROVISIONAL", structure="SINGLE_CHANNEL", channels=c, variants=[dict(deliveryVariantId="A", attendanceChannels=c, temporalMode=s, scheduleMode="UNKNOWN", instructionFormats=[])], scheduleSummary="UNKNOWN", temporalSummary=s, sourceText="", materialisationStatus="PROVISIONAL_LEGACY_DERIVED")
FOK = {"J": "JOURNALISMUS", "M": "MEDIENPRAXIS", "G": "MANAGEMENT"}; SC = {"KERN": "KERN_E005", "PRAXIS": "PRAXIS_E005", "FREIE": "GESCHAEFT_FREIE_E180"}
REGEL = "Anmeldung offen, keine Beschränkung auf Wohnsitz, Mitgliedschaft, Arbeitgeber oder Förderung genannt (E321, für AT E351)"
UEB = T["https://www.apa-campus.at/de/c/workshops"]; aus, warn = [], []
def finde(k):
    w = [u for u in S if re.search(k.replace("?", r"(\?|$)") if k.endswith("?") else k, u)]
    if not w: raise SystemExit(f"keine Seite für {k}")
    return sorted(w, key=lambda u: (len(u.split("?")[0]), len(u)))[0]
AUF = [(c["key"], c, None) for c in rd("paket34/config/kurse_053.csv", **Q)] + [(k, None, h) for k, h in HAND.items()]
for k, c, h in AUF:
    u = finde(k); t = T[u]; z = {}
    if h: titel, text, fok, niv, art, sc, te, dauer, zeit, ptext, po, beleg, z = h
    else:
        fok, niv, art, sc = c["fokus"], c["niveau"], c["art"], c["scope"]; hh = re.sub(r"\s+", " ", S[u]["volltext"]["h1"] or "").strip(); titel = c["titel"] or re.sub(r" - ", " – ", re.sub(r"^\d{4,5} ", "", hh)); text = c["text"]
        if text in VOR:
            for w in VOR[text]["pruefwort"].split(","): warn += [] if w in (titel + " " + t).lower() else [f"{k}: Prüfwort {w} fehlt"]
            text = VOR[text]["beschreibung"]
        
        try: te, dauer, zeit, ptext, po, beleg = next(f for s, f in PARSER if s in u)(u)
        except (SystemExit, TypeError, IndexError, AssertionError, AttributeError) as e: warn.append(f"{k}: {type(e).__name__} {e}"); continue
    titel = titel.replace("ß", "ss")
    src = FJ if "fjum" in u else u; t = T[src]
    assert beleg in t, (k, beleg); te = [x if len(x) > 3 else (*x, None) for x in te if x[1] >= TAG]
    if not te and "termin" not in z: raise SystemExit(f"{k}: kein Termin ab {TAG}")
    p0 = t.find(beleg); zit = t[max(0, p0 - 30):p0 + len(beleg) + 70].strip(); zit = zit[zit.find(" ") + 1:zit.rfind(" ")] if p0 else zit[:zit.rfind(" ")]; assert zit in t and len(zit) > 8, (k, zit)
    if "ueb" in z: assert z["ueb"] in UEB, k; zit += f"»; Übersicht https://www.apa-campus.at/de/c/workshops: «{z['ueb']}"
    if "bel2" in z: v = next(w for w in T if z["bel2"] in T[w]); zit += f"»; {v}: «{z['bel2']}"
    O, on = [], False
    for x in te:
        a, b = orte(x[2].replace(" und ", " oder ") if x[2] else ""); on |= b; O += [q for q in a if q not in O]
    if z.get("ort") == "Online" or FORM.get(u, "") and FORM[u].startswith("ONLINE"): on = True
    hyb = bool(te) and all(" + " in (x[2] or "") for x in te)
    form = z.get("form") or FORM.get(u) or ("HYBRID" if hyb else "PRÄSENZ|ONLINE LIVE" if O and on else "PRÄSENZ" if O else "ONLINE LIVE" if on else NE)
    sich = ("MEHRERE_ORTE" if len(O) > 1 else "ORT_GENANNT") + ("_MIT_ONLINE" if on else "") if O else "NUR_ONLINE" if on else "NICHT_PUBLIZIERT"
    mehr = len({x[2] for x in te}) > 1; ot = lambda s: re.sub(r"(?i)live[ -]online( \d)?|Online", "online", " und ".join(orte(s)[0] + (["online"] if orte(s)[1] else [])) if " + " in s else " oder ".join(orte(s)[0] + (["online"] if orte(s)[1] else [])))
    lab = lambda x: (x[3] or ("Start " if z.get("start") else "") + spanne(x[0], x[1])) + (f" · {ot(x[2])}" if mehr and x[2] else "")
    te.sort(key=lambda x: x[:2]); d0 = D.date.fromisoformat(TAG)
    pa = max(d0 + D.timedelta(1), min([d0 + D.timedelta(180)] + ([D.date.fromisoformat(te[0][0]) - D.timedelta(21)] if te else [])))
    tt = z.get("termin") or lab(te[0]) + (f", {zeit}" if zeit else "") + (("; weiterer Termin " if len(te) == 2 else "; weitere Termine ") + ", ".join(lab(x) for x in te[1:]) if len(te) > 1 else "") + ("; weitere auf der Kursseite" if "atelier04" in u else "")
    if po is None: po = [opt(None, "NOT_PUBLISHED")]; ptext = NE; kat = NE
    else:
        g = [q for q in po if q["amountType"] == "EXACT" and q["billingBasis"] == "TOTAL"]
        kat = z.get("kat") or ("MEHRERE_TARIFE" if len(po) > 1 or po[0]["amountType"] == "RANGE" else "KOSTENLOS" if po[0]["amountType"] == "FREE" else NE if not g else "BIS_500" if g[0]["amount"] <= 500 else "501_2000" if g[0]["amount"] <= 2000 else "UEBER_2000")
    a = ANB["ANB-" + next(v for s, v in HOST.items() if s in u)]; ch = z.get("ch", True); pr = "PROGRAMM" if art == "P" else "KURS"; url = u if "vhskurs" in u or "goldegg" in u else u.split("?")[0]
    aus.append(dict(market="AT", id=f"AT-PROD-OFFER-{321 + len(aus)}", kohorte="NEU_053", anbieter=a["name"], anbieter_id=a["anbieter_id"], titel=titel, beschreibung=text, url=url, sprache="DE", niveau=niv or NE, fokus=FOK[fok], angebotsart_roh=pr, format=form, dauer=dauer if dauer and not dauer.startswith("0 ") else NE,
        termin_text=tt, start_datum=te[0][0] if te else NE, end_datum=te[0][1] if te and not z.get("start") else NE, durchfuehrungen=json.dumps([dict(startDate=x[0], endDate=x[1], label=lab(x)) for x in te], ensure_ascii=False) if len(te) > 1 else NE,
        ort_text=", ".join(O + (["online"] if on and O else [])) or ("Online" if on else NE), preis_text=ptext, preis_kategorie=kat, zugang_text=z.get("zugang") or "Öffentlich ausgeschrieben, Anmeldung beim Anbieter; keine Beschränkung auf der Kursseite gefunden.",
        geprueft_am=TAG, pruefen_ab=pa.isoformat(), release_herkunft="LAUF_053_AT_E355", country_roh="Österreich", preis_parser_status="AUTO_ACCEPT", preis_budgetfaehig="True", preis_optionen=json.dumps(po, ensure_ascii=False), sammelobjekt="NEIN", objektklasse="PROGRAMM" if art == "P" else "STABLE_OFFER",
        objektklasse_regel=f"offerType {pr}", release_markt="AT", anbieter_land=a["sitzland"], anbieter_land_beleg="Sitzland der Anbieter-Tabelle (E118)" if a["sitzland"] == "AT" else NE, durchfuehrungsort_land="AT" if O else NE, durchfuehrungsort_sicherheit=sich,
        ch_zugang="JA" if ch else NE, ch_zugang_regel=REGEL if ch else NE, url_identitaet="EINDEUTIG", dedupe_status="EINDEUTIG", lieferform_json=json.dumps(lieferform(form), ensure_ascii=False), beta_sichtbar="JA", herkunft="ANBIETERSEITE_P34", register_id="E355",
        quelle=f"{src} (Runner-Abruf {TAG}, Lauf {LAUF[src]}): «{zit}»", url_status="OK", url_geprueft_am=TAG, scope_code=SC[sc], scope_begruendung="", dedupe_freigabe="", url_geteilt="", ursprung="P34 AT Lauf 053"))
# Dublettenschutz: gleiche Kursnummer der Anbieterseite schon im Master (Altangebot mit anderer Adressform)
def code(u): q = re.search(r"KB\d+|/kurs/\d+x?|knr=[\d.]+|-\d{5}$|/D\d\d-\d+", u); return q and (U.urlparse(u).netloc, q[0])
ALT = {code(x["url"]): x["id"] for x in rd("paket3/out/master_3818_aktuell.csv") if x["market"] == "AT" and x["kohorte"] != "NEU_053" and code(x["url"])}
warn += [f"{x['id']} {x['titel']}: schon im Master als {ALT[code(x['url'])]}" for x in aus if code(x["url"]) in ALT]
if warn: raise SystemExit("\n".join(warn))
with open(R / "eingang/053_20270101_neue_angebote.csv", "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(aus[0]), lineterminator="\n"); w.writeheader(); w.writerows(aus)
print(len(aus), "Angebote")
