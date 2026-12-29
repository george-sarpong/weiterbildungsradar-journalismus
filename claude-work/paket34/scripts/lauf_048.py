"""P34 Lauf 048 (E342): Kernliste AT aus der ChatGPT-Suche (Belege: Runner-Abruf) und den AT-Anbietern des Masters.
048, weil 047 für den begonnenen DE-Lauf reserviert war (E342). Master unverändert, Abdeckung bleibt OFFEN.
Aufruf: python3 -I paket34/scripts/lauf_048.py <abruf.jsonl ausserhalb Repo> <Lauf-ID>"""
import csv, json, pathlib, re, sys
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts"))
import eingang as E  # noqa: E402
S = {}
for l in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(l)
    if e.get("url"): S[e["url"]] = e
ABRUF = f"Runner-Abruf 29.12.2026 (Lauf {sys.argv[2]})"; H, REG = "RECHERCHE_P34", "E342"
ZE = list(csv.DictReader(open(R / "paket34/arbeit/abgleich_at.csv", encoding="utf-8")))
M = [r for r in csv.DictReader(open(R / "paket3/out/master_3818_aktuell.csv", encoding="utf-8-sig")) if r["release_markt"] == "AT"]
A = {z["anbieter_id"]: z for z in csv.DictReader(open(R / "paket34/config/anbieter_vor_048.csv", encoding="utf-8"))}
entscheide = list(csv.DictReader(open(R / "paket34/config/entscheide_at.csv", encoding="utf-8"), delimiter="|"))
JAHR = re.compile(r"\b202[67]\b|\b\d{1,2}\.\d{1,2}\.2[67]\b")
glatt = lambda t: re.sub(r"\s+", " ", t).strip()
def schnitt(t, a, n):
    s = t[a:a + n]; return s[:s.rfind(" ")] if len(s) == n and " " in s else s
def zitat(zeilen):
    """Wörtlich aus dem Seitentext: Titelstelle und (falls nicht enthalten) Stelle mit Jahr 2026/27, ohne Copyright-Zeilen."""
    best = None
    for z in zeilen:
        t = glatt((S.get(z["url"], {}).get("volltext") or {}).get("text") or "")
        if len(t) < 200 or z["titelbeleg"] == "KEIN_TEXT": continue   # < 200 Zeichen = Prüf- oder Umleitungsseite
        p = t.lower().find(glatt(z["titel"]).lower()[:30]); q1 = schnitt(t, max(p, 0), 140); q2 = ""
        if not JAHR.search(q1):
            for m in JAHR.finditer(t):
                a = max(0, m.start() - 45); a = t.find(" ", a) + 1 if a else 0; s = schnitt(t, a, m.end() - a + 25)
                if re.search(r"©|copyright", s, re.I): continue
                q2 = s; break
        k = (z["titelbeleg"] == "WOERTLICH", bool(z["termin_ab_heute"]), bool(q2 or JAHR.search(q1)))
        if best is None or k > best[0]: best = (k, z["url"], q1, q2)
    return best
an, kl, liste = [], [], []; nxt = max(int(i[4:]) for i in A) + 1
namen = {E.norm_text(s): i for i, z in A.items() for s in json.loads(z["schreibweisen"])}
for d in entscheide:
    zz = [z for z in ZE if any(z["anbieter"].startswith(x) for x in d["suche"].split(";") if x)]
    mm = [r for r in M if r["anbieter_id"] == d["anbieter_id"]] if d["anbieter_id"] else []
    b = zitat(zz) if zz else None
    mm.sort(key=lambda r: r["titel"].startswith("BA "))   # Weiterbildung (E331) vor Bachelor
    if d["zitat"] == "MASTER": b = None
    elif d["zitat"]:
        u = next((z["url"] for z in zz if d["zitat"] in glatt((S.get(z["url"], {}).get("volltext") or {}).get("text") or "")), None)
        if not u: sys.exit(f"ABBRUCH: Zitat nicht im Text: {d['name']}")
        q = f"{ABRUF}, {u}: «{d['zitat']}»"
    if d["zitat"] not in ("", "MASTER"): pass
    elif b: q = f"{ABRUF}, {b[1]}: «{b[2]}»" + (f" … «{b[3]}»" if b[3] else "")
    elif mm: q = "Master Lauf 046: " + "; ".join(f"{r['id']} «{r['titel']}» ({r['url']})" for r in mm[:2])
    else: q = f"{ABRUF}: Seite nicht lesbar ({zz[0]['fehler'] or 'Prüfseite oder HTTP ' + str(zz[0]['http'])}), Fund laut AT_Suche_ChatGPT: {zz[0]['url']}"
    if d["status"] == "AUFGENOMMEN" and not mm and not (b and (b[3] or JAHR.search(b[2]))): sys.exit(f"ABBRUCH: kein Jahr belegt: {d['name']}")
    url = (b[1] if b else zz[0]["url"] if zz else mm[0]["url"]); host = re.sub(r"^https?://([^/]+).*", r"\1", url)
    i = d["anbieter_id"]
    if not i:
        if E.norm_text(d["name"]) in namen: sys.exit(f"ABBRUCH: Name schon vorhanden: {d['name']} {namen[E.norm_text(d['name'])]}")
        i = f"ANB-{nxt:04d}"; nxt += 1; an.append([i, "name", "(neu)", d["name"], H, REG, q, "P34 neu"])
        if host.endswith(".at"):
            an += [[i, "sitzland", "(neu)", "AT", "DOMAIN_E118", "E118", q, "P34 neu"], [i, "sitzland_beleg", "(neu)", f"Domain-Endung .at der Angebotsseite {host} (E118)", "DOMAIN_E118", "E118", q, "P34 neu"]]
        else: an.append([i, "sitzland", "(neu)", E.NE, H, REG, q, "P34 neu"])
    for f, v in (("typ", d["typ"]), ("bezug", d["bezug"]), ("status", d["status"]), ("status_grund", d["grund"])):
        if v: kl.append(["AT", i, f, "(neu)", v, H, REG, q, "P34 AT"])
    liste.append(dict(anbieter_id=i, name=d["name"], status=d["status"], grund=d["grund"], frage=d["frage"], zeilen_suche=len(zz), im_master=len(mm), url=url, beleg=q))
offen = {z["anbieter"] for z in ZE} - {z["anbieter"] for d in entscheide for z in ZE if any(z["anbieter"].startswith(x) for x in d["suche"].split(";") if x)}
if offen: sys.exit(f"ABBRUCH: Suchanbieter ohne Entscheid: {offen}")
fehlt = {r["anbieter_id"] for r in M} - {d["anbieter_id"] for d in entscheide}
if fehlt: sys.exit(f"ABBRUCH: Master-Anbieter ohne Entscheid: {fehlt}")
for n, kopf, rows in (("anbieter", E.KOPF_A, an), ("kernliste", E.KOPF_L, kl)):
    with open(R / f"eingang/048_20261229_{n}.csv", "w", encoding="utf-8", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(kopf); w.writerows(rows)
with open(R / "paket34/arbeit/kernliste_at_048.csv", "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(liste[0]), lineterminator="\n"); w.writeheader(); w.writerows(liste)
from collections import Counter
print(len(liste), Counter((x["status"], x["grund"], x["frage"]) for x in liste), "neue Anbieter", nxt - max(int(i[4:]) for i in A) - 1)
