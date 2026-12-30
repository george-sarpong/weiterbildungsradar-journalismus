// Paket 34 (E351, E353): app-v45.js gegen app-v44.js auf demselben Release. Erwartung je Karte aus dem Master, nicht aus der App.
// Aufruf (aus claude-work/): TZ=Europe/Zurich NODE_PATH=<nm> REL=<release-ordner> S=JJJJ-MM-TT node paket34/tests/test_chzugang_v45.js
"use strict";
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process"), { JSDOM } = require("jsdom");
const CW = path.resolve(__dirname, "../.."), WEB = path.join(path.resolve(process.env.REL), "website"), S = process.env.S;
const read = p => fs.readFileSync(p, "utf8"), idx = read(path.join(WEB, "index.html"));
const skr = [...idx.matchAll(/<script src="([^"]+)"><\/script>/g)].map(m => m[1]);
const master = JSON.parse(execFileSync("python3", ["-I", "-c", "import csv,json,sys\ncsv.field_size_limit(10**9)\nprint(json.dumps({r['id']:[r['ch_zugang'],r['durchfuehrungsort_land'],r['durchfuehrungsort_sicherheit']] for r in csv.DictReader(open('paket3/out/master_3818_aktuell.csv',encoding='utf-8-sig'))}))"], { cwd: CW, maxBuffer: 1e9 }));
const soll = id => { const [z, land, grad] = master[id];
  if (z !== "JA") return "CH-Zugang: keine Angabe";
  if (land.split("|").includes("CH")) return "CH-Zugang: ja (Ort in der Schweiz)";
  if (land !== "nicht erfasst") return "CH-Zugang: ja (Anmeldung offen, Kurs im Ausland)";
  return grad === "NUR_ONLINE" ? "CH-Zugang: ja (online)" : "CH-Zugang: ja (Anmeldung offen)"; };
function karten(app) {
  const w = new JSDOM(idx.replace(/<script src="[^"]+"><\/script>/g, ""), { url: "https://mediaskills.ch/", runScripts: "outside-only", pretendToBeVisual: true }).window, err = [];
  w.addEventListener("error", e => err.push(e.message));
  w.eval(`(()=>{const R=Date,F=new R("${S}T12:00:00").getTime();class D extends R{constructor(...a){a.length?super(...a):super(F)}static now(){return F}}window.Date=D})()`);
  for (const f of skr.slice(0, -1)) w.eval(read(path.join(WEB, f)));
  w.eval(app);
  return { err, k: [...w.document.querySelectorAll("#cards article.card")].map(c => { const b = [...c.querySelectorAll(".badge")].map(x => x.textContent.trim()); const z = b.filter(x => x.startsWith("CH-Zugang:"));
    return { id: c.dataset.offerId, z, rest: c.innerHTML.replace(/CH-Zugang: [^<]*/, "") }; }) };
}
let fehl = 0; const check = (n, ok, d = "") => { if (!ok) fehl++; console.log(`${ok ? "PASS" : "FAIL"} ${n} ${d}`); };
const neu = karten(read(path.join(WEB, skr.at(-1)))), alt = karten(read(path.join(CW, "paket29/website/app-v44.js")));
const zahl = {}; for (const c of neu.k) zahl[c.z[0]] = (zahl[c.z[0]] || 0) + 1;
check("Z01 Release lädt app-v45.js", skr.at(-1) === "app-v45.js");
check("Z02 Wortlaut je Karte = Soll aus dem Master", neu.k.length > 0 && neu.k.every(c => c.z.length === 1 && c.z[0] === soll(c.id)), JSON.stringify(zahl));
check("Z03 übriger Karteninhalt und Reihenfolge wie app-v44", JSON.stringify(neu.k.map(c => [c.id, c.rest])) === JSON.stringify(alt.k.map(c => [c.id, c.rest])), `${neu.k.length} Karten`);
check("Z04 Gegenprobe: app-v44 zeigt falschen Ort bei Kursen ausserhalb der Schweiz", alt.k.some(c => c.z[0] !== soll(c.id)), `${alt.k.filter(c => c.z[0] !== soll(c.id)).length} Karten`);
check("Z05 keine Skriptfehler", !neu.err.length && !alt.err.length);
const m = read(path.join(WEB, "methodik.html"));
check("Z06 Methodik nennt offene Anmeldung", m.split("oder wenn die Anmeldung zu einem Kurs im Ausland oder online offen ist").length === 2 && !m.includes("in der Schweiz genannt ist. Fehlt"));
process.exit(fehl ? 1 : 0);
