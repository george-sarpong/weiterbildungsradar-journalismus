"""Paket 32: Prüfblatt Kernliste DE für den Owner aus paket3/out/kernliste_aktuell.csv (nur lesen) →
paket32/out/pruefblatt_kernliste_de_2026-11-30.csv; Hinweise «möglicherweise doppelt» nach Gegenprüfung H6."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket3/out/anbieter_aktuell.csv", encoding="utf-8"))}
K = list(csv.DictReader(open(R / "paket3/out/kernliste_aktuell.csv", encoding="utf-8")))
idn = {A[z["anbieter_id"]]["name"]: z["anbieter_id"] for z in K}
PAARE = [("Reporterfabrik (CORRECTIV)", "CORRECTIV.Lokal"), ("Evangelische Medienakademie", "Evangelische Journalistenschule"),
         ("dju in ver.di", "dju Berlin-Brandenburg"), ("Medienakademie Ruhr", "onlinejournalismus.de"),
         ("Akademie für Neue Medien e.V. Kulmbach", "Akademie der Bayerischen Presse e.V.")]
hinw = {}
for a, b in PAARE:
    hinw[idn[a]] = f"möglicherweise doppelt mit «{b}»"; hinw[idn[b]] = f"möglicherweise doppelt mit «{a}»"
VOR = {"AUFGENOMMEN": "aufnehmen", "NICHT_AUFGENOMMEN": "nicht aufnehmen", "PRUEFEN": "prüfen"}
ORD = {"AUFGENOMMEN": 0, "PRUEFEN": 1, "NICHT_AUFGENOMMEN": 2}
K.sort(key=lambda z: (ORD[z["status"]], z["typ"], A[z["anbieter_id"]]["name"].casefold()))
with open(R / "paket32/out/pruefblatt_kernliste_de_2026-11-30.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Anbieter", "Vorschlag Claude", "Dein Entscheid", "Bemerkung", "Hinweis Claude", "Typ", "Bezug", "Grund", "Kursübersicht", "Beleg", "Kennung"])
    for z in K:
        w.writerow([A[z["anbieter_id"]]["name"], VOR[z["status"]], "", "", hinw.get(z["anbieter_id"], ""), z["typ"].capitalize(),
                    "medienspezifisch" if z["bezug"] == "MEDIENSPEZIFISCH" else "allgemein",
                    {"NUR_AUSBILDUNG": "nur Ausbildung"}.get(z["status_grund"], z["status_grund"]),
                    "" if z["kursuebersicht"] == "nicht erfasst" else z["kursuebersicht"], z["quelle"].split("; ", 1)[-1], z["anbieter_id"]])
print(len(K), sum(1 for v in hinw))
