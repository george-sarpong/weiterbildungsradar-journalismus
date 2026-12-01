"""P33 §4 «Zusammenführen»: Funde der Such-Agenten (paket33/arbeit/funde_*.csv) normalisieren und mit der Anbieter-Tabelle
(paket3/out/anbieter_aktuell.csv) und der Kernliste DE abgleichen. Abgleich über normalisierten Namen (inkl. Schreibweisen)
und über die Domain (Kursübersicht der Kernliste, Kurslinks im Master). Schreibt nichts in Master, Eingang oder daten/.
Aufruf (aus claude-work/): python3 -I paket33/scripts/zusammenfuehren.py <Lauf, z. B. 046> [Wege, z. B. W0,W1-V3]
Ausgabe: paket33/arbeit/kandidaten_<Lauf>.csv (eine Zeile je Kandidat) und Kennzahlen je Weg auf stdout (Wiederfundquote)."""
import csv, json, pathlib, re, sys, unicodedata, urllib.parse
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
A = R / "paket33/arbeit"
KOPF_F = ["name", "adresse", "fundweg", "quelle_url", "zitat", "kategorie", "hinweis"]
STOPP = {"gmbh", "ggmbh", "e", "v", "ev", "ag", "mbh", "co", "kg", "und", "der", "die", "das", "für", "fuer", "the", "of", "gemeinnützige"}
# Plattformen, deren Domain nichts über den Anbieter sagt (kein Abgleich über die Domain)
PLATTFORM = {"hochschulkompass.de", "zfu.de", "mein-now.de", "bpb.de", "djv.de", "linkedin.com", "facebook.com", "instagram.com",
             "eventbrite.de", "eventbrite.com", "xing.com", "youtube.com", "google.com", "drive.google.com"}


def norm_name(s):
    s = unicodedata.normalize("NFKC", s or "").casefold().replace("ß", "ss")
    w = [x for x in re.sub(r"[\W_]+", " ", s).split() if x not in STOPP]
    return " ".join(w)


def domain(u):
    u = (u or "").strip()
    if not re.match(r"https?://", u): return ""
    h = urllib.parse.urlsplit(u).netloc.lower().split(":")[0]
    h = re.sub(r"^www\d?\.", "", h)
    teile = h.split(".")
    # Registrierbare Domain (vereinfacht: letzte zwei Teile; .co.uk u. ä. kommen hier nicht vor)
    return ".".join(teile[-2:]) if len(teile) >= 2 else h


def lade_bestand():
    an = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket3/out/anbieter_aktuell.csv", encoding="utf-8"))}
    kl = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket3/out/kernliste_aktuell.csv", encoding="utf-8")) if z["markt"] == "DE"}
    nach_name, nach_dom = {}, {}
    for i, z in an.items():
        for s in [z["name"]] + json.loads(z["schreibweisen"] or "[]"):
            n = norm_name(s)
            if n: nach_name.setdefault(n, set()).add(i)
    for i, z in kl.items():
        d = domain(z["kursuebersicht"])
        if d and d not in PLATTFORM: nach_dom.setdefault(d, set()).add(i)
    for z in csv.DictReader(open(R / "paket3/out/master_3818_aktuell.csv", encoding="utf-8")):
        d = domain(z["url"]); i = z.get("anbieter_id", "")
        if d and i and d not in PLATTFORM: nach_dom.setdefault(d, set()).add(i)
    return an, kl, nach_name, nach_dom


def lies_funde(wege=None):
    zeilen = []
    for p in sorted(A.glob("funde_*.csv")):
        weg = p.stem[len("funde_"):]
        if wege and weg not in wege: continue
        with open(p, encoding="utf-8", newline="") as f:
            r = csv.DictReader(f)
            fehlt = [k for k in KOPF_F if k not in (r.fieldnames or [])]
            if fehlt: sys.exit(f"ABBRUCH: {p.name} ohne Spalten {fehlt}")
            for n, z in enumerate(r, 2):
                if not (z.get("name") or "").strip(): continue
                z = {k: (z.get(k) or "").strip() for k in KOPF_F}; z["datei"] = f"{p.name}:{n}"; z["weg"] = weg
                zeilen.append(z)
    return zeilen


def main():
    lauf = sys.argv[1] if len(sys.argv) > 1 else "046"
    wege = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    an, kl, nach_name, nach_dom = lade_bestand()
    funde = lies_funde(wege)
    # Domains, unter denen mehr als 3 verschiedene Namen stehen, sind Verzeichnisse oder Portale (z. B. daad.de) → kein Abgleich über die Domain
    namen_je_dom = {}
    for z in funde: namen_je_dom.setdefault(domain(z["adresse"]), set()).add(norm_name(z["name"]))
    PLATTFORM.update(d for d, ns in namen_je_dom.items() if d and len(ns) > 3)
    gruppen = {}   # Schlüssel: Anbieter-ID (bekannt) oder «D:<domain>» oder «N:<name>»
    for z in funde:
        n, d = norm_name(z["name"]), domain(z["adresse"])
        ids = set(nach_name.get(n, set()))
        if not ids and d and d not in PLATTFORM: ids = set(nach_dom.get(d, set()))
        m = re.search(r"BEKANNT (ANB-\d{4})", z["hinweis"])
        if m and not ids and m.group(1) in an: ids = {m.group(1)}
        if len(ids) == 1: key = next(iter(ids))
        elif len(ids) > 1: key = "MEHRDEUTIG:" + ",".join(sorted(ids))
        elif d and d not in PLATTFORM: key = "D:" + d
        else: key = "N:" + n
        z["schluessel"] = key; gruppen.setdefault(key, []).append(z)
    # Neue Domain-Gruppen mit gleichem Namen zusammenlegen
    aus = []
    for key, zs in sorted(gruppen.items()):
        bek = key if key.startswith("ANB-") else ""
        aus.append({"schluessel": key, "anbieter_id": bek, "in_kernliste_de": "JA" if bek in kl else ("" if not bek else "NEIN"),
                    "kernliste_status": kl[bek]["status"] if bek in kl else "", "name": zs[0]["name"],
                    "name_bestand": an[bek]["name"] if bek else "", "adressen": " | ".join(dict.fromkeys(z["adresse"] for z in zs if z["adresse"])),
                    "fundwege": ",".join(sorted({z["weg"] for z in zs})), "kategorien": ",".join(sorted({z["kategorie"] for z in zs if z["kategorie"]})),
                    "hinweise": " || ".join(dict.fromkeys(z["hinweis"] for z in zs if z["hinweis"]))[:1500],
                    "belege": json.dumps([{"quelle_url": z["quelle_url"], "zitat": z["zitat"], "datei": z["datei"]} for z in zs], ensure_ascii=False)})
    ziel = A / f"kandidaten_{lauf}.csv"
    with open(ziel, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(aus[0].keys()) if aus else ["schluessel"]); w.writeheader(); w.writerows(aus)
    # Kennzahlen je Weg
    print(f"Funde {len(funde)} Zeilen, {len(aus)} Kandidaten → {ziel.relative_to(R)}")
    print(f"  bekannt in Kernliste DE: {sum(1 for x in aus if x['in_kernliste_de'] == 'JA')}; bekannt nur Anbieter-Tabelle: "
          f"{sum(1 for x in aus if x['in_kernliste_de'] == 'NEIN')}; neu: {sum(1 for x in aus if not x['anbieter_id'] and not x['schluessel'].startswith('MEHRDEUTIG'))}; "
          f"mehrdeutig: {sum(1 for x in aus if x['schluessel'].startswith('MEHRDEUTIG'))}")
    for weg in sorted({z["weg"] for z in funde}):
        ks = {z["schluessel"] for z in funde if z["weg"] == weg}
        bek = sum(1 for k in ks if k in kl)
        print(f"  {weg}: {len(ks)} Kandidaten, davon schon in Kernliste DE {bek} ({100 * bek / len(ks):.0f} %)")


if __name__ == "__main__":
    main()
