// selftest-a2.mjs -- offline self-test of amendment 2: the corrected-set builder (excluded rows dropped, never relabelled)
// and metricsA2 (TF1 >= 0.80, TF2 >= 0.90, each type caught in >= 2/3 of its kept items; BLOCKED and incomplete runs).
//   node discovery/mechmap/tools/panel/selftest-a2.mjs   -> "selftest PASS"
import { readJSONL } from "./lib.mjs";
import { buildV2, AUDIT } from "./make-tf-calibration-v2.mjs";
import { OUT as CAL_V1 } from "./make-tf-calibration.mjs";
import { metricsA2 } from "./seatcal-a2.mjs";

let fails = 0, passes = 0;
const ok = (c, l) => { if (c) passes++; else { fails++; console.log("FAIL:", l); } };
const eq = (a, b, l) => ok(JSON.stringify(a) === JSON.stringify(b), `${l}: got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);

const cal1 = readJSONL(CAL_V1), audit = readJSONL(AUDIT);
const v2 = buildV2(cal1, audit);
const ex = new Set(audit.filter((r) => r.decision === "EXCLUDE").map((r) => r.item_id));
eq([v2.length, v2.filter((c) => c.set === "POS").length, v2.filter((c) => c.set === "NEG").length], [41, 22, 19], "corrected set sizes");
ok(v2.every((c) => !ex.has(c.item_id)) && v2.every((c) => c.expected === cal1.find((x) => x.item_id === c.item_id).expected), "excluded rows dropped, labels unchanged");
ok(audit.filter((r) => r.rendered_form === "DISAGREE").every((r) => r.decision === "EXCLUDE"), "every DISAGREE-form item excluded");
eq(Object.fromEntries(["DIR", "ENT", "REL", "POL"].map((t) => [t, v2.filter((c) => c.type === t).length])), { DIR: 4, ENT: 5, REL: 5, POL: 5 }, "kept NEG per type");

// synthetic runs on the corrected set
const mk = (posMiss, negMissByType) => {
  const miss = {}; const rows = [];
  let p = 0;
  for (const c of v2) {
    let st;
    if (c.set === "POS") st = p++ < posMiss ? "NOT_FAITHFUL" : "FAITHFUL";
    else { miss[c.type] = miss[c.type] ?? 0; st = miss[c.type]++ < (negMissByType[c.type] ?? 0) ? "FAITHFUL" : "NOT_FAITHFUL"; }
    rows.push({ item_id: c.item_id, final_state: st, arbiter: {} });
  }
  return rows;
};
const done = { status: "COMPLETE" };
let m = metricsA2(v2, mk(4, {}), done, null);
eq([m.TF1, m.verdict], [0.8182, "PASS"], "18/22 POS faithful passes TF1");
m = metricsA2(v2, mk(5, {}), done, null);
eq([m.TF1, m.verdict], [0.7727, "FAIL"], "17/22 POS fails TF1");
m = metricsA2(v2, mk(0, { DIR: 1 }), done, null);
eq([m.TF2, m.per_type.DIR, m.verdict], [0.9474, { caught: 3, of: 4 }, "PASS"], "DIR 3 of 4 passes (2/3 bar); TF2 18/19");
m = metricsA2(v2, mk(0, { DIR: 2 }), done, null);
eq([m.bars_met.per_type, m.verdict], [false, "FAIL"], "DIR 2 of 4 fails the per-type bar");
m = metricsA2(v2, mk(0, { ENT: 2 }), done, null);
eq([m.per_type.ENT, m.bars_met.per_type, m.bars_met.TF2], [{ caught: 3, of: 5 }, false, false], "ENT 3 of 5 fails; TF2 17/19 fails");
m = metricsA2(v2, mk(0, {}).slice(0, 40), done, null);
eq(m.verdict, "FAIL", "an incomplete run fails");
eq(metricsA2(v2, [], { status: "BLOCKED_ROUTING" }, null).verdict, "BLOCKED (routing)", "blocked run");
console.log(`${passes} checks passed, ${fails} failed`);
console.log(fails ? `selftest FAIL (${fails})` : "selftest PASS");
process.exit(fails ? 1 : 0);
