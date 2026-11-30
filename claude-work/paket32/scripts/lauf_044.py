"""Paket 32 (SPEZIFIKATION_PAKET32_20261130.md §2 Schritt 4, E319–E323): erzeugt Lauf 044 aus der Kandidatenliste
paket32/config/kandidaten_de.csv (aus dem Recherchebericht P32 vom 30.11.2026, von Hand übertragen):
eingang/044_20261130_anbieter.csv (neue Anbieter, Sitzland nach F1) und eingang/044_20261130_kernliste.csv (Markt DE).
Master unverändert. Basis: paket32/config/anbieter_vor_044.csv (Anbieter-Tabelle vor Lauf 044, Commit d1e071c),
damit der Lauf wiederholbar ist. Sitzland DE nur bei Domain-Endung .de der Kursübersicht (F1). Bricht ab, wenn ein neuer Name normalisiert schon als Schreibweise eines Anbieters vorkommt.
Aufruf (aus claude-work/): python3 -I paket32/scripts/lauf_044.py"""
import csv, json, pathlib, sys, urllib.parse
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "scripts"))
import eingang as E  # noqa: E402

NE = E.NE; LAUF = "044_20261130"
QV = "Recherchebericht P32 «Weiterbildungsradar Deutschland: Kandidatenliste …» vom 30.11.2026 (Recherche-Agent, im Chat); "
BELEG_DE = "Domain-Endung .de der Kursübersicht {} (F1, E322)"


def de_domain(u):
    h = urllib.parse.urlsplit(u).hostname if u.startswith("http") else None
    return h if h and h.endswith(".de") else None


def main():
    A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket32/config/anbieter_vor_044.csv", encoding="utf-8"))}   # Stand d1e071c, vor Lauf 044 (Gegenprüfung H2)
    belegt = {}
    for i, z in A.items():
        for s in json.loads(z["schreibweisen"]): belegt[E.norm_text(s)] = i
    nxt = max(int(i[4:]) for i in A) + 1
    an, kl, fehler = [], [], []
    for k in csv.DictReader(open(R / "paket32/config/kandidaten_de.csv", encoding="utf-8")):
        u = k["kursuebersicht"]; dom = de_domain(u)   # F1: nur die Kursübersicht (Gegenprüfung B1)
        quelle = QV + k["quelle"]
        if k["anbieter_id"]:
            i = k["anbieter_id"]; a = A[i]
            if a["sitzland"] == NE and dom:
                an += [[i, "sitzland", NE, "DE", "DOMAIN_P32", "E322", quelle, "P32 Sitzland"],
                       [i, "sitzland_beleg", a["sitzland_beleg"], BELEG_DE.format(dom), "DOMAIN_P32", "E322", quelle, "P32 Sitzland"]]
        else:
            if E.norm_text(k["name"]) in belegt: fehler.append(f"{k['name']}: schon als Schreibweise von {belegt[E.norm_text(k['name'])]}"); continue
            i = f"ANB-{nxt:04d}"; nxt += 1; belegt[E.norm_text(k["name"])] = i
            an.append([i, "name", "(neu)", k["name"], "RECHERCHE_P32", "E322", quelle, "P32 neu"])
            an.append([i, "sitzland", "(neu)", "DE" if dom else NE, "DOMAIN_P32" if dom else "RECHERCHE_P32", "E322", quelle, "P32 neu"])
            if dom: an.append([i, "sitzland_beleg", "(neu)", BELEG_DE.format(dom), "DOMAIN_P32", "E322", quelle, "P32 neu"])
        nicht = k["status"] == "NICHT_AUFGENOMMEN"
        her, reg = ("OWNER_E319", "E319") if nicht else ("RECHERCHE_P32", "E322")
        for f in ("typ", "bezug", "status"): kl.append(["DE", i, f, "(neu)", k[f], her, reg, quelle, "P32 Kandidat"])
        if nicht: kl.append(["DE", i, "status_grund", "(neu)", k["status_grund"], her, reg, quelle, "P32 Kandidat"])
        if u != NE: kl.append(["DE", i, "kursuebersicht", "(neu)", u, "RECHERCHE_P32", "E322", quelle, "P32 Kandidat"])
    if fehler: sys.exit("ABBRUCH:\n" + "\n".join(fehler))
    for name, kopf, rows in ((f"{LAUF}_anbieter.csv", E.KOPF_A, an), (f"{LAUF}_kernliste.csv", E.KOPF_L, kl)):
        with open(R / "eingang" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(rows)
        print(f"OK eingang/{name}: {len(rows)} Zeilen")


if __name__ == "__main__":
    main()
