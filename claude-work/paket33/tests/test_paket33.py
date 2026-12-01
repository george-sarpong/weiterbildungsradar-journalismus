"""Paket 33 Tests (SPEZIFIKATION_PAKET33_20261130.md §6): K01 Master und Protokoll bytegleich mit c161845,
K03 neue Codes KAMMER und KEIN_CH_ZUGANG angenommen, unbekannte abgelehnt. Nutzt den Prüfstand aus paket32/tests
(Eingang in temporärem Ordner, Repo bleibt unverändert). Aufruf (aus claude-work/): python3 -I paket33/tests/test_paket33.py"""
import hashlib, pathlib, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "paket32/tests"))
import test_paket32 as T  # noqa: E402

SOLL_C161845 = {   # SHA-256 auf Commit c161845 (Vorprüfung P33 §1)
    "paket3/out/master_3818_aktuell.csv": "5d82d9a13ce26915bf3e07aea6f946d50db827a6ece68a4429e025e7d526f190",
    "paket3/out/master_nachtraege_protokoll.csv": "d5e603fcbecbf694f756a0ac59a934b00f1000ebe8fe5bdde220a856ba9c5f3f",
}
F1, F2, OK = T.FREI1, T.FREI2, T.OK
TESTDATEI = "999_20261231_kernliste.csv"   # Datum nach dem jüngsten Lauf (K01 Laufnummern aufsteigend)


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
        n += 1; ist = hashlib.sha256((R / pfad).read_bytes()).hexdigest(); gut = ist == soll; ok += gut
        print(("PASS" if gut else "FAIL") + f" K01 {pfad} bytegleich mit c161845" + ("" if gut else f" (ist {ist[:12]}…)"))
    for name, zeilen, regel in FAELLE:
        n += 1; p = lauf(zeilen); out = p.stdout
        gut = p.returncode == 0 if regel is None else (p.returncode == 1 and f" {regel} " in out and TESTDATEI in out)
        ok += gut; print(("PASS " if gut else "FAIL ") + name + ("" if gut else "\n" + out[-600:]))
    print(f"{ok}/{n}")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
