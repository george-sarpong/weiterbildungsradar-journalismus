"""Paket 33 (SPEZIFIKATION_PAKET33_20261130.md §3 Schritte 5–7): erzeugt Lauf 046 aus den Prüfungen der Prüf-Agenten
(paket33/arbeit/pruefung_*.csv, fünf Fragen je Kandidat; Zitate per «stapel.py zitate» gegen den Runner-Text geprüft, Fundseite
je Zitat in zitate_046.csv) und den Kandidaten (paket33/arbeit/kandidaten_046.csv). Basis: paket33/config/anbieter_vor_046.csv und
kernliste_vor_046.csv (Stand nach Lauf 045), damit der Lauf wiederholbar ist (K02). Master unverändert.
Fassung 2 nach der Gegenprüfung 046 (paket33/arbeit/gegenpruefung_046.md, B1–B6, H1–H10).

Bestand (Kernliste DE, Nachprüfung nach E331 und E333, K10), Änderung nur wenn Bestand JA und keine Owner-Frage (B1, H10):
- NICHT_AUFGENOMMEN/NUR_AUSBILDUNG mit belegter Weiterbildung (E331) und Medienbezug, Jahr 2025–2027 im Zitat → AUFGENOMMEN
- Kursübersicht «nicht erfasst» → Adresse aus der Prüfung, nur auf eigener Domain (H6)
- belegte Beschränkung aller Weiterbildungen (E333) → Owner-Frage im Prüfblatt (B2), keine Änderung
Kandidaten: Entscheid je Prüfung (entscheid()); Owner-Frage → PRUEFEN; dann Zusammenlegen je Anbieter (B3): gleiche eigene
Domain oder gleicher Name = derselbe Anbieter; Bestand geht vor; im Lauf gewinnt der beste Status, der Rest ist Dublette.
Sitzland neuer Anbieter: Fundstelle Sitz DE aus der Prüfung (H1), sonst Domain-Endung .de der eigenen Kursübersicht (F1, B4), sonst «nicht erfasst».
Aufruf (aus claude-work/): python3 -I paket33/scripts/lauf_046.py   → eingang/046_20261201_{anbieter,kernliste}.csv, paket33/arbeit/ergebnis_046.csv"""
import csv, glob, json, pathlib, re, sys, urllib.parse
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "paket33/scripts"))
import eingang as E  # noqa: E402
import zusammenfuehren as Z  # noqa: E402

NE = E.NE; LAUF = "046_20261201"; H, REG = "RECHERCHE_P33", "E336"; ABRUF = "Runner-Abruf 01.12.2026 (Lauf 46599994464)"
TYPEN = E.CODES_L["typ"]; BEZUG = E.CODES_L["bezug"]
JAHR = re.compile(r"\b20(?:25|26|27)\b|\b(?:25|26|27)/(?:26|27|28)\b")
PORTALE = {"daad.de", "mein-now.de", "zfu.de", "bpb.de", "studycheck.de", "studysmarter.de", "aubi-plus.de", "turi2.de", "mystipendium.de",
           "claude.ai", "linkedin.com", "facebook.com", "instagram.com", "xing.com", "youtube.com", "eventbrite.de", "eventbrite.com"}
RANG = {"AUFGENOMMEN": 0, "PRUEFEN": 1, "NICHT_AUFGENOMMEN": 2}


def tokens(name):
    roh = [x for x in __import__("re").sub(r"[\W_]+", " ", (name or "").casefold()).split()]
    w = Z.norm_name(name).split()
    um = lambda s: s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    tk = {x for x in w if len(x) >= 3} | {um(x) for x in w if len(x) >= 3}
    return tk, {"".join(x[0] for x in w if x), "".join(x[0] for x in roh if x)}


def eigene_domain(url, name):
    """B4/H6/N1: Domain gehört zum Anbieter, wenn **jeder** Domain-Teil (ab 3 Zeichen) zum Namen passt: Wort (auch mit
    Umlaut-Umschrift), Wortanfang oder Teil der Initialen; Portale nie."""
    d = Z.domain(url)
    if not d or d in PORTALE: return ""
    teile = [t for t in re.split(r"[-.]", d.rsplit(".", 1)[0]) if len(t) >= 3]
    tk, ini = tokens(name)
    passt = lambda t: t in tk or any(len(x) >= 4 and (x.startswith(t) or t.startswith(x) or (len(x) >= 6 and x in t)) for x in tk) or any(t in i for i in ini)
    return d if teile and all(passt(t) for t in teile) else ""


def lies():
    P = {}
    for d in sorted(glob.glob(str(R / "paket33/arbeit/pruefung_*.csv"))):
        for z in csv.DictReader(open(d, encoding="utf-8")):
            if z["kid"] in P: sys.exit(f"ABBRUCH: {z['kid']} doppelt")
            P[z["kid"]] = {k: (v or "").strip() for k, v in z.items()}
    zit = {}
    for z in csv.DictReader(open(R / "paket33/arbeit/zitate_046.csv", encoding="utf-8")):
        if z["gefunden"] != "JA": sys.exit(f"ABBRUCH: Zitat {z['kid']} {z['feld']} nicht im Seitentext")
        zit[(z["kid"], z["feld"])] = z["url"]
    return P, zit


def quelle(p, zit, *felder):
    f = next((f for f in felder if p.get(f, "")), "")
    url = zit.get((p["kid"], f)) or p["beleg_url"]   # H3: Seite, auf der das Zitat steht
    return f"{ABRUF}, {url}" + (f": «{p[f][:200]}»" if f else "")


def entscheid(p):
    """(Status, Grund, Zitatfeld, Frage). Reihenfolge: erloschen, Owner-Frage (B1), intern, Zugang (B2), Ausbildung, Scope, Jahr (B5)."""
    wb, sc, zu = p["weiterbildung"], p["scope"], p["zugang"]
    jahr = any(JAHR.search(p[f]) for f in ("zitat_weiterbildung", "zitat_scope", "zitat_zugang"))
    if p["bestand"] == "NEIN" and p["zitat_weiterbildung"]: return "NICHT_AUFGENOMMEN", "ERLOSCHEN", "zitat_weiterbildung", ""
    if p["frage_owner"]: return "PRUEFEN", "", "zitat_weiterbildung", p["frage_owner"]
    if wb == "NUR_INTERN" and p["zitat_weiterbildung"]: return "NICHT_AUFGENOMMEN", "NUR_INTERN", "zitat_weiterbildung", ""
    if zu == "BESCHRAENKT_ALLE" and p["zitat_zugang"]:
        return "PRUEFEN", "", "zitat_zugang", f"Zugang: «{p['zitat_zugang'][:160]}» – reicht das für «kein Zugang aus der Schweiz» (E333)?"
    if wb == "NUR_AUSBILDUNG" and p["zitat_weiterbildung"]: return "NICHT_AUFGENOMMEN", "NUR_AUSBILDUNG", "zitat_weiterbildung", ""
    if sc.startswith("OUT") and p["zitat_scope"]: return "NICHT_AUFGENOMMEN", "AUSSERHALB_SCOPE", "zitat_scope", ""
    if sc == "PRUEFEN_WISSENSCHAFT" and wb == "JA":   # H7, E332: Wissenschaft ohne Praxisteil → Prüfblatt
        return "PRUEFEN", "", "zitat_scope", f"Medien-/Kommunikationswissenschaft ohne klaren Praxisteil («{p['zitat_scope'][:120]}») – aufnehmen?"
    if wb == "JA" and sc == "JA" and p["zitat_weiterbildung"]:
        if jahr: return "AUFGENOMMEN", "", "zitat_weiterbildung", ""
        return "PRUEFEN", "", "zitat_weiterbildung", "Weiterbildung belegt, aber kein Jahr 2025–2027 im Zitat (z. B. Beginn jederzeit) – aufnehmen?"
    if wb == "NEIN" and sc == "JA" and p["zitat_weiterbildung"]: return "NICHT_AUFGENOMMEN", "KEIN_PASSENDER_KURS", "zitat_weiterbildung", ""
    return None, "", "", ""


def main():
    P, zit = lies()
    A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/anbieter_vor_046.csv", encoding="utf-8"))}
    K = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/kernliste_vor_046.csv", encoding="utf-8")) if z["markt"] == "DE"}
    kand = {"K:" + z["schluessel"]: z for z in csv.DictReader(open(R / "paket33/arbeit/kandidaten_046.csv", encoding="utf-8"))}
    belegt = {}
    for i, z in A.items():
        for s in json.loads(z["schreibweisen"]): belegt[E.norm_text(s)] = i
    dom_bestand = {}   # eigene Domains des Bestands (Kursübersicht oder Prüfseite)
    for i, z in sorted(K.items()):
        for u in (z["kursuebersicht"], P.get("B:" + i, {}).get("kursuebersicht", ""), P.get("B:" + i, {}).get("beleg_url", "")):
            d = eigene_domain(u, A[i]["name"])
            if d: dom_bestand.setdefault(d, i)
    an, kl, erg = [], [], []
    leer = {"weiterbildung": "", "scope": "", "zugang": "", "frage_owner": "", "bemerkung": ""}
    # 1. Bestand
    for i in sorted(K):
        z = K[i]; p = P.get("B:" + i)
        base = {"kid": "B:" + i, "anbieter_id": i, "name": A[i]["name"], "art": "BESTAND", "status_vorher": f"{z['status']} {z['status_grund']}".strip()}
        if p is None: erg.append({**base, **leer, "ergebnis": "nicht nachgeprüft: keine Adresse (Lauf 047)"}); continue
        aend, frage = [], p["frage_owner"]
        jahr = any(JAHR.search(p[f]) for f in ("zitat_weiterbildung", "zitat_scope"))
        sicher = p["bestand"] == "JA" and not frage
        if sicher and z["status_grund"] == "NUR_AUSBILDUNG" and p["weiterbildung"] == "JA" and p["scope"] == "JA" and p["zugang"] != "BESCHRAENKT_ALLE" and jahr:
            q = quelle(p, zit, "zitat_scope", "zitat_weiterbildung")
            kl += [["DE", i, "status", "NICHT_AUFGENOMMEN", "AUFGENOMMEN", H, "E331", q, "P33 Bestand E331"],
                   ["DE", i, "status_grund", "NUR_AUSBILDUNG", "", H, "E331", q, "P33 Bestand E331"]]; aend.append("AUFGENOMMEN (E331)")
        if z["status"] == "AUFGENOMMEN" and p["zugang"] == "BESCHRAENKT_ALLE" and p["zitat_zugang"] and not frage:
            frage = f"Zugang: «{p['zitat_zugang'][:160]}» – reicht das für «kein Zugang aus der Schweiz» (E333)?"
        ku = p["kursuebersicht"]
        if p["bestand"] == "JA" and z["kursuebersicht"] == NE and eigene_domain(ku, A[i]["name"]):
            kl.append(["DE", i, "kursuebersicht", NE, ku, H, REG, quelle(p, zit, "zitat_weiterbildung", "zitat_scope"), "P33 Bestand Kursübersicht"]); aend.append("Kursübersicht")
        erg.append({**base, **{k: p[k] for k in ("weiterbildung", "scope", "zugang", "bemerkung")}, "frage_owner": frage,
                    "ergebnis": "; ".join(aend) or ("Owner-Frage, unverändert" if frage else "unverändert")})
    # 2. Kandidaten: Entscheid je Prüfung
    ents = []
    for kid in sorted(x for x in P if x.startswith("K:")):
        p = P[kid]; k = kand[kid]; status, grund, zfeld, frage = entscheid(p)
        bu = zit.get((kid, "zitat_weiterbildung")) or p["beleg_url"]
        if status == "AUFGENOMMEN" and not eigene_domain(bu, k["name"]):   # N1/B5: Kursbeleg muss auf der eigenen Website stehen
            status, frage = "PRUEFEN", f"Kursbeleg nur auf fremder Seite ({Z.domain(bu)}), eigene Seite nicht lesbar – aufnehmen?"
        typ = p["typ"] if p["typ"] in TYPEN else next((c for c in k["kategorien"].split(",") if c in TYPEN), "")
        bezug = "ALLGEMEIN" if typ == "KAMMER" else p["bezug"]
        ku = next((u for u in (p["kursuebersicht"], p["beleg_url"]) if eigene_domain(u, k["name"])), "")
        dom = eigene_domain(ku, k["name"]) if ku else ""
        base = {"kid": kid, "name": k["name"], "art": "KANDIDAT", "status_vorher": "", **{x: p[x] for x in ("weiterbildung", "scope", "zugang", "bemerkung")}, "frage_owner": frage}
        if status is None or typ == "" or bezug not in BEZUG:
            erg.append({**base, "anbieter_id": "", "ergebnis": "offen (Lauf 047): " + ("keine Entscheidungsgrundlage" if status is None else "Typ/Bezug unklar")}); continue
        if p["sitzland"] not in ("DE", NE):
            erg.append({**base, "anbieter_id": "", "ergebnis": f"kein Eintrag: Sitz {p['sitzland']}"}); continue
        bek = k["anbieter_id"] if k["anbieter_id"] in A and A[k["anbieter_id"]]["sitzland"] in ("DE", NE) else ""
        n = E.norm_text(k["name"])
        if not bek and n in belegt and A[belegt[n]]["sitzland"] in ("DE", NE): bek = belegt[n]
        if not bek and dom in dom_bestand: bek = dom_bestand[dom]   # B3: gleiche eigene Domain wie ein Bestandseintrag
        if not bek and n in belegt:
            erg.append({**base, "anbieter_id": belegt[n], "ergebnis": "offen (Lauf 047): Name schon bei Anbieter ausserhalb DE"}); continue
        if not bek and k["schluessel"].startswith("MEHRDEUTIG"):
            erg.append({**base, "anbieter_id": "", "ergebnis": "offen (Lauf 047): mehrdeutiger Abgleich " + k["schluessel"]}); continue
        if bek in K:
            erg.append({**base, "anbieter_id": bek, "ergebnis": f"schon in Kernliste DE ({bek}, über Bestand geprüft)"}); continue
        ents.append({"p": p, "k": k, "base": base, "status": status, "grund": grund, "zfeld": zfeld, "typ": typ, "bezug": bezug,
                     "ku": ku, "dom": dom, "bek": bek, "gruppe": bek or ("D:" + dom if dom else "N:" + Z.norm_name(k["name"]))})
    # 3. Zusammenlegen je Anbieter (B3, H8): bester Status gewinnt, Rest = Dublette
    gruppen = {}
    for e in ents: gruppen.setdefault(e["gruppe"], []).append(e)
    nxt = max(int(i[4:]) for i in A) + 1
    for g in sorted(gruppen):
        es = sorted(gruppen[g], key=lambda e: (RANG[e["status"]], e["base"]["kid"]))
        e, rest = es[0], es[1:]; p, k = e["p"], e["k"]
        q = quelle(p, zit, e["zfeld"], "zitat_weiterbildung", "zitat_scope")
        if e["bek"]: i = e["bek"]
        else:
            i = f"ANB-{nxt:04d}"; nxt += 1; belegt[E.norm_text(k["name"])] = i
            an.append([i, "name", "(neu)", k["name"], H, REG, q, "P33 neu"])
            if p["sitzland"] == "DE" and p["zitat_sitz"]:
                qs = quelle(p, zit, "zitat_sitz")
                an += [[i, "sitzland", "(neu)", "DE", H, REG, qs, "P33 neu"],
                       [i, "sitzland_beleg", "(neu)", f"Fundstelle Sitz laut Prüfung (Impressum, Kontakt oder Fusszeile): «{p['zitat_sitz'][:150]}»", H, REG, qs, "P33 neu"]]
            elif e["dom"].endswith(".de"):
                an += [[i, "sitzland", "(neu)", "DE", "DOMAIN_P32", "E322", q, "P33 neu"],
                       [i, "sitzland_beleg", "(neu)", f"Domain-Endung .de der Kursübersicht {urllib.parse.urlsplit(e['ku']).hostname} (F1, E322)", "DOMAIN_P32", "E322", q, "P33 neu"]]
            else: an.append([i, "sitzland", "(neu)", NE, H, REG, q, "P33 neu"])
        reg = {"NUR_AUSBILDUNG": "E331"}.get(e["grund"], REG)
        for f, v in (("typ", e["typ"]), ("bezug", e["bezug"]), ("status", e["status"])): kl.append(["DE", i, f, "(neu)", v, H, reg, q, "P33 Kandidat"])
        if e["grund"]: kl.append(["DE", i, "status_grund", "(neu)", e["grund"], H, reg, q, "P33 Kandidat"])
        if e["ku"]: kl.append(["DE", i, "kursuebersicht", "(neu)", e["ku"], H, REG, q, "P33 Kandidat"])
        erg.append({**e["base"], "anbieter_id": i, "ergebnis": f"{e['status']} {e['grund']}".strip()})
        for r in rest: erg.append({**r["base"], "anbieter_id": i, "ergebnis": f"Dublette von {e['base']['kid']} ({i})"})
    # 4. Vollständigkeit (K10, K11): Kandidaten ohne Prüfung
    ohne = {z["kid"]: z["grund"] for z in csv.DictReader(open(R / "paket33/arbeit/abruf_046_ohne_abruf.csv", encoding="utf-8"))}
    for kid, k in sorted(kand.items()):
        if k["in_kernliste_de"] == "JA" or kid in P: continue
        if kid in ohne and "nicht gesichtet" in k["hinweise"]: t = "offen (Lauf 047): Vorprüfung nur erster Kurstitel (B6)"
        elif kid in ohne: t = "kein Eintrag: " + ohne[kid] + ": " + k["hinweise"][:160]
        else: t = "offen (Lauf 047): keine eigene Adresse gefunden"
        erg.append({"kid": kid, "anbieter_id": k["anbieter_id"], "name": k["name"], "art": "KANDIDAT", "status_vorher": "", **leer, "ergebnis": t})
    for e in erg: e["fundwege"] = kand[e["kid"]]["fundwege"] if e["kid"] in kand else "BESTAND"
    erg.sort(key=lambda e: (e["art"], e["kid"]))
    for name, kopf, rows in ((f"{LAUF}_anbieter.csv", E.KOPF_A, an), (f"{LAUF}_kernliste.csv", E.KOPF_L, kl)):
        with open(R / "eingang" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(rows)
        print(f"OK eingang/{name}: {len(rows)} Zeilen")
    felder = ["kid", "anbieter_id", "name", "art", "fundwege", "status_vorher", "ergebnis", "weiterbildung", "scope", "zugang", "frage_owner", "bemerkung"]
    with open(R / "paket33/arbeit/ergebnis_046.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, lineterminator="\n"); w.writeheader(); w.writerows({k: e.get(k, "") for k in felder} for e in erg)
    from collections import Counter
    print("Ergebnis:", dict(Counter((e["art"][0], re.split(r" \(|:", e["ergebnis"])[0]) for e in erg)))


if __name__ == "__main__":
    main()
