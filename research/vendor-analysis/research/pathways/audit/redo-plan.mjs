// Split the redo candidates (from audit/resweep.json) into a targeted list, and split forget-queue.tsv into
// forget-now.tsv (not needed again) and keep-for-redo.tsv (threads the targeted redo would continue).
// Targeted = items whose first literature check was mostly off-topic, plus items whose new list has at least
// 3 papers on a topic that neither the first-pass graph nor the merged second-pass graph mentions.
import fs from "node:fs";
import { normalize } from "../tools/parse.mjs";
import { TOPICS, graphText } from "../tools/sweep.mjs";
const o = JSON.parse(fs.readFileSync("audit/resweep.json", "utf8"));
const MIN_NEW = +(process.argv[process.argv.indexOf("--min-new") + 1] || 3); // maintainer chose 5 on 2026-10-03 (95 compounds)
const ALSO = new Set((process.argv.includes("--also") ? process.argv[process.argv.indexOf("--also") + 1] : "").split(",").filter(Boolean)); // added by hand, e.g. tropi (maintainer's OCD-trial example)
const wasted = new Set();
for (const f of fs.readdirSync("patches").filter(f => f.endsWith(".t3.json"))) {
  const v = JSON.parse(fs.readFileSync("patches/" + f, "utf8")).verdicts || [];
  const off = v.filter(x => !x.used && /different compound|unrelated|not about|spurious|abbreviat|botanical|irrelevant|no relation/i.test(x.reason || "")).length;
  if (v.length && off / v.length >= 0.5) wasted.add(f.slice(0, -8));
}
const plan = {};
for (const [id, r] of Object.entries(o)) {
  if (r.error || !r.listed) continue;
  const merged = graphText(normalize(JSON.parse(fs.readFileSync(`graphs2/${id}.json`, "utf8"))), []);
  const trulyNew = (r.top || []).filter(p => (p.novel || []).some(t => !TOPICS[t].test(merged))).length;
  plan[id] = { listed: r.listed, truly_new_topic: trulyNew, first_check_failed: wasted.has(id), targeted: wasted.has(id) || trulyNew >= MIN_NEW || ALSO.has(id), added_by_hand: ALSO.has(id) };
}
const all = Object.values(plan), tgt = Object.entries(plan).filter(([, p]) => p.targeted).map(([id]) => id);
fs.writeFileSync("audit/redo-plan.json", JSON.stringify(plan, null, 1));
const q = fs.readFileSync("forget-queue.tsv", "utf8").split("\n").filter(Boolean);
const head = q.slice(0, 2), rows = q.slice(2), T = new Set(tgt);
fs.writeFileSync("forget-now.tsv", ["# Not needed for the targeted redo: safe to delete now (every answer is saved locally).", head[1], ...rows.filter(r => !T.has(r.split("\t")[0]))].join("\n") + "\n");
fs.writeFileSync("keep-for-redo.tsv", ["# Keep until the targeted redo has finished for these compounds; then they move to the delete list.", head[1], ...rows.filter(r => T.has(r.split("\t")[0]))].join("\n") + "\n");
const chats = rs => rs.reduce((s, r) => s + (+r.split("\t")[4] || 0), 0);
console.log(JSON.stringify({
  counted: Object.keys(o).length, errors: Object.values(o).filter(r => r.error).length,
  full_redo: { compounds: all.length, papers: all.reduce((s, p) => s + p.listed, 0) },
  targeted: { compounds: tgt.length, first_check_failed: tgt.filter(id => plan[id].first_check_failed).length, new_topic_3plus: tgt.filter(id => !plan[id].first_check_failed).length, papers: tgt.reduce((s, id) => s + plan[id].listed, 0) },
  forget_now: { threads: rows.length - rows.filter(r => T.has(r.split("\t")[0])).length, chats: chats(rows.filter(r => !T.has(r.split("\t")[0]))) },
  keep_for_redo: { threads: rows.filter(r => T.has(r.split("\t")[0])).length, chats: chats(rows.filter(r => T.has(r.split("\t")[0]))) },
}, null, 1));
