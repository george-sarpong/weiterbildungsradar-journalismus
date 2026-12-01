"""Paket 32 Tests K03–K06 (SPEZIFIKATION_PAKET32_20261130.md §5): Fehlfälle L01–L08 je Regel, Gutfall, DJA-Fall,
Messung A. Kopiert den Eingang in einen temporären Ordner, legt dort eine Testdatei 999_20261231_kernliste.csv an und
ruft scripts/eingang_pruefen.py auf; das Repo bleibt unverändert. Aufruf (aus claude-work/): python3 -I paket32/tests/test_paket32.py"""
import csv, io, pathlib, shutil, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[2]
KOPF = "markt,anbieter_id,feld,alt,neu,herkunft,register_id,quelle,ursprung"
Q = "Testquelle https://example.org"
OK = lambda m, a, f, alt, neu, h="RECHERCHE_P32", r="E322", q=Q: f"{m},{a},{f},{alt},{neu},{h},{r},{q},test"
NEU = lambda a, extra=(), status="AUFGENOMMEN": [OK("DE", a, "typ", "(neu)", "PRIVAT"), OK("DE", a, "bezug", "(neu)", "ALLGEMEIN"),
                                              OK("DE", a, "status", "(neu)", status)] + list(extra)
# freie Kennungen ohne Kernliste-Eintrag: Anbieter aus CH (Markt DE ist für sie noch frei)
FREI1, FREI2 = "ANB-0001", "ANB-0002"
FAELLE = [  # (Name, Zeilen, erwartete Regel oder None)
    ("L01 Kopf", ["markt,anbieter_id,feld,alt,neu,herkunft,register_id,quelle", "x"], "L01"),
    ("L01 Feld", NEU(FREI1, [OK("DE", FREI1, "farbe", "(neu)", "rot")]), "L01"),
    ("L02 Kennung fehlt", NEU("ANB-9999"), "L02"),
    ("L03 Markt", [OK("XX", FREI1, "typ", "(neu)", "PRIVAT"), OK("XX", FREI1, "bezug", "(neu)", "ALLGEMEIN"), OK("XX", FREI1, "status", "(neu)", "AUFGENOMMEN")], "L03"),
    ("L04 Pflichtzeile fehlt", NEU(FREI1)[:2], "L04"),
    ("L04 schon vorhanden", NEU("ANB-0190"), "L04"),
    ("L04 Altwert falsch", [OK("DE", "ANB-0190", "status", "PRUEFEN", "NICHT_AUFGENOMMEN"), OK("DE", "ANB-0190", "status_grund", "", "OWNER")], "L04"),
    ("L04 doppelt in Datei", NEU(FREI1, [OK("DE", FREI1, "typ", "(neu)", "TRAINER")]), "L04"),
    ("L05 Typ", [OK("DE", FREI1, "typ", "(neu)", "SCHULE"), OK("DE", FREI1, "bezug", "(neu)", "ALLGEMEIN"), OK("DE", FREI1, "status", "(neu)", "AUFGENOMMEN")], "L05"),
    ("L06 Grund fehlt", NEU(FREI1, status="NICHT_AUFGENOMMEN"), "L06"),
    ("L06 Grund zu viel", NEU(FREI1, [OK("DE", FREI1, "status_grund", "(neu)", "OWNER")]), "L06"),
    ("L07 ERFASST ohne Datum", [OK("DE", "ANB-0190", "abdeckung", "OFFEN", "ERFASST")], "L07"),
    ("L07 Datum nach Lauf", [OK("DE", "ANB-0190", "abdeckung", "OFFEN", "ERFASST"), OK("DE", "ANB-0190", "abdeckung_am", "", "2027-01-01")], "L07"),
    ("L07 nicht aufgenommen", [OK("DE", "ANB-0172", "abdeckung", "OFFEN", "KEIN_PASSENDES_ANGEBOT"), OK("DE", "ANB-0172", "abdeckung_am", "", "2026-11-30")], "L07"),
    ("K05 DJA ohne DE-Angebot", [OK("DE", "ANB-0075", "abdeckung", "OFFEN", "ERFASST"), OK("DE", "ANB-0075", "abdeckung_am", "", "2026-11-30")], "L07"),
    ("L08 wie oben", NEU(FREI1, [OK("DE", FREI1, "kursuebersicht", "(neu)", "https://x.de", q="wie oben")]), "L08"),
    ("L08 Herkunft", NEU(FREI1, [OK("DE", FREI1, "kursuebersicht", "(neu)", "https://x.de", h="ERFUNDEN")]), "L08"),
    ("L08 Register", NEU(FREI1, [OK("DE", FREI1, "kursuebersicht", "(neu)", "https://x.de", r="E999")]), "L08"),
    ("L05 Kursübersicht keine Adresse", NEU(FREI1, [OK("DE", FREI1, "kursuebersicht", "(neu)", "blabla")]), "L05"),
    ("H3 Ausgangsstand ungültig", ["@BASIS", "DE,ANB-0001,XYZ,ALLGEMEIN,AUFGENOMMEN,,OFFEN,,nicht erfasst,RECHERCHE_P32,E322,x"], "L05"),
    ("H3 Ausgangsstand Markt", ["@BASIS", "ZZ,ANB-0001,PRIVAT,ALLGEMEIN,AUFGENOMMEN,,OFFEN,,nicht erfasst,RECHERCHE_P32,E322,x"], "L03"),
    ("K04 Gutfall", NEU(FREI1) + NEU(FREI2, [OK("DE", FREI2, "status_grund", "(neu)", "NUR_AUSBILDUNG")], status="NICHT_AUFGENOMMEN")
        + [OK("DE", "ANB-0190", "abdeckung", "OFFEN", "ERFASST"), OK("DE", "ANB-0190", "abdeckung_am", "", "2026-11-30"),
           OK("DE", "ANB-0173", "abdeckung", "OFFEN", "KEIN_PASSENDES_ANGEBOT"), OK("DE", "ANB-0173", "abdeckung_am", "", "2026-11-30")], None),
]


def lauf(zeilen):
    with tempfile.TemporaryDirectory() as t:
        e = pathlib.Path(t) / "eingang"; shutil.copytree(R / "eingang", e); basis = R / "daten/kernliste.csv"
        if zeilen and zeilen[0] == "@BASIS":   # Gegenprüfung H3: ungültiger Ausgangsstand, gültige Laufdatei
            basis = pathlib.Path(t) / "kernliste.csv"
            basis.write_text((R / "daten/kernliste.csv").read_text(encoding="utf-8") + "\n".join(zeilen[1:]) + "\n", encoding="utf-8")
            zeilen = NEU(FREI2)
        kopf = [] if zeilen and zeilen[0].startswith("markt,") else [KOPF]
        (e / "999_20261231_kernliste.csv").write_text("\n".join(kopf + zeilen) + "\n", encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(R / "scripts/eingang_pruefen.py"), "--eingang", str(e), "--kernliste", str(basis)],
                              capture_output=True, text=True, cwd=R)


def main():
    ok = 0
    for name, zeilen, regel in FAELLE:
        p = lauf(zeilen); out = p.stdout
        if regel is None:
            soll = sum(1 for z in csv.DictReader(open(R / "paket3/out/kernliste_aktuell.csv", encoding="utf-8")) if z["markt"] == "DE" and z["status"] == "AUFGENOMMEN") + 1
            gut = p.returncode == 0 and f"KERNLISTE DE ALLE: abgedeckt 2 von {soll} " in out
        else:
            datei = "FEHLER kernliste.csv:" if zeilen[0] == "@BASIS" else "999_20261231_kernliste.csv"
            gut = p.returncode == 1 and f" {regel} " in out and datei in out
        ok += gut
        print(("PASS " if gut else "FAIL ") + name + ("" if gut else "\n" + out[-600:]))
    print(f"{ok}/{len(FAELLE)}")
    sys.exit(0 if ok == len(FAELLE) else 1)


if __name__ == "__main__":
    main()
