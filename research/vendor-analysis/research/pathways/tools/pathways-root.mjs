// Where a pipeline run reads and writes. HOME is pathways/ itself (the vendor map's 242 items). PATHWAYS_ROOT points
// a run at another item set that keeps its own items.json, run state, raw answers, patches, graphs, citation audits,
// sweep-terms.json and viewer data: pathways/watchlist/ (tools/build-watchlist-items.mjs, see its README). The
// prompts always come from HOME, so every item set is asked exactly the same questions.
//   PATHWAYS_ROOT=pathways/watchlist node pathways/tools/batch.mjs
import path from "node:path";
import { fileURLToPath } from "node:url";

export const HOME = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const ROOT = process.env.PATHWAYS_ROOT ? path.resolve(process.env.PATHWAYS_ROOT) : HOME;
