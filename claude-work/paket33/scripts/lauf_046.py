"""Paket 33 (SPEZIFIKATION_PAKET33_20261130.md §3 Schritte 5–7): erzeugt Lauf 046 aus den Prüfungen der Prüf-Agenten
(paket33/arbeit/pruefung_*.csv, fünf Fragen je Kandidat, Zitate per stapel.py zitate gegen den Runner-Text geprüft) und
den Kandidaten (paket33/arbeit/kandidaten_046.csv). Basis: paket33/config/anbieter_vor_046.csv und kernliste_vor_046.csv
(Stand nach Lauf 045), damit der Lauf wiederholbar ist (K02). Master unverändert.

Bestand (Kernliste DE, Nachprüfung nach E331 und E333, K10):
- NICHT_AUFGENOMMEN/NUR_AUSBILDUNG mit belegter Weiterbildung (E331, z. B. Master) und Medienbezug → AUFGENOMMEN
- AUFGENOMMEN mit Beschränkung für alle Weiterbildungen (E333) → NICHT_AUFGENOMMEN/KEIN_CH_ZUGANG
- Kursübersicht «nicht erfasst» → Adresse aus der Prüfung
- übrige Befunde (Frage an den Owner, Weiterbildung NEIN/NUR_INTERN) → Prüfblatt, keine Änderung (E325)
Kandidaten (neu):
- AUFGENOMMEN: Weiterbildung JA, Scope JA, Zugang nicht BESCHRAENKT_ALLE, Bestand nicht NEIN, Typ und Bezug belegt, keine Owner-Frage
- PRUEFEN: Owner-Frage gestellt (Festlegung §2 «PRUEFEN nur mit Owner-Frage»), sonst nicht negativ
- NICHT_AUFGENOMMEN mit Grund: NUR_AUSBILDUNG, NUR_INTERN, KEIN_CH_ZUGANG, AUSSERHALB_SCOPE, KEIN_PASSENDER_KURS, ERLOSCHEN
- UNKLAR ohne Frage (meist keine Seite im Abruf) → kein Eintrag, Lauf 047
Sitzland neuer Anbieter: Impressum-Zitat DE (RECHERCHE_P33) vor Domain-Endung .de der Kursübersicht (F1, DOMAIN_P32); anderes Land → kein Eintrag.
Aufruf (aus claude-work/): python3 -I paket33/scripts/lauf_046.py   → eingang/046_20261201_{anbieter,kernliste}.csv, paket33/arbeit/ergebnis_046.csv"""
import csv, glob, json, pathlib, re, sys, urllib.parse
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "scripts"))
import eingang as E  # noqa: E402

NE = E.NE; LAUF = "046_20261201"; H, REG = "RECHERCHE_P33", "E336"
TYPEN = E.CODES_L["typ"]; BEZUG = E.CODES_L["bezug"]


def de_domain(u):
    h = urllib.parse.urlsplit(u).hostname if (u or "").startswith("http") else None
    return h if h and h.endswith(".de") else None


def quelle(p, *felder):
    z = next((p[f] for f in felder if p.get(f, "").strip()), "")
    return f"Runner-Abruf 01.12.2026 (Lauf 46599994464), {p['beleg_url']}" + (f": «{z.strip()[:200]}»" if z else "")


def lies():
    P = {}
    for d in sorted(glob.glob(str(R / "paket33/arbeit/pruefung_*.csv"))):
        for z in csv.DictReader(open(d, encoding="utf-8")):
            if z["kid"] in P: sys.exit(f"ABBRUCH: {z['kid']} doppelt")
            P[z["kid"]] = {k: (v or "").strip() for k, v in z.items()}
    zit = {(z["kid"], z["feld"]) for z in csv.DictReader(open(R / "paket33/arbeit/zitate_046.csv", encoding="utf-8")) if z["gefunden"] != "JA"}
    if zit: sys.exit(f"ABBRUCH: {len(zit)} Zitate nicht im Seitentext (stapel.py zitate)")
    return P


def entscheid(p):
    wb, sc, zu, be = p["weiterbildung"], p["scope"], p["zugang"], p["bestand"]
    if be == "NEIN": return "NICHT_AUFGENOMMEN", "ERLOSCHEN", "zitat_weiterbildung"
    if wb == "NUR_INTERN": return "NICHT_AUFGENOMMEN", "NUR_INTERN", "zitat_weiterbildung"   # vor Zugang: nur Mitarbeitende = intern
    if zu == "BESCHRAENKT_ALLE" and p["zitat_zugang"]: return "NICHT_AUFGENOMMEN", "KEIN_CH_ZUGANG", "zitat_zugang"
    if wb == "NUR_AUSBILDUNG": return "NICHT_AUFGENOMMEN", "NUR_AUSBILDUNG", "zitat_weiterbildung"
    if sc.startswith("OUT") and p["zitat_scope"]: return "NICHT_AUFGENOMMEN", "AUSSERHALB_SCOPE", "zitat_scope"
    if p["frage_owner"]: return "PRUEFEN", "", "zitat_weiterbildung"
    if wb == "JA" and sc == "JA" and p["zitat_weiterbildung"]: return "AUFGENOMMEN", "", "zitat_weiterbildung"
    if wb == "NEIN" and sc == "JA" and p["zitat_weiterbildung"]: return "NICHT_AUFGENOMMEN", "KEIN_PASSENDER_KURS", "zitat_weiterbildung"
    return None, "", ""


def main():
    P = lies()
    A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/anbieter_vor_046.csv", encoding="utf-8"))}
    K = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/kernliste_vor_046.csv", encoding="utf-8")) if z["markt"] == "DE"}
    kand = {"K:" + z["schluessel"]: z for z in csv.DictReader(open(R / "paket33/arbeit/kandidaten_046.csv", encoding="utf-8"))}
    belegt = {}
    for i, z in A.items():
        for s in json.loads(z["schreibweisen"]): belegt[E.norm_text(s)] = i
    nxt = max(int(i[4:]) for i in A) + 1
    an, kl, erg = [], [], []
    for kid in sorted(P):
        p = P[kid]
        if kid.startswith("B:"):   # Bestand
            i = kid[2:]; z = K[i]; aend = []
            if z["status"] == "NICHT_AUFGENOMMEN" and z["status_grund"] == "NUR_AUSBILDUNG" and p["weiterbildung"] == "JA" and p["scope"] == "JA" \
                    and p["zugang"] != "BESCHRAENKT_ALLE" and p["zitat_weiterbildung"]:
                q = quelle(p, "zitat_weiterbildung")
                kl += [["DE", i, "status", "NICHT_AUFGENOMMEN", "AUFGENOMMEN", H, "E331", q, "P33 Bestand E331"],
                       ["DE", i, "status_grund", "NUR_AUSBILDUNG", "", H, "E331", q, "P33 Bestand E331"]]; aend.append("AUFGENOMMEN (E331)")
            elif z["status"] == "AUFGENOMMEN" and p["zugang"] == "BESCHRAENKT_ALLE" and p["zitat_zugang"]:
                q = quelle(p, "zitat_zugang")
                kl += [["DE", i, "status", "AUFGENOMMEN", "NICHT_AUFGENOMMEN", H, "E333", q, "P33 Bestand E333"],
                       ["DE", i, "status_grund", "", "KEIN_CH_ZUGANG", H, "E333", q, "P33 Bestand E333"]]; aend.append("KEIN_CH_ZUGANG (E333)")
            if z["kursuebersicht"] == NE and p["kursuebersicht"].startswith("http"):
                kl.append(["DE", i, "kursuebersicht", NE, p["kursuebersicht"], H, REG, quelle(p, "zitat_weiterbildung"), "P33 Bestand Kursübersicht"]); aend.append("Kursübersicht")
            erg.append({"kid": kid, "anbieter_id": i, "name": A[i]["name"], "art": "BESTAND", "status_vorher": f"{z['status']} {z['status_grund']}".strip(),
                        "ergebnis": "; ".join(aend) or "unverändert", **{k: p[k] for k in ("weiterbildung", "scope", "zugang", "frage_owner", "bemerkung")}})
            continue
        k = kand[kid]; status, grund, zfeld = entscheid(p)
        typ = p["typ"] if p["typ"] in TYPEN else next((c for c in k["kategorien"].split(",") if c in TYPEN), "")
        bezug = "ALLGEMEIN" if typ == "KAMMER" else p["bezug"]
        base = {"kid": kid, "name": k["name"], "art": "KANDIDAT", "status_vorher": "", **{x: p[x] for x in ("weiterbildung", "scope", "zugang", "frage_owner", "bemerkung")}}
        uebersicht = p["kursuebersicht"] if p["kursuebersicht"].startswith("http") else (p["beleg_url"] if p["beleg_url"].startswith("http") else "")
        dom = de_domain(uebersicht)
        if status is None or typ == "" or bezug not in BEZUG:
            erg.append({**base, "anbieter_id": "", "ergebnis": "offen (Lauf 047): " + ("keine Entscheidungsgrundlage" if status is None else "Typ/Bezug unklar")}); continue
        if p["sitzland"] not in ("DE", NE):
            erg.append({**base, "anbieter_id": "", "ergebnis": f"kein Eintrag: Sitz {p['sitzland']}"}); continue
        bek = k["anbieter_id"]
        if bek and A.get(bek, {}).get("sitzland") not in ("DE", NE) and not (p["sitzland"] == "DE" or dom):
            erg.append({**base, "anbieter_id": bek, "ergebnis": "kein Eintrag: bekannter Anbieter ausserhalb DE"}); continue
        q = quelle(p, zfeld, "zitat_weiterbildung", "zitat_scope")
        n = E.norm_text(k["name"])
        if bek and A[bek]["sitzland"] in ("DE", NE): i = bek
        elif n in belegt and A.get(belegt[n], {}).get("sitzland") in ("DE", NE): i = belegt[n]
        else:   # neuer Anbieter (F5: eigene Gesellschaft in DE = eigener Anbieter)
            if n in belegt: erg.append({**base, "anbieter_id": belegt[n], "ergebnis": "offen (Lauf 047): Name schon bei Anbieter ausserhalb DE"}); continue
            i = f"ANB-{nxt:04d}"; nxt += 1; belegt[n] = i
            an.append([i, "name", "(neu)", k["name"], H, REG, q, "P33 neu"])
            if p["sitzland"] == "DE" and p["zitat_sitz"]:
                qs = quelle(p, "zitat_sitz")
                an += [[i, "sitzland", "(neu)", "DE", H, REG, qs, "P33 neu"], [i, "sitzland_beleg", "(neu)", f"Impressum: «{p['zitat_sitz'][:150]}»", H, REG, qs, "P33 neu"]]
            elif dom:
                an += [[i, "sitzland", "(neu)", "DE", "DOMAIN_P32", "E322", q, "P33 neu"],
                       [i, "sitzland_beleg", "(neu)", f"Domain-Endung .de der Kursübersicht {dom} (F1, E322)", "DOMAIN_P32", "E322", q, "P33 neu"]]
            else: an.append([i, "sitzland", "(neu)", NE, H, REG, q, "P33 neu"])
        if i in K:
            erg.append({**base, "anbieter_id": i, "ergebnis": "schon in Kernliste DE (Bestand)"}); continue
        reg = {"KEIN_CH_ZUGANG": "E333", "NUR_AUSBILDUNG": "E331"}.get(grund, REG)
        for f, v in (("typ", typ), ("bezug", bezug), ("status", status)): kl.append(["DE", i, f, "(neu)", v, H, reg, q, "P33 Kandidat"])
        if grund: kl.append(["DE", i, "status_grund", "(neu)", grund, H, reg, q, "P33 Kandidat"])
        if uebersicht: kl.append(["DE", i, "kursuebersicht", "(neu)", uebersicht, H, REG, q, "P33 Kandidat"])
        K[i] = {"status": status}
        erg.append({**base, "anbieter_id": i, "ergebnis": f"{status} {grund}".strip()})
    # Vollständigkeit (K10, K11): Bestand ohne Adresse, Kandidaten ohne Abruf (OUT laut Suche) oder ohne Adresse
    for i, z in sorted(K.items()):
        if "anbieter_id" in z and "B:" + i not in P:
            erg.append({"kid": "B:" + i, "anbieter_id": i, "name": A[i]["name"], "art": "BESTAND", "status_vorher": f"{z['status']} {z['status_grund']}".strip(),
                        "ergebnis": "nicht nachgeprüft: keine Adresse (Lauf 047)", "weiterbildung": "", "scope": "", "zugang": "", "frage_owner": "", "bemerkung": ""})
    ohne = {z["kid"]: z["grund"] for z in csv.DictReader(open(R / "paket33/arbeit/abruf_046_ohne_abruf.csv", encoding="utf-8"))}
    for kid, k in sorted(kand.items()):
        if k["in_kernliste_de"] == "JA" or kid in P: continue
        erg.append({"kid": kid, "anbieter_id": k["anbieter_id"], "name": k["name"], "art": "KANDIDAT", "status_vorher": "",
                    "ergebnis": ("kein Eintrag: " + ohne[kid] + ": " + k["hinweise"][:160]) if kid in ohne else "offen (Lauf 047): keine eigene Adresse gefunden",
                    "weiterbildung": "", "scope": "", "zugang": "", "frage_owner": "", "bemerkung": ""})
    for e in erg: e["fundwege"] = kand[e["kid"]]["fundwege"] if e["kid"] in kand else "BESTAND"
    for name, kopf, rows in ((f"{LAUF}_anbieter.csv", E.KOPF_A, an), (f"{LAUF}_kernliste.csv", E.KOPF_L, kl)):
        with open(R / "eingang" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(rows)
        print(f"OK eingang/{name}: {len(rows)} Zeilen")
    with open(R / "paket33/arbeit/ergebnis_046.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(erg[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(erg)
    from collections import Counter
    print("Ergebnis:", dict(Counter(e["ergebnis"].split(":")[0].split(" (")[0] for e in erg)))


if __name__ == "__main__":
    main()
