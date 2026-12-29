"""P34 AT: ChatGPT-Suche gegen Runner-Text, Master (AT) und Anbieter-Tabelle. Aufruf: abgleich_at.py <abruf.jsonl ausserhalb Repo>"""
import csv, json, pathlib, re, sys, difflib, html, unicodedata
from urllib.parse import urlsplit
R = pathlib.Path(__file__).resolve().parents[2]
def N(s): return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", html.unescape(s or "").lower().replace("ß", "ss")).encode("ascii", "ignore").decode()).strip()
def U(u): return re.sub(r"^https?://(www\.)?", "", (u or "").split("#")[0].strip().lower()).rstrip("/")
def H(u): return re.sub(r"^www\.", "", urlsplit(u).netloc.lower())
seiten = {}
for l in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(l)
    if e.get("url"): seiten[e["url"]] = e
Z = list(csv.DictReader(open(R / "paket34/input/AT_Suche_ChatGPT_20261224.csv", encoding="utf-8-sig")))
M = [r for r in csv.DictReader(open(R / "paket3/out/master_3818_aktuell.csv", encoding="utf-8-sig")) if r["release_markt"] == "AT"]
AT = list(csv.DictReader(open(R / "paket3/out/anbieter_aktuell.csv", encoding="utf-8-sig")))
hostid = {}
for r in M: hostid.setdefault(H(r["url"]), set()).add(r["anbieter_id"])
schreib = {N(s): a["anbieter_id"] for a in AT for s in json.loads(a["schreibweisen"])}
D = re.compile(r"\b(\d{1,2})\.\s?(\d{1,2})\.\s?(20\d\d|2[5-8])\b"); I = re.compile(r"\b(202[5-8])-(\d\d)-(\d\d)\b"); W = "januar|jänner|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember".split("|")
DM = re.compile(r"\b(\d{1,2})\.\s?(" + "|".join(W) + r")\s?(202[5-8])", re.I)
mon = {w: i for i, w in enumerate("januar februar märz april mai juni juli august september oktober november dezember".split(), 1)}; mon["jänner"] = 1
def daten(t):
    d = {f"{int(y) if len(y) == 4 else 2000 + int(y)}-{int(m):02d}-{int(x):02d}" for x, m, y in D.findall(t) if 1 <= int(m) <= 12 and int(x) <= 31}
    d |= {"-".join(x) for x in I.findall(t)} | {f"{y}-{mon[m.lower()]:02d}-{int(x):02d}" for x, m, y in DM.findall(t)}
    return sorted(x for x in d if "2025-01-01" <= x <= "2028-12-31")
aus = []
for i, r in enumerate(Z, 1):
    u = (r["kurs_url"].strip() or r["quelle_url"].strip()).split("#")[0]; e = seiten.get(u, {}); v = e.get("volltext") or {}
    t = v.get("text") or ""; ganz = " ".join([v.get("titel") or "", v.get("h1") or "", t]); nt = N(ganz); ti = N(r["kurs_titel"])
    w = [x for x in ti.split() if len(x) > 3]; q = sum(x in nt for x in w) / len(w) if w else 0
    beleg = "KEIN_TEXT" if not t else "WOERTLICH" if ti and ti in nt else "TEILWEISE" if q >= .7 else "NICHT_GEFUNDEN"
    ds = daten(ganz); kd = [x for x in ds if x >= "2026-12-29"]
    ids = hostid.get(H(u), set()) | hostid.get(H(r["anbieter_url"]), set()); aid = schreib.get(N(r["anbieter"])) or (sorted(ids)[0] if len(ids) == 1 else "")
    best, bm, art = 0, None, ""
    for m in M:
        if m["anbieter_id"] != aid and H(m["url"]) != H(u): continue
        s = difflib.SequenceMatcher(None, ti, N(m["titel"])).ratio()
        if U(m["url"]) == U(u) and U(u).count("/") and s < .85: s = max(s, .84)
        if s > best: best, bm = s, m
    if bm and best >= .85: art = "BEKANNT"
    elif bm and best >= .65: art = "PRUEFEN"
    else: art = "NEU"
    aus.append(dict(kid=f"AT-S-{i:03d}", segment=r["segment"], anbieter=r["anbieter"], anbieter_id=aid, titel=r["kurs_titel"], url=u, http=e.get("status", ""), fehler=e.get("fehler") or "",
        titelbeleg=beleg, termin_ab_heute=kd[0] if kd else "", letztes_datum=ds[-1] if ds else "", master=art, master_id=bm["id"] if bm and art != "NEU" else "", master_titel=bm["titel"] if bm and art != "NEU" else "", naehe=f"{best:.2f}", ort=r["ort"], format=r["format"], thema=r["thema"]))
p = R / "paket34/arbeit/abgleich_at.csv"
with open(p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, list(aus[0]), lineterminator="\n"); w.writeheader(); w.writerows(aus)
from collections import Counter
for k in ("titelbeleg", "master", "http", "fehler"): print(k, Counter(str(a[k])[:60] for a in aus).most_common(12))
print("Termin ab heute", sum(bool(a["termin_ab_heute"]) for a in aus), "| nur vergangene Daten", sum(bool(a["letztes_datum"]) and not a["termin_ab_heute"] for a in aus), "| ohne Datum", sum(not a["letztes_datum"] for a in aus))
print("Master-AT wiedergefunden", len({a["master_id"] for a in aus if a["master"] == "BEKANNT"}), "von", len(M))
print("Anbieter ohne ID", len({a["anbieter"] for a in aus if not a["anbieter_id"]}))
