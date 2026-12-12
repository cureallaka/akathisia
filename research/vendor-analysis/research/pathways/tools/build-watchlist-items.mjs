// Extracts the compounds of the vendor map's "Not on the map" watchlist (const WATCHLIST in vendor-map.html) into
// pathways/watchlist/items.json, the item set the graph pipeline runs over with PATHWAYS_ROOT=pathways/watchlist
// (tools/pathways-root.mjs). Same item shape as items.json, plus a `watchlist` block naming the source group;
// vendors and families stay empty because no vendor listing was captured and no mechanism family assigned.
// Ids carry a "w-" prefix (no catalog id has a dash) so the viewer can hold both sets in one list.
// Skipped: the alias crosswalk (names that resolve to mapped items), the candidate-vendor list (sites, not
// compounds) and entries whose compound is already a map item. A label without an id below stops the build.
import fs from "node:fs";

const src = fs.readFileSync(new URL("../../vendor-map.html", import.meta.url), "utf8");
const a = src.indexOf("const WATCHLIST=["), b = src.indexOf("\n];", a);
const WATCHLIST = eval(src.slice(a + "const WATCHLIST=".length, b + 2));

const SKIP_GROUPS = { alias: "names that resolve to mapped items", vendors: "candidate vendors, not compounds" };
const MAPPED = { "Seltorexant": "selto", "NV-5138": "nv5138" };
// short list headers for the viewer; the full group label stays in watchlist.groupLabel
const GROUP_SHORT = { unmapped: "Group-buy, unmapped", leads: "Live retail leads", status: "Compound-status check", clinical: "Clinical-stage name scan" };
// one watchlist entry that names two compounds
const SPLIT = { "Piribedil and Rapastinel": [["Piribedil", "Via LookChem RFQ (CAS 3605-01-4)."], ["Rapastinel", "Via LookChem RFQ (CAS 117928-94-6)."]] };
const IDS = {
  "Navacaprant": "w-navacap", "Crebinostat": "w-crebino", "LCGA-17": "w-lcga17", "MIF-1": "w-mif1", "Zelquistinel": "w-zelquis",
  "Apimostinel": "w-apimost", "MK-1942": "w-mk1942", "Saclofen": "w-saclof", "ENX-102": "w-enx102", "SB-206553": "w-sb206553",
  "Methylphenylpiracetam": "w-mphpira", "PRE-084": "w-pre084", "Propargyl Pemoline": "w-proppemo", "Zuranolone": "w-zurano",
  "Brexanolone": "w-brexano", "Mevidalen": "w-mevidal", "JWH-133": "w-jwh133", "Aramisulpride": "w-aramis", "D-deprenyl": "w-ddepren",
  "Captodiamine": "w-captod", "D-Ac-EAARRAQE": "w-dac21", "6-bromo-2’-de-N-methylaplysinopsin": "w-6bdma", "Tranylcypromine": "w-tranyl",
  "S32212": "w-s32212", "Adalank": "w-adalank", "N-Acetyl GHK Amidate": "w-nacghk", "Clavulanic acid": "w-clavul",
  "P21": "w-p21", "Taltirelin": "w-taltir", "Piribedil": "w-piribe", "Rapastinel": "w-rapast",
  "gamma-PAB-2-PMPA": "w-gpab2pmpa", "URB597": "w-urb597", "ZZL-7": "w-zzl7", "RO61-8048": "w-ro618048",
  "gamma-glutamylcysteine": "w-ggc", "L. acidophilus K301": "w-lak301", "Lactobacillus reuteri ATCC PTA 6475": "w-lr6475",
  "Solangepras (solengepras, CVN-424)": "w-cvn424",
  "Pimavanserin": "w-pimav",
};

const items = [], skipped = [];
for (const g of WATCHLIST) {
  if (SKIP_GROUPS[g.id]) { skipped.push(`${g.id} group (${g.entries.length}): ${SKIP_GROUPS[g.id]}`); continue; }
  for (const e of g.entries) {
    if (MAPPED[e.label]) { skipped.push(`${e.label}: already mapped as ${MAPPED[e.label]}`); continue; }
    // an entry corrected after its graph was asked keeps the asked wording in `asked`, so items.json stays the
    // record of what Snow was given
    for (const [name, detail] of SPLIT[e.label] || [[e.label, e.asked ?? e.detail]]) {
      const id = IDS[name];
      if (!id) throw new Error(`no id for watchlist entry "${name}" (${g.id}); add it to IDS in tools/build-watchlist-items.mjs`);
      items.push({
        id, name, kind: "compound", pipelineStage: null,
        status: "watchlist (no catalog status assigned)", unverified: false, vendorDesigned: false, vendors: [], families: [],
        // goes into the prompt as the catalog identification, which Snow is told to verify and correct; the source
        // comes first because batch.mjs cuts an over-long note at the end
        mapNote: `[Watchlist entry, not a vendor-map item; group: ${g.label}.] ${detail || "No identification given (name only)."}`,
        watchlist: { group: g.id, groupShort: GROUP_SHORT[g.id] || g.label, groupLabel: g.label, entry: e.label },
      });
    }
  }
}
const ids = items.map(i => i.id);
if (new Set(ids).size !== ids.length) throw new Error("duplicate watchlist ids");
const out = new URL("../watchlist/items.json", import.meta.url);
fs.mkdirSync(new URL("./", out), { recursive: true });
fs.writeFileSync(out, JSON.stringify(items, null, 1));
console.log(items.length, "watchlist items; skipped:\n  " + skipped.join("\n  "));
