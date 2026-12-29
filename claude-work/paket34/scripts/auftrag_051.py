"""P34 Lauf 051: Runner-Auftrag nur für die offenen Kurse (BEREIT_DATUM_ZUORDNEN, TITEL_VERGLEICHEN) aus kurse_at_vorbereitet.csv."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
z = [r for r in csv.DictReader(open(R / "paket34/arbeit/kurse_at_vorbereitet.csv", encoding="utf-8-sig")) if r["stand"] in ("BEREIT_DATUM_ZUORDNEN", "TITEL_VERGLEICHEN")]
(R / "pruefung/zusatz.txt").write_text("# P34 AT Lauf 051: offene Kurse\n" + "".join(f"{r['kid']}\t{r['url'].split('#')[0]}\n" for r in z), encoding="utf-8")
(R / "pruefung/auftrag.txt").write_text("# P34 AT Lauf 051: Kursseiten für Termin, Ort, Preis; nur Zusatzadressen\nstichtag=2026-12-29\nids=\nnur_ids=ja\nvolltext=ja\nlinks=ja\ntextgrenze=40000\nzusatz=ja\n", encoding="utf-8")
print(len(z), "Kurse")
