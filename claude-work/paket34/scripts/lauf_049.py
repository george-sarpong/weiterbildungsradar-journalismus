"""P34 Lauf 049 (E344, E345): Owner-Antworten vom 29.12.2026 auf die Regelfragen zur Kernliste AT. NACHWUCHS (Frage 4) bleibt PRUEFEN.
Schreibt eingang/049_20261229_kernliste.csv und paket34/arbeit/kurse_at_vorbereitet.csv. Aufruf: lauf_049.py <abruf.jsonl>"""
import csv, json, pathlib, re, sys
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts"))
import eingang as E  # noqa: E402
K = list(csv.DictReader(open(R / "paket34/arbeit/kernliste_at_048.csv", encoding="utf-8")))
CHAT = "Owner-Antwort 29.12.2026, Chat «weiter»"
AUS = {  # Name: (Grund, Register, Begründung)
    "radio AGORA 105,5": ("KEIN_PASSENDER_KURS", "E344", "Antwort 1; Ausnahme laut Vorlage: Seite und Termine von 2021"),
    "Wirtschaftsakademie Wien": ("AUSSERHALB_SCOPE", "E345", "Antwort 3: österreichisches Recht"),
    "Lightbox Academy": ("AUSSERHALB_SCOPE", "E344", "Antwort 3, wie empfohlen nicht aufgenommen: Kalkulation für Fotografie, Make-up und Styling ohne Medienbezug (E180)"),
    "Presseclub Concordia": ("KEIN_PASSENDER_KURS", "E345", "Antwort 3 angewendet: einziger belegter Kurs ist Urheber- und Medienrecht in Österreich")}
AN = {"OHNE_TERMIN": "Antwort 1 «ja»", "NICHT_LESBAR": "Antwort 2 «ja»: aufnehmen, Kurse erst nach Beleg", "WISSENSCHAFT": "Antwort 5 «ja»",
      "LITERARISCH": "Antwort 6 «Lektorat ja»: nur Lektoratskurse", "HONORAR": "Antwort 3: Kalkulation für Filmschaffende, im Text keine Bindung an österreichisches Recht, in der Schweiz anwendbar"}
kl, neu = [], {}
for z in K:
    alt = z["status"]; n = z["name"]
    if n in AUS: s, (g, reg, t) = "NICHT_AUFGENOMMEN", AUS[n]
    elif alt == "PRUEFEN" and z["frage"] in AN: s, g, reg, t = "AUFGENOMMEN", "", "E345" if z["frage"] == "HONORAR" else "E344", AN[z["frage"]]
    else: neu[n] = alt; continue
    neu[n] = s; kl.append(["AT", z["anbieter_id"], "status", alt, s, "OWNER_" + reg, reg, f"{CHAT}: {t}", "P34 AT"])
    if g: kl.append(["AT", z["anbieter_id"], "status_grund", "", g, "OWNER_" + reg, reg, f"{CHAT}: {t}", "P34 AT"])
with open(R / "eingang/049_20261229_kernliste.csv", "w", encoding="utf-8", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(E.KOPF_L); w.writerows(kl)
# Kurse vorbereiten
S = {}
for l in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(l)
    if e.get("url"): S[e["url"]] = e
D = list(csv.DictReader(open(R / "paket34/config/entscheide_at.csv", encoding="utf-8"), delimiter="|"))
RECHT = re.compile(r"(?<!sp)recht|urheber", re.I)   # nicht «Sprechtraining»; LEKT = re.compile("lektorat", re.I)
aus = []
for a in csv.DictReader(open(R / "paket34/arbeit/abgleich_at.csv", encoding="utf-8")):
    n = next(d["name"] for d in D if any(a["anbieter"].startswith(x) for x in d["suche"].split(";") if x))
    if a["master"] == "BEKANNT": st = "SCHON_IM_MASTER"
    elif neu[n] != "AUFGENOMMEN": st = "ANBIETER_" + neu[n]
    elif RECHT.search(a["titel"]): st = "RECHT_E345"
    elif n == "Textariat" and not LEKT.search(a["titel"]): st = "NICHT_LEKTORAT_E344"
    elif a["titelbeleg"] not in ("WOERTLICH", "TEILWEISE"): st = "UNBELEGT"
    elif a["master"] == "PRUEFEN": st = "TITEL_VERGLEICHEN"
    elif a["termin_ab_heute"]: st = "BEREIT_DATUM_ZUORDNEN"
    elif a["letztes_datum"]: st = "NUR_VERGANGENE_DATEN"
    else: st = "OHNE_DATUM"
    aus.append(dict(kid=a["kid"], anbieter=n, titel=a["titel"], url=a["url"], stand=st, datum_auf_seite=a["termin_ab_heute"], master_id=a["master_id"]))
with open(R / "paket34/arbeit/kurse_at_vorbereitet.csv", "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(aus[0]), lineterminator="\n"); w.writeheader(); w.writerows(aus)
from collections import Counter
print(Counter(neu.values())); print(Counter(x["stand"] for x in aus)); print([x["kid"] + " " + x["titel"][:60] for x in aus if x["stand"] == "RECHT_E345"])
