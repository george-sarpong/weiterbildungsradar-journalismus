"""Paket 33 Tests (SPEZIFIKATION_PAKET33_20261130.md §6): K01 Altbestand von Master und Protokoll bytegleich mit c161845
(E347: neue Angebote ab Lauf 048 und die gewollte Archivierung von AT-PROD-OFFER-196, E346, werden herausgerechnet; jede andere Abweichung schlägt an),
K03 neue Codes KAMMER und KEIN_CH_ZUGANG angenommen, unbekannte abgelehnt. Nutzt den Prüfstand aus paket32/tests
(Eingang in temporärem Ordner, Repo bleibt unverändert). Aufruf (aus claude-work/): python3 -I paket33/tests/test_paket33.py"""
import csv, hashlib, io, pathlib, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "paket32/tests"))
import test_paket32 as T  # noqa: E402

SOLL_C161845 = {   # SHA-256 auf Commit c161845 (Vorprüfung P33 §1)
    "paket3/out/master_3818_aktuell.csv": "5d82d9a13ce26915bf3e07aea6f946d50db827a6ece68a4429e025e7d526f190",
    "paket3/out/master_nachtraege_protokoll.csv": "d5e603fcbecbf694f756a0ac59a934b00f1000ebe8fe5bdde220a856ba9c5f3f",
}
PROTOKOLL_ZEILEN = 14338   # Zeilen des Protokolls auf c161845; spätere Läufe hängen nur an
GEWOLLT = {("AT-PROD-OFFER-196", "publikationsstatus"): "HOLD",   # E346, Lauf 050
           ("AT-PROD-OFFER-196", "publikationsgrund"): "ARCHIV: österreichisches Recht, in der Schweiz nicht anwendbar (E345; E346)"}

# E360: gewollte Änderungen an bestehenden AT-Angeboten (Läufe 053 und 054), nur diese Kennungen werden zurückgerechnet
NACHGEFUEHRT = {f"AT-PROD-OFFER-{n}" for n in "008 015 028 036 049 051 084 135 138 204 212 215 218 222 134 168 186 191 198 201".split()}
PROTOKOLL_VOR_053 = 21856   # Zeilen des Protokolls nach Lauf 052 (mit Kopf)


def zurueck(z, ix):
    """Nimmt die Protokollzeilen ab Lauf 053 der Kennungen NACHGEFUEHRT in umgekehrter Reihenfolge zurück; der Wert muss dem Protokoll entsprechen."""
    zeile = {r[ix["id"]]: r for r in z}
    with open(R / "paket3/out/master_nachtraege_protokoll.csv", encoding="utf-8-sig", newline="") as f: p = list(csv.DictReader(f))[PROTOKOLL_VOR_053 - 1:]
    for q in reversed(p):
        if q["id"] not in NACHGEFUEHRT: continue
        r = zeile[q["id"]]; assert r[ix[q["feld"]]] == q["neu"], (q["id"], q["feld"])
        r[ix[q["feld"]]] = q["alt"]
        if q["h_feld"]: r[ix[q["h_feld"]]] = q["h_alt"]


def altbestand(pfad):
    """Bytes des Stands c161845, zurückgerechnet aus dem aktuellen Stand (E347)."""
    roh = (R / pfad).read_bytes()
    if "protokoll" in pfad: return b"".join(roh.splitlines(True)[:PROTOKOLL_ZEILEN])
    z = list(csv.reader(io.StringIO(roh.decode("utf-8"), newline=""))); ix = {c.lstrip("\ufeff"): i for i, c in enumerate(z[0])}
    neu = lambda k: k.startswith("NEU_") and k[4:].isdigit() and int(k[4:]) >= 48
    alt = [r for r in z[1:] if not neu(r[ix["kohorte"]])]
    zurueck(alt, ix)
    for r in alt:
        for (i, c), wert in GEWOLLT.items():
            if r[ix["id"]] == i and r[ix[c]] == wert and r[ix["h_" + c]] == "OWNER_E346": r[ix[c]], r[ix["h_" + c]] = "nicht erfasst", "LEER"
        if r[ix["h_ch_zugang"]] == "REGEL_E351":   # E351, Lauf 052
            r[ix["ch_zugang"]], r[ix["h_ch_zugang"]], r[ix["ch_zugang_regel"]] = "nicht erfasst", "LEER", "nicht erfasst"
    f = io.StringIO(newline=""); csv.writer(f, lineterminator="\n").writerows([z[0]] + alt)
    return f.getvalue().encode("utf-8")


F1, F2, OK = T.FREI1, T.FREI2, T.OK
TESTDATEI = "999_20271231_kernliste.csv"   # Datum nach dem jüngsten Lauf (K01 Laufnummern aufsteigend)


def lauf(zeilen):
    with tempfile.TemporaryDirectory() as t:
        e = pathlib.Path(t) / "eingang"; shutil.copytree(R / "eingang", e)
        (e / TESTDATEI).write_text("\n".join([T.KOPF] + zeilen) + "\n", encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(R / "scripts/eingang_pruefen.py"), "--eingang", str(e), "--kernliste", str(R / "daten/kernliste.csv")],
                              capture_output=True, text=True, cwd=R)
NEU_K = lambda a, typ="KAMMER", status="AUFGENOMMEN", extra=(): [OK("DE", a, "typ", "(neu)", typ), OK("DE", a, "bezug", "(neu)", "ALLGEMEIN"),
                                                                 OK("DE", a, "status", "(neu)", status)] + list(extra)
FAELLE = [
    ("K03 KAMMER angenommen", NEU_K(F1), None),
    ("K03 KEIN_CH_ZUGANG angenommen", NEU_K(F2, typ="STIFTUNG", status="NICHT_AUFGENOMMEN",
                                            extra=[OK("DE", F2, "status_grund", "(neu)", "KEIN_CH_ZUGANG")]), None),
    ("K03 Typ unbekannt abgelehnt", NEU_K(F1, typ="IHK"), "L05"),
    ("K03 Grund unbekannt abgelehnt", NEU_K(F2, status="NICHT_AUFGENOMMEN", extra=[OK("DE", F2, "status_grund", "(neu)", "KEIN_ZUGANG")]), "L05"),
    ("K03 KEIN_CH_ZUGANG nur bei NICHT_AUFGENOMMEN", NEU_K(F1, extra=[OK("DE", F1, "status_grund", "(neu)", "KEIN_CH_ZUGANG")]), "L06"),
]


def main():
    ok = n = 0
    for pfad, soll in SOLL_C161845.items():
        n += 1; ist = hashlib.sha256(altbestand(pfad)).hexdigest(); gut = ist == soll; ok += gut
        print(("PASS" if gut else "FAIL") + f" K01 {pfad}: Altbestand bytegleich mit c161845" + ("" if gut else f" (ist {ist[:12]}…)"))
    for name, zeilen, regel in FAELLE:
        n += 1; p = lauf(zeilen); out = p.stdout
        gut = p.returncode == 0 if regel is None else (p.returncode == 1 and f" {regel} " in out and TESTDATEI in out)
        ok += gut; print(("PASS " if gut else "FAIL ") + name + ("" if gut else "\n" + out[-600:]))
    print(f"{ok}/{n}")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
