"""P33 Lauf 047 (SPEZIFIKATION_PAKET33 §3 Schritt 8, STAND_P33_LAUF046 §4): Kandidatenliste und Runner-Auftrag bauen.
1. Funde der Wege W2a–W2d, W3, W4, W5, W6, W7, K08 (paket33/arbeit/funde_*.csv) wie in Lauf 046 zusammenführen
   (zusammenfuehren.py, Abgleich mit Anbieter-Tabelle und Kernliste nach Lauf 046) → kandidaten_047.csv.
2. Offene Fälle aus Lauf 046 (offen_047_A*.csv mit den Adressen der Adress-Agenten adressen_047_A*.csv) dazunehmen;
   gleicher Schlüssel = derselbe Kandidat (Fundwege und Adressen vereinigt).
   Wo die Adress-Agenten nichts fanden (WebFetch lud nur Adressen aus Suchtreffern, «PROVENANCE_REQUIRED»), gilt die aus dem
   Namen abgeleitete Startseite (domainvermutung_047.csv, Festlegung Claude); ob sie dem Anbieter gehört, prüfen Prüf-Agent und
   eigene_domain() wie in Lauf 046.
3. Runde 1: pruefung/zusatz.txt (je Kandidat höchstens 4 Adressen, keine Portale) und pruefung/auftrag.txt; Zuordnung KID →
   Adressen in abruf_047_adressen_r1.csv; Kandidaten ohne Abruf mit Grund in abruf_047_ohne_abruf.csv.
4. Runde 2 (Aufruf mit «runde2 <Abruf Runde 1>»): je KID bis zu 3 Links derselben Domain aus den Seiten der Runde 1, deren
   Adresse oder Linktext auf Weiterbildung deutet (WORT), dazu Adressen von KID, die in Runde 1 fehlten (z. B. W3);
   Zuordnung in abruf_047_adressen_r2.csv; abruf_047_adressen.csv = Runde 1 + Runde 2.
Aufruf (aus claude-work/): python3 -I paket33/scripts/auftrag_047.py [runde2 <abruf_r1.jsonl>]"""
import csv, json, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
A = R / "paket33/arbeit"
sys.path.insert(0, str(R / "paket33/scripts"))
import zusammenfuehren as Z  # noqa: E402
import stapel as S  # noqa: E402

WEGE = ["W2a", "W2b", "W2c", "W2d", "W3", "W4", "W5", "W6", "W7", "K08"]
PORTAL = Z.PLATTFORM | {"daad.de", "mein-now.de", "zfu.de", "bpb.de", "studycheck.de", "studysmarter.de", "fernstudi.net", "kursfinder.de",
                        "claude.ai", "wis.ihk.de", "weiterbildung.de"}


def main(nur_neu=None):
    vorh = [w for w in WEGE if (A / f"funde_{w}.csv").exists()]
    subprocess.run([sys.executable, "-I", str(R / "paket33/scripts/zusammenfuehren.py"), "047", ",".join(vorh)], check=True, cwd=R)
    kp = A / "kandidaten_047.csv"
    kand = {z["schluessel"]: z for z in csv.DictReader(open(kp, encoding="utf-8"))}
    felder = list(next(iter(kand.values())).keys()) if kand else []
    alt = {"K:" + z["schluessel"]: z for z in csv.DictReader(open(A / "kandidaten_046.csv", encoding="utf-8"))}
    adr = {}
    for p in sorted(A.glob("adressen_047_A*.csv")):
        for z in csv.DictReader(open(p, encoding="utf-8")): adr[z["kid"]] = z
    offen = []
    for p in sorted(A.glob("offen_047_A*.csv")): offen += list(csv.DictReader(open(p, encoding="utf-8")))
    zusatz = {}   # kid → Adressen aus der Adresssuche 047
    verm = {z["kid"]: z["adresse"] for z in csv.DictReader(open(A / "domainvermutung_047.csv", encoding="utf-8"))}
    for o in offen:
        a = dict(adr.get(o["kid"], {})); us = [u.strip() for u in (a.get("adresse") or "").split("|") if u.strip()]
        if not us and o["kid"] in verm: us = [verm[o["kid"]]]; a["vermerk"] = (a.get("vermerk", "") + "; Startseite aus dem Namen abgeleitet (Runner)").lstrip("; ")
        if a.get("startseite", "").strip(): us.append(a["startseite"].strip())
        zusatz[o["kid"]] = (us, a.get("vermerk", ""))
        if o["kid"].startswith("B:"): continue
        key = o["kid"][2:]
        k = kand.get(key)
        if k is None:
            k0 = alt.get(o["kid"])
            if k0 is None:   # neuer Kandidat aus dem Prüfblatt (CeMIL)
                k0 = {f: "" for f in felder}; k0.update({"schluessel": key, "name": o["name"], "fundwege": o["fundwege"], "kategorien": "HOCHSCHULE",
                                                         "hinweise": o["hinweis"], "belege": "[]", "adressen": ""})
            k = {f: k0.get(f, "") for f in felder}
            kand[key] = k
        else:
            k["fundwege"] = ",".join(sorted(set(k["fundwege"].split(",")) | set((alt.get(o["kid"], {}).get("fundwege") or o["fundwege"]).split(","))))
            k["hinweise"] = (k["hinweise"] + " || " + (alt.get(o["kid"], {}).get("hinweise") or o["hinweis"]))[:1500]
            b0 = json.loads(alt.get(o["kid"], {}).get("belege") or "[]"); k["belege"] = json.dumps(json.loads(k["belege"]) + b0, ensure_ascii=False)
        k["hinweise"] = (k["hinweise"] + f" || Adresssuche 047: {zusatz[o['kid']][1]}")[:1500]
        k["adressen"] = " | ".join(dict.fromkeys(zusatz[o["kid"]][0] + [u for u in k["adressen"].split(" | ") if u]))
    with open(kp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, lineterminator="\n"); w.writeheader(); w.writerows(kand[k] for k in sorted(kand))
    # Auftrag
    paare, zuordnung, nicht = [], [], []
    def add(kid, us):
        us = [u for u in dict.fromkeys(us) if u.startswith("http") and Z.domain(u) not in PORTAL][:4]
        for u in us: paare.append((kid, u)); zuordnung.append({"kid": kid, "url": u})
        return bool(us)
    for o in offen:
        if o["kid"].startswith("B:"):
            if not add(o["kid"], zusatz[o["kid"]][0]): nicht.append([o["kid"], "keine Adresse in der Adresssuche 047: " + zusatz[o["kid"]][1]])
    for key in sorted(kand):
        k = kand[key]; kid = "K:" + key
        if k["in_kernliste_de"] == "JA": continue
        if S.OUT.search(k["hinweise"]) and not re.search(r"PRUEFEN", k["hinweise"]) and kid not in zusatz:
            nicht.append([kid, "OUT laut Suche (Hinweis mit Beleg)"]); continue
        bel = json.loads(k["belege"] or "[]")
        us = zusatz.get(kid, ([], ""))[0] + [u for u in k["adressen"].split(" | ") if u] + [b["quelle_url"] for b in bel]
        if not add(kid, us): nicht.append([kid, "keine eigene Adresse" + (": " + zusatz[kid][1] if kid in zusatz else "")])
    if nur_neu is not None:
        neu = [z for z in zuordnung if z["kid"] not in nur_neu]
        with open(A / "abruf_047_adressen_r1n.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["kid", "url"], lineterminator="\n"); w.writeheader(); w.writerows(neu)
        nicht_alt = {z["kid"]: z for z in csv.DictReader(open(A / "abruf_047_ohne_abruf.csv", encoding="utf-8"))}
        nicht = list(nicht_alt.values()) and [[z["kid"], z["grund"]] for z in nicht_alt.values()] + [x for x in nicht if x[0] not in nicht_alt]
        with open(A / "abruf_047_ohne_abruf.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(["kid", "grund"]); w.writerows(nicht)
        return
    with open(A / "abruf_047_ohne_abruf.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["kid", "grund"]); w.writerows(nicht)
    schreibe(paare, "Runde 1: Kandidaten W2–W7, K08, offene Fälle aus Lauf 046 und Nachprüfungen")
    with open(A / "abruf_047_adressen_r1.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kid", "url"], lineterminator="\n"); w.writeheader(); w.writerows(zuordnung)
    print(f"OK {len(kand)} Kandidaten (kandidaten_047.csv); {len(paare)} Adressen für {len({k for k, _ in paare})} KID → pruefung/zusatz.txt; ohne Abruf {len(nicht)}")


def schreibe(paare, text):
    (R / "pruefung/zusatz.txt").write_text(f"# P33 Lauf 047 {text} (SPEZIFIKATION_PAKET33 §3 Schritt 8)\n" + "".join(f"{k}\t{u}\n" for k, u in paare), encoding="utf-8")
    t = (R / "pruefung/auftrag.txt").read_text(encoding="utf-8").splitlines()
    t[0] = f"# P33 Lauf 047 01.12.2026 (SPEZIFIKATION_PAKET33 §3 Schritt 8): {text}; nur Zusatzadressen"
    (R / "pruefung/auftrag.txt").write_text("\n".join(t) + "\n", encoding="utf-8")


WORT = re.compile(r"weiterbild|seminar|kurs|workshop|lehrgang|fortbild|akademie|academy|master|zertifik|programm|fellowship|stipend|"
                  r"journalis|redaktion|veranstaltung|termine|events|bildung|studieng|training|angebot", re.I)


def runde2(abruf1):
    r1 = list(csv.DictReader(open(A / "abruf_047_adressen_r1.csv", encoding="utf-8")))
    nach = S.lade_abruf(abruf1); schon = {(z["kid"], z["url"]) for z in r1}
    paare, zuordnung = [], []
    je = {}
    for z in r1: je.setdefault(z["kid"], []).append(z["url"])
    for kid, us in sorted(je.items()):
        doms = {Z.domain(u) for u in us}; wahl = []
        for u in us:
            vt = (nach.get(u) or {}).get("volltext") or {}
            for l in vt.get("links") or []:
                lu, lt = (l[0] if l else ""), (l[1] if len(l) > 1 else "")
                lu = lu.split("#")[0]
                if not lu.startswith("http") or Z.domain(lu) not in doms or lu in us or lu in wahl or re.search(r"\.(pdf|jpg|png|zip|docx?)$", lu, re.I): continue
                if WORT.search(lu) or WORT.search(lt or ""): wahl.append(lu)
        for u in wahl[:3]:
            if (kid, u) not in schon: paare.append((kid, u)); zuordnung.append({"kid": kid, "url": u})
    # KID ohne Runde 1 (z. B. W3 nachgeliefert): Auftrag neu bauen und die neuen Adressen nehmen
    main(nur_neu=set(je))
    for z in csv.DictReader(open(A / "abruf_047_adressen_r1n.csv", encoding="utf-8")):
        paare.append((z["kid"], z["url"])); zuordnung.append(z)
    schreibe(paare, "Runde 2: Unterseiten aus Runde 1 und nachgelieferte Kandidaten")
    with open(A / "abruf_047_adressen_r2.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kid", "url"], lineterminator="\n"); w.writeheader(); w.writerows(zuordnung)
    with open(A / "abruf_047_adressen.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kid", "url"], lineterminator="\n"); w.writeheader(); w.writerows(r1 + zuordnung)
    print(f"OK Runde 2: {len(paare)} Adressen für {len({k for k, _ in paare})} KID → pruefung/zusatz.txt")


if __name__ == "__main__":
    if sys.argv[1:2] == ["runde2"]: runde2(sys.argv[2])
    else: main()
