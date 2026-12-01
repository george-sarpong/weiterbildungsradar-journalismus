"""Paket 33 Lauf 047 (SPEZIFIKATION_PAKET33_20261130.md §3 Schritt 8; STAND_P33_LAUF046 §4/§5): erzeugt die Eingangsdateien
für Lauf 047 aus (0) den Owner-Antworten auf Prüfblatt 1 (E340, paket33/arbeit/pruefblatt_1_antworten.csv), (1) der Nachprüfung
von Bestandseinträgen (4 ohne Adresse in 046, 4 «nachprüfen» aus Prüfblatt 1) und (2) den Kandidaten aus W2–W7, K08 und den
offenen Fällen aus 046 (paket33/arbeit/kandidaten_047.csv, Prüfungen pruefung_047_*.csv, Zitate zitate_047.csv).
Basis: paket33/config/anbieter_vor_047.csv und kernliste_vor_047.csv (Stand nach Lauf 046), damit der Lauf wiederholbar ist (K02).
Regeln wie Lauf 046 (lauf_046.py Fassung 2: entscheid(), eigene_domain(), Zusammenlegen je Anbieter, Sitzland H1/F1).
Bestand: Änderung des Status nur auf Owner-Entscheid (Prüfblatt 1, E340) oder bei Owner-Auftrag «nachprüfen» nach dem
Prüfergebnis; sonst Owner-Frage im Prüfblatt 2.
Aufruf (aus claude-work/): python3 -I paket33/scripts/lauf_047.py
→ eingang/047_20261201_{anbieter,kernliste}.csv, paket33/arbeit/ergebnis_047.csv, paket33/out/pruefblatt_2_lauf_047.csv"""
import csv, glob, json, pathlib, re, sys, urllib.parse
from collections import Counter
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "paket33/scripts"))
import eingang as E  # noqa: E402
import zusammenfuehren as Z  # noqa: E402
import lauf_046 as L  # noqa: E402

NE = E.NE; LAUF = "047_20261201"; H, REG = "RECHERCHE_P33", "E336"
LAUF_ID = (R / "paket33/arbeit/abruf_047_lauf.txt").read_text(encoding="utf-8").strip()
ABRUF = f"Runner-Abruf 01.12.2026 (Lauf {LAUF_ID})"
PB1 = "Owner, Prüfblatt 1 (https://claude.ai/artifact/3EmdV5B1DzacUZZrawD9R1)"
HO = "OWNER_E340"
TYPEN = E.CODES_L["typ"]; BEZUG = E.CODES_L["bezug"]
# Prüfblatt 1 (E340): «nicht aufnehmen» → Grund je Kennung (Frage des Prüfblatts bzw. Owner-Notiz); OWNER, wenn die Frage zwei Gründe offenliess
GRUND_NEIN = {"ANB-1308": "ERLOSCHEN", "ANB-1358": "AUSSERHALB_SCOPE", "ANB-1306": "OWNER", "ANB-0197": "AUSSERHALB_SCOPE",
              "ANB-1357": "AUSSERHALB_SCOPE", "ANB-1385": "KEIN_CH_ZUGANG", "ANB-1421": "AUSSERHALB_SCOPE", "ANB-1389": "OWNER",
              "ANB-1398": "KEIN_CH_ZUGANG", "ANB-1407": "AUSSERHALB_SCOPE", "ANB-1414": "AUSSERHALB_SCOPE", "ANB-1440": "AUSSERHALB_SCOPE",
              "ANB-1423": "AUSSERHALB_SCOPE", "ANB-1422": "AUSSERHALB_SCOPE"}
TYP_KAMMER = {"ANB-1354", "ANB-1353"}   # Prüfblatt 1 Nr. 11, 12: IHK-Akademie als KAMMER


def quelle(p, zit, *felder):
    f = next((f for f in felder if p.get(f, "")), "")
    url = zit.get((p["kid"], f)) or p["beleg_url"]
    return f"{ABRUF}, {url}" + (f": «{p[f][:200]}»" if f else "")


def lies():
    P = {}
    for d in sorted(glob.glob(str(R / "paket33/arbeit/pruefung_047_*.csv"))):
        for z in csv.DictReader(open(d, encoding="utf-8")):
            if z["kid"] in P: sys.exit(f"ABBRUCH: {z['kid']} doppelt")
            P[z["kid"]] = {k: (v or "").strip() for k, v in z.items()}
    zit = {}
    for z in csv.DictReader(open(R / "paket33/arbeit/zitate_047.csv", encoding="utf-8")):
        if z["gefunden"] != "JA": sys.exit(f"ABBRUCH: Zitat {z['kid']} {z['feld']} nicht im Seitentext")
        zit[(z["kid"], z["feld"])] = z["url"]
    return P, zit


def main():
    P, zit = lies()
    A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/anbieter_vor_047.csv", encoding="utf-8"))}
    K = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket33/config/kernliste_vor_047.csv", encoding="utf-8")) if z["markt"] == "DE"}
    kand = {"K:" + z["schluessel"]: z for z in csv.DictReader(open(R / "paket33/arbeit/kandidaten_047.csv", encoding="utf-8"))}
    pb1 = list(csv.DictReader(open(R / "paket33/arbeit/pruefblatt_1_antworten.csv", encoding="utf-8")))
    belegt = {}
    for i, z in A.items():
        for s in json.loads(z["schreibweisen"]): belegt[E.norm_text(s)] = i
    dom_bestand = {}
    for i, z in sorted(K.items()):
        d = L.eigene_domain(z["kursuebersicht"], A[i]["name"])
        if d: dom_bestand.setdefault(d, i)
    an, kl, erg, pb2 = [], [], [], []
    leer = {"weiterbildung": "", "scope": "", "zugang": "", "frage_owner": "", "bemerkung": ""}
    geaendert = set()   # (Kennung, Feld) aus Prüfblatt 1 – Nachprüfung ändert diese Felder nicht noch einmal
    # 0. Prüfblatt 1 (E340)
    nach = set()
    for z in pb1:
        i, ent = z["Kennung"], z["Entscheid"]
        if not i: erg.append({"kid": "PB1:" + z["Nr"], "anbieter_id": "", "name": z["Anbieter"], "art": "PRUEFBLATT1", "status_vorher": "", **leer,
                              "ergebnis": f"Hinweis ohne Eintrag, Owner «{ent}» (keine Änderung)"}); continue
        k = K[i]; q = f"{PB1}, Nr. {z['Nr']}: «{z['Frage'][:150]}» – «{ent}»" + (f", Notiz «{z['Notiz']}»" if z["Notiz"] else "")
        base = {"kid": "PB1:" + z["Nr"], "anbieter_id": i, "name": A[i]["name"], "art": "PRUEFBLATT1", "status_vorher": f"{k['status']} {k['status_grund']}".strip(), **leer}
        aend = []
        if ent == "aufnehmen":
            if k["status"] != "AUFGENOMMEN":
                kl.append(["DE", i, "status", k["status"], "AUFGENOMMEN", HO, "E340", q, "P33 Prüfblatt 1"]); aend.append("AUFGENOMMEN")
                if k["status_grund"]: kl.append(["DE", i, "status_grund", k["status_grund"], "", HO, "E340", q, "P33 Prüfblatt 1"])
                geaendert |= {(i, "status"), (i, "status_grund")}
            if i in TYP_KAMMER and k["typ"] != "KAMMER":
                kl.append(["DE", i, "typ", k["typ"], "KAMMER", HO, "E340", q, "P33 Prüfblatt 1"]); aend.append("Typ KAMMER"); geaendert.add((i, "typ"))
                if k["bezug"] != "ALLGEMEIN": kl.append(["DE", i, "bezug", k["bezug"], "ALLGEMEIN", HO, "E340", q, "P33 Prüfblatt 1"])
        elif ent == "nicht aufnehmen":
            g = GRUND_NEIN[i]
            if k["status"] != "NICHT_AUFGENOMMEN": kl.append(["DE", i, "status", k["status"], "NICHT_AUFGENOMMEN", HO, "E340", q, "P33 Prüfblatt 1"])
            if k["status_grund"] != g: kl.append(["DE", i, "status_grund", k["status_grund"], g, HO, "E340", q, "P33 Prüfblatt 1"])
            aend.append(f"NICHT_AUFGENOMMEN {g}"); geaendert |= {(i, "status"), (i, "status_grund")}
        elif ent == "nachprüfen": nach.add(i); aend.append("nachprüfen (Lauf 047)")
        else: sys.exit(f"ABBRUCH: Entscheid «{ent}» unbekannt (Nr. {z['Nr']})")
        erg.append({**base, "ergebnis": "; ".join(aend) or "unverändert (schon so)"})
    # Owner-Fragen aus der Vorarbeit (Prüfblatt 1 Nr. 8, 13): aufgelöste Anbieter im Bestand
    for i, nr in (("ANB-1338", "8"), ("ANB-1334", "13")):
        bem = next((z["bemerkung"] for z in csv.DictReader(open(R / "paket33/arbeit/ergebnis_046.csv", encoding="utf-8")) if z["kid"] == "B:" + i), "")
        pb2.append({"Kennung": i, "Anbieter": A[i]["name"], "Art": "Bestand", "Frage": f"Laut Abruf 046 aufgelöst («{bem[:140]}»); Nachfolge nach Prüfblatt 1 Nr. {nr} geprüft. "
                    "Soll der Eintrag auf NICHT_AUFGENOMMEN, Grund ERLOSCHEN?", "Beleg": K[i]["kursuebersicht"]})
    # 1. Bestand: Nachprüfung (B:-Kennungen in den Prüfungen)
    for kid in sorted(x for x in P if x.startswith("B:")):
        i = kid[2:]; z = K[i]; p = P[kid]
        base = {"kid": kid, "anbieter_id": i, "name": A[i]["name"], "art": "BESTAND", "status_vorher": f"{z['status']} {z['status_grund']}".strip(),
                **{k: p[k] for k in ("weiterbildung", "scope", "zugang", "bemerkung")}}
        aend, frage = [], p["frage_owner"]
        status, grund, zfeld, frage_e = L.entscheid(p)
        frage = frage or frage_e
        jahr = any(L.JAHR.search(p[f]) for f in ("zitat_weiterbildung", "zitat_scope"))
        sicher = p["bestand"] == "JA" and not p["frage_owner"]
        if i in nach and status in ("NICHT_AUFGENOMMEN",) and (i, "status") not in geaendert:   # Owner-Auftrag «nachprüfen»: Ergebnis gilt
            q = quelle(p, zit, zfeld, "zitat_weiterbildung", "zitat_scope")
            kl.append(["DE", i, "status", z["status"], "NICHT_AUFGENOMMEN", H, "E340", q, "P33 Nachprüfung E340"])
            if z["status_grund"] != grund: kl.append(["DE", i, "status_grund", z["status_grund"], grund, H, "E340", q, "P33 Nachprüfung E340"])
            aend.append(f"NICHT_AUFGENOMMEN {grund} (nachgeprüft)"); frage = ""
        elif i in nach and status == "AUFGENOMMEN": aend.append("bestätigt (nachgeprüft)"); frage = ""
        elif sicher and z["status_grund"] == "NUR_AUSBILDUNG" and p["weiterbildung"] == "JA" and p["scope"] == "JA" and p["zugang"] != "BESCHRAENKT_ALLE" and jahr \
                and (i, "status") not in geaendert:
            q = quelle(p, zit, "zitat_scope", "zitat_weiterbildung")
            kl += [["DE", i, "status", "NICHT_AUFGENOMMEN", "AUFGENOMMEN", H, "E331", q, "P33 Bestand E331"],
                   ["DE", i, "status_grund", "NUR_AUSBILDUNG", "", H, "E331", q, "P33 Bestand E331"]]; aend.append("AUFGENOMMEN (E331)"); frage = ""
        elif i not in nach and z["status"] == "AUFGENOMMEN" and status == "NICHT_AUFGENOMMEN":
            frage = frage or f"Nachprüfung ergibt {status} {grund} («{p.get(zfeld, '')[:120]}») – übernehmen?"
        elif i not in nach and status == "AUFGENOMMEN": frage = ""
        ku = p["kursuebersicht"]
        if p["bestand"] == "JA" and z["kursuebersicht"] == NE and L.eigene_domain(ku, A[i]["name"]):
            kl.append(["DE", i, "kursuebersicht", NE, ku, H, REG, quelle(p, zit, "zitat_weiterbildung", "zitat_scope"), "P33 Bestand Kursübersicht"]); aend.append("Kursübersicht")
        if frage: pb2.append({"Kennung": i, "Anbieter": A[i]["name"], "Art": "Bestand" + (" (nachprüfen)" if i in nach else ""), "Frage": frage, "Beleg": p["beleg_url"]})
        erg.append({**base, "frage_owner": frage, "ergebnis": "; ".join(aend) or ("Owner-Frage, unverändert" if frage else "unverändert")})
    for i in sorted(nach):
        if "B:" + i not in P:
            erg.append({"kid": "B:" + i, "anbieter_id": i, "name": A[i]["name"], "art": "BESTAND", "status_vorher": K[i]["status"], **leer,
                        "ergebnis": "nachprüfen: keine Seite im Abruf, unverändert"})
    # 2. Kandidaten (wie Lauf 046)
    ents = []
    for kid in sorted(x for x in P if x.startswith("K:")):
        p = P[kid]; k = kand[kid]; status, grund, zfeld, frage = L.entscheid(p)
        bu = zit.get((kid, "zitat_weiterbildung")) or p["beleg_url"]
        if status == "AUFGENOMMEN" and not L.eigene_domain(bu, k["name"]):
            status, frage = "PRUEFEN", f"Kursbeleg nur auf fremder Seite ({Z.domain(bu)}), eigene Seite nicht lesbar – aufnehmen?"
        typ = p["typ"] if p["typ"] in TYPEN else next((c for c in k["kategorien"].split(",") if c in TYPEN), "")
        bezug = "ALLGEMEIN" if typ == "KAMMER" else p["bezug"]
        ku = next((u for u in (p["kursuebersicht"], p["beleg_url"]) if L.eigene_domain(u, k["name"])), "")
        dom = L.eigene_domain(ku, k["name"]) if ku else ""
        base = {"kid": kid, "name": k["name"], "art": "KANDIDAT", "status_vorher": "", **{x: p[x] for x in ("weiterbildung", "scope", "zugang", "bemerkung")}, "frage_owner": frage}
        if status is None or typ == "" or bezug not in BEZUG:
            erg.append({**base, "anbieter_id": "", "ergebnis": "offen: " + ("keine Entscheidungsgrundlage" if status is None else "Typ/Bezug unklar")}); continue
        if p["sitzland"] not in ("DE", NE):
            erg.append({**base, "anbieter_id": "", "ergebnis": f"kein Eintrag: Sitz {p['sitzland']}"}); continue
        bek = k["anbieter_id"] if k["anbieter_id"] in A and A[k["anbieter_id"]]["sitzland"] in ("DE", NE) else ""
        n = E.norm_text(k["name"])
        if not bek and n in belegt and A[belegt[n]]["sitzland"] in ("DE", NE): bek = belegt[n]
        if not bek and dom in dom_bestand: bek = dom_bestand[dom]
        if not bek and n in belegt:
            erg.append({**base, "anbieter_id": belegt[n], "ergebnis": "offen: Name schon bei Anbieter ausserhalb DE"}); continue
        if not bek and k["schluessel"].startswith("MEHRDEUTIG"):
            erg.append({**base, "anbieter_id": "", "ergebnis": "offen: mehrdeutiger Abgleich " + k["schluessel"]}); continue
        if bek in K:
            erg.append({**base, "anbieter_id": bek, "ergebnis": f"schon in Kernliste DE ({bek})"}); continue
        ents.append({"p": p, "k": k, "base": base, "status": status, "grund": grund, "zfeld": zfeld, "typ": typ, "bezug": bezug,
                     "ku": ku, "dom": dom, "bek": bek, "gruppe": bek or ("D:" + dom if dom else "N:" + Z.norm_name(k["name"]))})
    gruppen = {}
    for e in ents: gruppen.setdefault(e["gruppe"], []).append(e)
    nxt = max(int(i[4:]) for i in A) + 1
    for g in sorted(gruppen):
        es = sorted(gruppen[g], key=lambda e: (L.RANG[e["status"]], e["base"]["kid"]))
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
        if e["status"] == "PRUEFEN":
            pb2.append({"Kennung": i, "Anbieter": k["name"], "Art": "neu, Status PRUEFEN", "Frage": e["base"]["frage_owner"], "Beleg": zit.get((p["kid"], e["zfeld"])) or p["beleg_url"]})
        for r in rest: erg.append({**r["base"], "anbieter_id": i, "ergebnis": f"Dublette von {e['base']['kid']} ({i})"})
    # 3. Vollständigkeit: Kandidaten und Bestandsfälle ohne Prüfung
    ohne = {z["kid"]: z["grund"] for z in csv.DictReader(open(R / "paket33/arbeit/abruf_047_ohne_abruf.csv", encoding="utf-8"))}
    for kid, k in sorted(kand.items()):
        if k["in_kernliste_de"] == "JA" or kid in P: continue
        t = ("kein Eintrag: " if ohne.get(kid, "").startswith("OUT") else "offen: ") + (ohne.get(kid) or "keine Seite im Abruf") + (": " + k["hinweise"][:160] if ohne.get(kid, "").startswith("OUT") else "")
        erg.append({"kid": kid, "anbieter_id": k["anbieter_id"], "name": k["name"], "art": "KANDIDAT", "status_vorher": "", **leer, "ergebnis": t})
    for kid, g in sorted(ohne.items()):
        if kid.startswith("B:") and kid not in P and kid[2:] not in nach:
            erg.append({"kid": kid, "anbieter_id": kid[2:], "name": A[kid[2:]]["name"], "art": "BESTAND", "status_vorher": K[kid[2:]]["status"], **leer, "ergebnis": "nicht nachgeprüft: " + g})
    for e in erg: e["fundwege"] = kand[e["kid"]]["fundwege"] if e["kid"] in kand else e["art"]
    erg.sort(key=lambda e: (e["art"], e["kid"]))
    for name, kopf, rows in ((f"{LAUF}_anbieter.csv", E.KOPF_A, an), (f"{LAUF}_kernliste.csv", E.KOPF_L, kl)):
        with open(R / "eingang" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(rows)
        print(f"OK eingang/{name}: {len(rows)} Zeilen")
    felder = ["kid", "anbieter_id", "name", "art", "fundwege", "status_vorher", "ergebnis", "weiterbildung", "scope", "zugang", "frage_owner", "bemerkung"]
    with open(R / "paket33/arbeit/ergebnis_047.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, lineterminator="\n"); w.writeheader(); w.writerows({k: e.get(k, "") for k in felder} for e in erg)
    with open(R / "paket33/out/pruefblatt_2_lauf_047.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["Nr", "Kennung", "Anbieter", "Art", "Frage", "Beleg", "Dein Entscheid"])
        for n, z in enumerate(pb2, 1): w.writerow([n, z["Kennung"], z["Anbieter"], z["Art"], z["Frage"], z["Beleg"], ""])
    print("Ergebnis:", dict(Counter((e["art"][0], re.split(r" \(|:", e["ergebnis"])[0]) for e in erg)))
    print(f"Prüfblatt 2: {len(pb2)} Fragen")


if __name__ == "__main__":
    main()
