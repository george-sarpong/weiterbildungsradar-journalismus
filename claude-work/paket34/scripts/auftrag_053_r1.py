"""P34 Lauf 053 Runde 1: Einstiegsseiten (Startseite, Sitemap, bekannte Übersichten, je Anbieter bis 2 Kursseiten wegen der Kategorie-Links)
der aufgenommenen AT-Anbieter und die Kurse mit Stand UNBELEGT/OHNE_DATUM aus kurse_at_vorbereitet.csv. Schreibt pruefung/zusatz.txt und auftrag.txt."""
import csv, pathlib, re, urllib.parse as U
R = pathlib.Path(__file__).resolve().parents[2]
SEED = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1].split() for l in open(R / "paket34/config/einstieg_053.tsv", encoding="utf-8") if l.strip() and l[0] != "#"}
z = []
for a, us in SEED.items():
    hosts = []
    for u in us:
        z.append((a, u)); p = U.urlsplit(u); b = f"{p.scheme}://{p.netloc}"
        if b not in hosts: hosts.append(b)
    for b in hosts: z += [(a, b + "/"), (a, b + "/sitemap.xml")]
for r in csv.DictReader(open(R / "paket34/arbeit/kurse_at_vorbereitet.csv", encoding="utf-8-sig")):
    if r["stand"].startswith(("UNBELEGT", "OHNE_DATUM")) and r["url"].startswith("http"): z.append((r["kid"], r["url"].split("#")[0]))
z = list(dict.fromkeys(z))
(R / "pruefung/zusatz.txt").write_text("# P34 AT Lauf 053 Runde 1\n" + "".join(f"{a}\t{u}\n" for a, u in z), encoding="utf-8")
(R / "pruefung/auftrag.txt").write_text("# P34 AT Lauf 053 Runde 1: Einstiegsseiten, Sitemaps, unbelegte Kurse\nstichtag=2027-01-01\nids=\nnur_ids=ja\nvolltext=ja\nlinks=ja\ntextgrenze=60000\nzusatz=ja\n", encoding="utf-8")
print(len(SEED), "Anbieter,", len(z), "Zeilen,", len({u for _, u in z}), "Adressen")
