"""P34 Lauf 052 (E349–E351): Owner-Antworten vom 30.12.2026. CH-Zugang nach E321 für österreichische Angebote (E351) und ein neues Angebot (E350).
Aufruf (aus claude-work/): python3 -I paket34/scripts/lauf_052.py"""
import csv, json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[2]
rd = lambda p: list(csv.DictReader(open(R / p, encoding="utf-8-sig")))
M = [r for r in rd("paket3/out/master_3818_aktuell.csv") if r["market"] == "AT" and r["publikationsstatus"] != "HOLD" and r["ch_zugang"] == "nicht erfasst"]
REGEL = "Anmeldung offen, keine Beschränkung auf Wohnsitz, Mitgliedschaft, Arbeitgeber oder Förderung genannt (E321, für AT E351)"
# 051er Angebote ohne ausreichenden Beleg: Ausschreibung für Medien in Österreich, Anmeldung noch nicht offen, kein Anmeldehinweis im Seitentext, Preis und Ort nicht lesbar, Nichtmitglieder nicht geregelt
OFFEN = {f"AT-PROD-OFFER-{n}" for n in (227, 238, 272, 275, 313, 317, 319)}
JA = re.compile(r"^(Öffentlich buchbar( mit publizierten Voraussetzungen)?\.|Öffentliche Bewerbung (erforderlich|mit Zulassungsvoraussetzungen)\.|Fortlaufende Bewerbung möglich\.)")
Z, rest = [], []
for r in M:
    neu = r["kohorte"] == "NEU_051"
    if (neu and r["id"] in OFFEN) or (not neu and not JA.match(r["zugang_text"])): rest.append((r["id"], r["titel"][:50], r["zugang_text"][:90])); continue
    q = f"{r['url']} (geprüft {r['geprueft_am']}): Zugang «{r['zugang_text'].split(' Schweizer Zugang:')[0]}»"
    for f, w in (("ch_zugang", "JA"), ("ch_zugang_regel", REGEL)): Z.append([r["id"], f, "nicht erfasst", w, "", "REGEL_E351", "E351", q, "", "", "P34 AT Lauf 052"])
with open(R / "eingang/052_20261230_korrekturen.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("id,feld,alt,neu,alt_anzeige,herkunft,register_id,quelle,url_status,url_geprueft_am,ursprung".split(",")); w.writerows(Z)
v = next(x for x in rd("eingang/051_20261229_neue_angebote.csv") if x["id"] == "AT-PROD-OFFER-229")  # Vorlage: Spaltenfolge und HYBRID-Lieferform
o = json.loads(v["preis_optionen"])[0]
def tarif(b, klasse, label): return {**o, "amount": b, "tariffClass": klasse, "tariffLabel": label, "eligibilityType": "NONE", "eligibilityValue": None, "taxMode": "UNSPECIFIED", "taxRate": None}
u = "https://www.donau-uni.ac.at/de/studium/wissenstransfer---storytelling-.html"
v.update(id="AT-PROD-OFFER-320", kohorte="NEU_052", anbieter="Universität für Weiterbildung Krems", anbieter_id="ANB-1490", titel="Wissenstransfer und Storytelling im Kultur- und Wissenschaftsbereich",
    beschreibung="Weiterbildungsmodul mit 6 ECTS zu Storytelling, Medientheorie und Wissensvermittlung für Museen, Wissenschaftskommunikation und Kreativbereiche; keine Vorkenntnisse nötig.",
    url=u, sprache="DE|EN", niveau="nicht erfasst", fokus="MEDIENPRAXIS", dauer="3 Tage, berufsbegleitend (6 ECTS)", termin_text="Start 10.06.2027, Donnerstag bis Samstag", start_datum="2027-06-10", end_datum="nicht erfasst",
    durchfuehrungen="nicht erfasst", ort_text="Krems", durchfuehrungsort_sicherheit="ORT_GENANNT", preis_text="EUR 580 (Teilnahme); EUR 280 nur zuhören; EUR 980 mit Zertifikat und Note", preis_kategorie="MEHRERE_TARIFE",
    preis_optionen=json.dumps([tarif(580.0, "REGULAR", "Teilnahme mit Workshops"), tarif(280.0, "REGULAR", "Nur zuhören"), tarif(980.0, "REGULAR", "Mit Zertifikat und Note")], ensure_ascii=False),
    zugang_text="Öffentlich ausgeschrieben, Anmeldung beim Anbieter; keine Vorkenntnisse verlangt.", geprueft_am="2026-12-29", pruefen_ab="2027-05-20", release_herkunft="LAUF_052_AT_E350",
    ch_zugang="JA", ch_zugang_regel=REGEL, herkunft="ANBIETERSEITE_P34", register_id="E350",
    quelle=f"{u} (Runner-Abruf 2026-12-29, Lauf 52626507548): «Dauer 3 Tage, berufsbegleitend Start 10. Juni 2027 Sprache Deutsch oder Englisch»; «Teilnehmer_in – 580 €»",
    scope_code="GRENZFALL_E179", scope_begruendung="Storytelling und Wissensvermittlung für Fachleute aus Wissenschaft und Kultur; Owner-Entscheid E350", ursprung="P34 AT Lauf 052 AT-S-321")
with open(R / "eingang/052_20261230_neue_angebote.csv", "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(v), lineterminator="\n"); w.writeheader(); w.writerow(v)
print(len(Z) // 2, "Angebote mit CH-Zugang JA,", len(rest), "bleiben nicht erfasst:"); [print("  ", *x, sep=" | ") for x in rest]
