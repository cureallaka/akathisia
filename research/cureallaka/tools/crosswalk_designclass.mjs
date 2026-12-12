// Prints swarm/lib/resolve.mjs designClassTierCap() for every class classifyPubTypes can return.
// Consumed by tools/crosswalk.py; the numbers are the resolver's, never retyped.
import { designClassTierCap } from "../swarm/lib/resolve.mjs";
const CLASSES = ["RCT", "META_ANALYSIS_OR_SYSTEMATIC_REVIEW", "EDITORIAL_COMMENT_LETTER",
  "CLINICAL_TRIAL_OTHER", "OBSERVATIONAL", "CASE_REPORT_OR_SERIES", "REVIEW",
  "ANIMAL_OR_INVITRO", "OTHER"];
const out = {};
for (const c of CLASSES) out[c] = designClassTierCap(c);
process.stdout.write(JSON.stringify(out, null, 2) + "\n");
