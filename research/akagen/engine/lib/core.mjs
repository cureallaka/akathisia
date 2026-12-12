// core.mjs (akagen engine shim) — minimal dependency of the verbatim-copied
// oe-client.mjs, which imports { sleep } from './core.mjs'. akapath's own
// tools/lib/core.mjs cannot be copied: it resolves akapath-rooted paths and
// reads akapath's schema enums at import time. Only the symbol oe-client.mjs
// actually uses is provided; oe-client.mjs itself remains byte-identical to
// ../akapath/tools/lib/oe-client.mjs (brief §2: do not rewrite it).
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
