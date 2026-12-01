"""P33 Lauf 047: Lesestapel für die Prüf-Agenten kürzen und neu aufteilen (Kontext je Agent begrenzen).
Je Seite höchstens SEITE Zeichen, je Kandidat höchstens KAND Zeichen (Seiten mit Text zuerst in Abrufreihenfolge),
Stapel bis rund ZIEL Bytes. Die Zitatprüfung (stapel.py zitate) läuft weiter gegen den vollen Runner-Text.
Aufruf: python3 -I paket33/scripts/stapel_kuerzen.py <Stapelordner alt> <Stapelordner neu> (beide ausserhalb des Repos)"""
import json, pathlib, sys
SEITE, KAND, ZIEL = 15000, 45000, 160000
alt, neu = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); neu.mkdir(parents=True, exist_ok=True)
eintraege = [json.loads(l) for p in sorted(alt.glob("stapel_*.jsonl")) for l in open(p, encoding="utf-8")]
stapel, akt, groesse = [], [], 0
for e in eintraege:
    rest = KAND
    for s in e["seiten"]:
        t = (s.get("text") or "")[:min(SEITE, max(rest, 0))]
        if len(s.get("text") or "") > len(t): s["gekuerzt"] = True
        s["text"] = t; rest -= len(t)
    z = json.dumps(e, ensure_ascii=False) + "\n"
    if akt and groesse + len(z.encode()) > ZIEL: stapel.append(akt); akt, groesse = [], 0
    akt.append(z); groesse += len(z.encode())
if akt: stapel.append(akt)
for n, s in enumerate(stapel, 1): (neu / f"stapel_{n:02d}.jsonl").write_text("".join(s), encoding="utf-8")
print(f"OK {len(eintraege)} Kandidaten in {len(stapel)} Stapeln → {neu}")
