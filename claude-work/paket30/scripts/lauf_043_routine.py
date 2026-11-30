"""Lauf 043 (Routine-Eingang Monatsbuild 24.11., E262, E292): Entwurf eingang_vorschlag.py + fällige belegte Zweifelsfälle.
Aufruf (aus claude-work/): python3 -I paket30/scripts/eingang_vorschlag.py paket30/out/abgleich_2026-11-24.csv 2026-11-24 043 --lauf 45421480007 --out <tmp>
                           python3 -I paket30/scripts/lauf_043_routine.py "$PWD" <tmp>/043_20261124_korrekturen.csv <ziel.csv>"""
import csv, datetime, pathlib, sys
sys.dont_write_bytecode = True
R = pathlib.Path(sys.argv[1]); entwurf = pathlib.Path(sys.argv[2]); ziel = pathlib.Path(sys.argv[3])
sys.path.insert(0, str(R / "paket30/scripts")); import eingang_vorschlag as V, p30_katalog as K
S = K.S
m = {z["id"]: z for z in S.lies_master(str(R / "paket3/out/master_3818_aktuell.csv"))}
zeilen = list(csv.DictReader(open(entwurf, encoding="utf-8")))
ALT = "; pruefen_ab nach Regel-Vorschlag Claude (Abruf + 180 Tage, höchstens Termin − 21 Tage), Owner-Entscheid offen"
NEU = "; pruefen_ab nach Regel E292 (Abruf + 180 Tage, höchstens Termin − 21 Tage, frühestens Abruf + 1 Tag)"
for z in zeilen:
    if z["feld"] == "pruefen_ab":
        assert z["quelle"].endswith(ALT), z["id"]; z["quelle"] = z["quelle"][: -len(ALT)] + NEU; z["register_id"] = "E292"
ab = datetime.date(2026, 11, 24); lauf = "45496574482"
ag = {r["id"]: r for r in csv.DictReader(open(R / "paket30/out/abgleich_2026-11-24.csv", encoding="utf-8"))}
ze = list(csv.DictReader(open(R / "paket30/out/zweifel_ergebnis_2026-11-24.csv", encoding="utf-8")))
vorhanden = {(z["id"], z["feld"]) for z in zeilen}; n_zw = 0
for x in ze:
    if x["ergebnis"] != "BELEGT" or "FAELLIG" not in ag[x["id"]]["pruefliste"]: continue
    r, z = ag[x["id"]], m[x["id"]]; q = f"{r['url']} (abgerufen {ab.isoformat()}, P30-Lauf {lauf}, Zweifelsfall belegt nach E291)"
    for feld, neu, reg, zus in (("geprueft_am", ab.isoformat(), "E262", ""), ("pruefen_ab", V.neues_pruefen_ab(ab, S.datum(r["datum_katalog"])).isoformat(), "E292", NEU)):
        assert (x["id"], feld) not in vorhanden
        if z[feld] != neu:
            zeilen.append({"id": x["id"], "feld": feld, "alt": z[feld], "neu": neu, "alt_anzeige": "", "herkunft": "ANBIETERSEITE_P30",
                           "register_id": reg, "quelle": q + zus, "url_status": "", "url_geprueft_am": "", "ursprung": "P30 ZWEIFEL BELEGT"}); n_zw += 1
zeilen.sort(key=lambda x: (x["id"], x["feld"]))
with open(ziel, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, V.KOPF, lineterminator="\n"); w.writeheader(); w.writerows(zeilen)
print(f"OK {len(zeilen)} Zeilen, davon {n_zw} aus belegten Zweifelsfällen → {ziel}")
