"""Monatsbuild: ein Befehl für das hochladbare Release (E296, E312). Schritte, je mit Abbruch bei Fehler:
1. paket29/scripts/build_release_p29.py <Stichtag> <Ziel>   (Bau, Bauprotokoll)
2. paket29/scripts/optimiere_release.py <Ziel>              (Unterseiten auf styles-v24.css, SHA256SUMS.txt neben website/, E296)
3. paket29/scripts/seiten_release.py <Ziel>                 (Fusszeile = Build-Stichtag, Methodik, Sitemap, E311, E312)
4. Prüfsummen gegen website/ prüfen, ZIP <Ziel>/mediaskills_monatsbuild_<JJJJMMTT>.zip mit website/ und SHA256SUMS.txt
   (feste Reihenfolge und Zeitstempel aus dem Stichtag, damit zwei Bauten bytegleich sind).
Tests (test_paket29.py, Anzeige, Stufe 1) laufen weiter auf dem Ergebnis von Schritt 1 bzw. dem P28-Bau.
Aufruf (aus claude-work/): NODE_PATH=<nm> python3 -I paket29/scripts/release_monat.py JJJJ-MM-TT <Ziel>"""
import datetime, hashlib, pathlib, subprocess, sys, zipfile

sys.dont_write_bytecode = True
HIER = pathlib.Path(__file__).resolve().parent


def lauf(*a):
    r = subprocess.run([sys.executable, "-I", *map(str, a)], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    if r.returncode: sys.exit(f"ABBRUCH in {pathlib.Path(a[0]).name} (Code {r.returncode})")


def main():
    st, ziel = datetime.date.fromisoformat(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
    lauf(HIER / "build_release_p29.py", st.isoformat(), ziel)
    lauf(HIER / "optimiere_release.py", ziel)
    lauf(HIER / "seiten_release.py", ziel)
    web = ziel / "website"; summen = (ziel / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    dateien = sorted(p for p in web.iterdir() if p.is_file())
    soll = {f"{hashlib.sha256(p.read_bytes()).hexdigest()}  website/{p.name}" for p in dateien}
    if set(summen) != soll or len(summen) != len(dateien): sys.exit("ABBRUCH: SHA256SUMS.txt passt nicht zu website/")
    z = ziel / f"mediaskills_monatsbuild_{st.strftime('%Y%m%d')}.zip"; zeit = (st.year, st.month, st.day, 0, 0, 0)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, inhalt in [(f"website/{p.name}", p.read_bytes()) for p in dateien] + [("SHA256SUMS.txt", (ziel / "SHA256SUMS.txt").read_bytes())]:
            i = zipfile.ZipInfo(name, zeit); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; zf.writestr(i, inhalt)
    print(f"OK Release {st}: {len(dateien)} Dateien in website/, {sum(p.stat().st_size for p in dateien)} Byte, ZIP {z.name} {hashlib.sha256(z.read_bytes()).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
