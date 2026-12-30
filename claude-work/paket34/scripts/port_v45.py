"""Paket 34 (E351–E353): app-v45.js aus app-v44.js. Einzige Änderung: Wortlaut des CH-Zugangs auf der Karte.
Kurs mit Ort in der Schweiz wie bisher; Kurs im Ausland; nur online. Ohne Ort und ohne Online-Kennung «ja (Anmeldung offen)».
Aufruf (aus claude-work/): python3 -I paket34/scripts/port_v45.py  → paket34/website/app-v45.js"""
import hashlib, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]
QUELLE, ZIEL = R / "paket29/website/app-v44.js", R / "paket34/website/app-v45.js"
QUELLE_SHA = "a417dff1c571c3081e77b9268c0407f3a06aaba741230c151fbdeffaec226519"
ALT = '''  // CH-Zugang nur aus CH-Durchführungsort (E066), nie aus dem Anbieterland (E030).
  const chAccessLabel = offer => laender(offer).chZugang === "JA" ? "ja (Ort in der Schweiz)" : NOT_RECORDED;
'''
NEU = '''  // CH-Zugang aus CH-Durchführungsort (E066) oder offener Anmeldung (E321, E351), nie aus dem Anbieterland (E030); Wortlaut E353.
  const chAccessLabel = offer => {
    if (laender(offer).chZugang !== "JA") return NOT_RECORDED;
    const countries = isoCodes(laender(offer).ortLand);
    if (countries.includes("CH")) return "ja (Ort in der Schweiz)";
    if (countries.length) return "ja (Anmeldung offen, Kurs im Ausland)";
    return placeOnline(offer) ? "ja (online)" : "ja (Anmeldung offen)";
  };
'''
b = QUELLE.read_bytes()
if hashlib.sha256(b).hexdigest() != QUELLE_SHA: sys.exit("ABBRUCH: app-v44.js geändert")
t = b.decode("utf-8")
if t.count(ALT) != 1: sys.exit("ABBRUCH: Fundstelle nicht genau einmal")
ZIEL.write_text(t.replace(ALT, NEU), encoding="utf-8", newline="")
print("OK", ZIEL.name, hashlib.sha256(ZIEL.read_bytes()).hexdigest())
