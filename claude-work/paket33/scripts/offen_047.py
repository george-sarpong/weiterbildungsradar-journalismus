"""P33 Lauf 047 (STAND_P33_LAUF046 §4/§5): offene Fälle aus Lauf 046 und «nachprüfen» aus Prüfblatt 1 (E340) für die
Adress-Agenten aufteilen. Eingabe: paket33/arbeit/ergebnis_046.csv, kandidaten_046.csv, abruf_046_adressen.csv,
adressen_R*.csv, pruefblatt_1_antworten.csv. Ausgabe: paket33/arbeit/offen_047_A1..A4.csv (kid, name, fundwege, art,
bisher_adressen, grund_046, hinweis). Aufruf (aus claude-work/): python3 -I paket33/scripts/offen_047.py"""
import csv, pathlib, sys
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
A = R / "paket33/arbeit"
kand = {"K:" + z["schluessel"]: z for z in csv.DictReader(open(A / "kandidaten_046.csv", encoding="utf-8"))}
abgerufen = {}
for z in csv.DictReader(open(A / "abruf_046_adressen.csv", encoding="utf-8")): abgerufen.setdefault(z["kid"], []).append(z["url"])
gef = {}
for p in sorted(A.glob("adressen_R*.csv")):
    if "auftrag" in p.name: continue
    for z in csv.DictReader(open(p, encoding="utf-8")): gef[z["kid"]] = z.get("vermerk", "")
zeilen = []
for z in csv.DictReader(open(A / "ergebnis_046.csv", encoding="utf-8")):
    e = z["ergebnis"]
    if not e.startswith(("offen", "nicht nachgeprüft")): continue
    k = kand.get(z["kid"], {})
    bisher = list(dict.fromkeys(abgerufen.get(z["kid"], []) + [u for u in k.get("adressen", "").split(" | ") if u]))
    zeilen.append({"kid": z["kid"], "name": z["name"], "fundwege": z["fundwege"], "art": z["art"], "bisher_adressen": " | ".join(bisher),
                   "grund_046": e, "hinweis": (k.get("hinweise", "") + (" | Suche 046: " + gef[z["kid"]] if gef.get(z["kid"]) else ""))[:400]})
for z in csv.DictReader(open(A / "pruefblatt_1_antworten.csv", encoding="utf-8")):
    if z["Entscheid"] != "nachprüfen": continue
    kid = "B:" + z["Kennung"]
    if any(x["kid"] == kid for x in zeilen): continue
    zeilen.append({"kid": kid, "name": z["Anbieter"], "fundwege": "PRUEFBLATT1", "art": "NACHPRUEFEN", "bisher_adressen": " | ".join(abgerufen.get(kid, [])),
                   "grund_046": "Owner: nachprüfen (E340)", "hinweis": "Frage Prüfblatt 1: " + z["Frage"][:300]})
# Owner-Antwort Prüfblatt 1 Nr. 13: CeMIL der FU Berlin als eigener Kandidat (Nachfolge IJK)
zeilen.append({"kid": "K:N:center for media and information literacy cemil fu berlin", "name": "Center for Media and Information Literacy (CeMIL), Freie Universität Berlin",
               "fundwege": "PRUEFBLATT1", "art": "KANDIDAT", "bisher_adressen": "", "grund_046": "Owner: aufnehmen = als Kandidat prüfen (E340, Nr. 13)",
               "hinweis": "European Journalism Fellowships; Nachfolge des 2019 aufgelösten Internationalen Journalisten-Kollegs (ANB-1334)"})
n = 4
for j in range(n):
    teil = zeilen[j::n]
    with open(A / f"offen_047_A{j + 1}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), lineterminator="\n"); w.writeheader(); w.writerows(teil)
print(f"OK {len(zeilen)} offene Fälle → offen_047_A1..A{n}.csv")
