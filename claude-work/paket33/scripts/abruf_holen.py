"""P33: verschlüsseltes Abruf-Ergebnis (Workflow p30-pruefung, volltext=ja) aus dem Laufprotokoll holen und entschlüsseln.
Seitentexte bleiben ausserhalb des Repos (E260, E273); ins Repo geht nur die Abrufliste ohne Text.
Aufruf (aus claude-work/): python3 -I paket33/scripts/abruf_holen.py <Lauf-ID> <privater Schlüssel> <Zielordner ausserhalb des Repos>"""
import base64, gzip, json, os, pathlib, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "paket30/scripts"))
import uebergabe as U  # noqa: E402

lauf, priv, ziel = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]).resolve()
if str(ziel).startswith(str(R.parent)): sys.exit("ABBRUCH: Zielordner liegt im Repo")
env = {k: v for k, v in os.environ.items() if k != "GH_TOKEN"}
log = subprocess.run(["gh", "run", "view", lauf, "-R", "george-sarpong/weiterbildungsradar-journalismus", "--log"],
                     capture_output=True, text=True, check=True, env=env).stdout
k = re.search(r"P30KEY ([A-Za-z0-9+/=]+)\s*$", log, re.M).group(1)
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "k.enc").write_bytes(base64.b64decode(k)); (tmp / "a.enc").write_bytes(U.lies_text(log))
subprocess.run(["openssl", "pkeyutl", "-decrypt", "-inkey", priv, "-pkeyopt", "rsa_padding_mode:oaep", "-in", tmp / "k.enc", "-out", tmp / "k.bin"], check=True)
subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-pass", f"file:{tmp / 'k.bin'}", "-in", tmp / "a.enc", "-out", tmp / "a.jsonl"], check=True)
ziel.mkdir(parents=True, exist_ok=True)
roh = (tmp / "a.jsonl").read_text(encoding="utf-8")
(ziel / f"abruf_{lauf}.jsonl").write_text(roh, encoding="utf-8")
for p in tmp.iterdir(): p.unlink()
zeilen = [json.loads(l) for l in roh.splitlines() if l.strip()]
aus = R / "paket33/out/abruf"; aus.mkdir(parents=True, exist_ok=True)
with gzip.open(aus / f"abruf_{lauf}.jsonl.gz", "wt", encoding="utf-8", compresslevel=9) as g:
    for e in zeilen:
        e = dict(e); e.pop("volltext", None); g.write(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n")
mit = sum(1 for e in zeilen if (e.get("volltext") or {}).get("text"))
print(f"OK {len(zeilen) - 1} Adressen, {mit} mit Text → {ziel}; Liste ohne Text → {aus}")
