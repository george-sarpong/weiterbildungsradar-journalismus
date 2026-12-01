"""P33 §4: Runner-Abruf vorbereiten, Lesestapel bauen, Zitate prüfen.

auftrag <Lauf>                 Kandidaten (paket33/arbeit/kandidaten_<Lauf>.csv, nur neue und mehrdeutige sowie bekannte mit Prüfbedarf)
                               und Bestand (Kernliste DE, alle 117) → pruefung/zusatz.txt (Zeilen «KID<TAB>URL», je Kandidat höchstens 4
                               Adressen) und pruefung/auftrag.txt; Zuordnung KID → Adressen in paket33/arbeit/abruf_<Lauf>_adressen.csv
stapel <Lauf> <abruf.jsonl> <Ziel> [Grösse]
                               Seitentexte je Kandidat bündeln, Stapel zu rund 25 Kandidaten (ausserhalb des Repos)
zitate <Lauf> <abruf.jsonl> [Extra-Ordner]
                               prüft jedes Zitat in paket33/arbeit/pruefung_NN.csv (Lauf 046) bzw. pruefung_<Lauf>_NN.csv wörtlich im Seitentext der Beleg-Adresse
                               (Runner-Text; bei quelle=WEBFETCH Textdatei im Extra-Ordner); schreibt paket33/arbeit/zitate_<Lauf>.csv"""
import csv, json, pathlib, re, sys, unicodedata
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
A = R / "paket33/arbeit"
OUT = re.compile(r"OUT_VORPRUEFUNG|OUT: Sitz|Sitz (AT|CH|NL)")


def urls(text):
    return [u.rstrip(").,;»") for u in re.findall(r"https?://[^\s|\"'<>]+", text or "")]


def auftrag(lauf):
    kand = list(csv.DictReader(open(A / f"kandidaten_{lauf}.csv", encoding="utf-8")))
    kl = [z for z in csv.DictReader(open(R / f"paket33/config/kernliste_vor_{lauf}.csv", encoding="utf-8")) if z["markt"] == "DE"]   # Stand vor dem Lauf
    best = {}
    for p in sorted(A.glob("bestand_B*.csv")):
        if "auftrag" in p.name: continue
        for z in csv.DictReader(open(p, encoding="utf-8")): best[z["anbieter_id"]] = z
    paare, zuordnung = [], []
    def add(kid, us):
        us = [u for u in dict.fromkeys(us) if u.startswith("http")][:4]
        for u in us: paare.append((kid, u)); zuordnung.append({"kid": kid, "url": u})
    # Bestand: alle 117 (E331/E333-Nachprüfung, K10)
    for z in kl:
        b = best.get(z["anbieter_id"], {})
        add("B:" + z["anbieter_id"], [z["kursuebersicht"], b.get("adresse", ""), b.get("quelle_url", "")] + urls(z["quelle"])[:1])
    # Kandidaten: alle ausser bekannten Kernliste-Einträgen (die laufen schon als Bestand) und Fällen, die schon die Suche
    # mit Beleg als OUT markiert hat (Sitz nicht DE, nur Bachelor, Vorprüfung OUT); Portal-Adressen (Verzeichnisse) nicht abrufen
    sys.path.insert(0, str(R / "paket33/scripts")); import zusammenfuehren as Z
    gef = {}
    for p in sorted(A.glob("adressen_R*.csv")):
        if "auftrag" in p.name: continue
        for z in csv.DictReader(open(p, encoding="utf-8")): gef[z["kid"]] = [z.get("adresse", ""), z.get("startseite", "")]
    portal = lambda u: Z.domain(u) in Z.PLATTFORM | {"daad.de", "mein-now.de", "zfu.de", "bpb.de", "studycheck.de", "studysmarter.de"}
    nicht = []
    for k in kand:
        if k["in_kernliste_de"] == "JA": continue
        kid = "K:" + k["schluessel"]
        if OUT.search(k["hinweise"]) and not re.search(r"PRUEFEN", k["hinweise"]): nicht.append(kid); continue
        bel = json.loads(k["belege"])
        add(kid, [u for u in gef.get(kid, []) + k["adressen"].split(" | ") + [b["quelle_url"] for b in bel] if u and not portal(u)])
    with open(A / f"abruf_{lauf}_ohne_abruf.csv", "w", encoding="utf-8", newline="") as f:   # Gegenprüfung H2: kid mit Komma
        w = csv.writer(f, lineterminator="\n"); w.writerow(["kid", "grund"]); w.writerows([x, "OUT laut Suche (Hinweis mit Beleg)"] for x in nicht)
    (R / "pruefung/zusatz.txt").write_text(f"# P33 Lauf {lauf}: Bestand Kernliste DE und Kandidaten (SPEZIFIKATION_PAKET33 §3 Schritt 6)\n"
                                           + "".join(f"{k}\t{u}\n" for k, u in paare), encoding="utf-8")
    with open(A / f"abruf_{lauf}_adressen.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kid", "url"]); w.writeheader(); w.writerows(zuordnung)
    print(f"OK {len(paare)} Adressen für {len({k for k, _ in paare})} Kandidaten → pruefung/zusatz.txt")


def lade_abruf(p):
    nach = {}
    for l in open(p, encoding="utf-8"):
        e = json.loads(l)
        if "url" in e: nach[e["url"]] = e
    return nach


def stapel(lauf, abruf, ziel, groesse=25):
    nach = lade_abruf(abruf); ziel = pathlib.Path(ziel); ziel.mkdir(parents=True, exist_ok=True)
    if str(ziel.resolve()).startswith(str(R.parent.resolve())): sys.exit("ABBRUCH: Ziel im Repo")
    zu = {}
    for z in csv.DictReader(open(A / f"abruf_{lauf}_adressen.csv", encoding="utf-8")): zu.setdefault(z["kid"], []).append(z["url"])
    kand = {"K:" + k["schluessel"]: k for k in csv.DictReader(open(A / f"kandidaten_{lauf}.csv", encoding="utf-8"))}
    an = {z["anbieter_id"]: z["name"] for z in csv.DictReader(open(R / "paket3/out/anbieter_aktuell.csv", encoding="utf-8"))}
    kl = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket3/out/kernliste_aktuell.csv", encoding="utf-8")) if z["markt"] == "DE"}
    eintraege = []
    for kid, us in zu.items():
        seiten = []
        for u in us:
            e = nach.get(u, {}); vt = e.get("volltext") or {}
            seiten.append({"url": u, "http": e.get("status"), "fehler": e.get("fehler"), "titel": vt.get("titel"), "text": vt.get("text") or ""})
        if kid.startswith("B:"):
            i = kid[2:]; z = kl[i]
            info = {"name": an[i], "hinweise": f"Bestand Kernliste DE: {z['typ']}, {z['status']} {z['status_grund']}".strip()}
        else:
            k = kand[kid]; info = {"name": k["name"], "hinweise": k["hinweise"]}
        eintraege.append({"kid": kid, **info, "seiten": seiten})
    n = 0
    for s in range(0, len(eintraege), groesse):
        n += 1
        with open(ziel / f"stapel_{n:02d}.jsonl", "w", encoding="utf-8") as f:
            for e in eintraege[s:s + groesse]: f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"OK {len(eintraege)} Kandidaten in {n} Stapeln → {ziel}")


def norm(s):
    s = unicodedata.normalize("NFKC", s or "").replace("­", "").replace("​", "")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("„", '"').replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip()


def zitate(lauf, abruf, extra=None):
    nach = lade_abruf(abruf)
    zu = {}
    for z in csv.DictReader(open(A / f"abruf_{lauf}_adressen.csv", encoding="utf-8")): zu.setdefault(z["kid"], []).append(z["url"])
    aus, fehler = [], 0
    muster = "pruefung_[0-9][0-9].csv" if lauf == "046" else f"pruefung_{lauf}_*.csv"   # Lauf 047: eigene Prüfdateien
    for p in sorted(A.glob(muster)):
        for z in csv.DictReader(open(p, encoding="utf-8")):
            if z["quelle"] == "WEBFETCH" and extra:
                tp = pathlib.Path(extra) / (re.sub(r"[^A-Za-z0-9]+", "_", z["beleg_url"])[:150] + ".txt")
                texte = [tp.read_text(encoding="utf-8")] if tp.exists() else []
            else:
                texte = None
            seiten = [(u, norm(((nach.get(u, {}).get("volltext") or {}).get("titel") or "") + " " + ((nach.get(u, {}).get("volltext") or {}).get("text") or "")))
                      for u in ([z["beleg_url"]] if z["beleg_url"] in zu.get(z["kid"], []) else []) + [u for u in zu.get(z["kid"], []) if u != z["beleg_url"]]]
            for feld in ("zitat_weiterbildung", "zitat_scope", "zitat_zugang", "zitat_sitz"):
                q = norm(z.get(feld, ""))
                if not q: continue
                url = next((u for u, s in seiten if q in s or q.rstrip(" .…") in s), "")   # Gegenprüfung H3: Fundseite je Zitat
                fehler += not url
                aus.append({"datei": p.name, "kid": z["kid"], "feld": feld, "gefunden": "JA" if url else "NEIN", "url": url, "zitat": z[feld][:200]})
    with open(A / f"zitate_{lauf}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["datei", "kid", "feld", "gefunden", "url", "zitat"]); w.writeheader(); w.writerows(aus)
    print(f"Zitate {len(aus)}, nicht gefunden {fehler} → paket33/arbeit/zitate_{lauf}.csv")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "auftrag": auftrag(a[1])
    elif a and a[0] == "stapel": stapel(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 25)
    elif a and a[0] == "zitate": zitate(a[1], a[2], a[3] if len(a) > 3 else None)
    else: sys.exit(__doc__)
