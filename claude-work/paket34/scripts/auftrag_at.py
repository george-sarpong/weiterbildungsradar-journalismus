"""P34 AT: Runner-Auftrag aus der ChatGPT-Suchtabelle (GESAMTWISSENSSTAND §4.0). Kennung AT-S-NNN = Zeile der Tabelle."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
z = list(csv.DictReader(open(R / "paket34/input/AT_Suche_ChatGPT_20261224.csv", encoding="utf-8-sig")))
aus, gesehen = [], set()
def dazu(k, u):
    u = (u or "").strip().split("#")[0]
    if u.startswith("http") and (k, u) not in gesehen:
        gesehen.add((k, u)); aus.append(f"{k}\t{u}")
for i, r in enumerate(z, 1):
    k = f"AT-S-{i:03d}"
    dazu(k, r["kurs_url"]); dazu(k, r["anbieter_url"])
    if not r["kurs_url"].strip(): dazu(k, r["quelle_url"])
(R / "pruefung/zusatz.txt").write_text("# P34 AT: Adressen aus AT_Suche_ChatGPT (24.12.2026)\n" + "\n".join(aus) + "\n", encoding="utf-8")
(R / "pruefung/auftrag.txt").write_text("# P34 AT: Belegabruf der ChatGPT-Suche; nur Zusatzadressen\nstichtag=2026-12-29\nids=\nnur_ids=ja\nvolltext=ja\nlinks=ja\ntextgrenze=40000\nzusatz=ja\n", encoding="utf-8")
print(len(z), "Zeilen,", len({a.split(chr(9))[1] for a in aus}), "Adressen")
