// tools.mjs -- the tools Ox is handed, and the refusals that bound them.
//
// ============================ THE SHAPE OF THE TRUST ============================
// The another project pipeline confines a worker with three independent limits (path, lease,
// worktree) on the principle that the model is not the thing being trusted. The
// same principle applies here, but the thing that needs bounding is different: a
// code worker can corrupt a file, a research agent corrupts the EVIDENCE BASE, and
// that damage is invisible -- a fabricated PMID beside a real one looks identical.
//
// So the limits here are:
//
//   1. GROUNDING. write_edge accepts a grounding identifier only if resolve.mjs put
//      it in the VERIFIED set during THIS session. Not "the model should check" --
//      mechanically refused. This is the lease, applied to citations.
//   2. SCHEMA. Every write is validated by gate0_schema.py before it is allowed to
//      stand, and reverted if it fails. Gate 0 stops being a merge blocker and
//      becomes an interactive linter, at zero request cost.
//   3. PATH. Every write resolves inside graph/ or it is refused.
//
// ============================ WHY FRONTMATTER IS BUILT HERE ============================
// write_edge takes structured arguments and assembles the YAML itself. The model
// never emits raw frontmatter. CLAUDE.md says "Copy the template from
// graph/_templates/. Do not compose frontmatter from memory." -- a model composing
// from memory is exactly what an LLM does by default, and the failure is quiet:
// a field name subtly wrong parses fine and silently drops the constraint it
// encoded. Building it in code makes the template non-optional.

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import {
  resolveId, searchLiterature, fetchFullText, faersSignal, faersTopDrugs,
  isVerified, verifiedRecord, RESOLVABLE, gate0WouldReject,
} from "../swarm/lib/resolve.mjs";

const NODE_DIRS = {
  phenotype: "phenotypes", predisposition: "predispositions", circuit: "circuits",
  celltype: "celltypes", receptor: "receptors", pathway: "pathways",
  mechanism: "mechanisms", compound: "compounds", combination: "combinations",
  hypothesis: "hypotheses", experiment: "experiments", observation: "observations",
};

// ---------- gate 0 as a linter ----------
// Runs the real gate, not a reimplementation of it. A second copy of these rules
// would drift from the first, and the drift would be discovered as edges that pass
// locally and fail CI -- which is the worst place to find it.
//
// 2026-09-23 (T5 fold-in): resolve the interpreter by probing, not by name. On this
// machine `python`/`python3` resolve to nothing (or, on stock Windows, to the
// WindowsApps stub that prints "Python was not found" and exits non-zero) while the
// `py` launcher works -- the exact failure test_gate0.sh's interpreter probe exists
// for (aka found it the hard way 2026-08-26; docs/HANDOFF-2026-09-23.md F9). A stub
// here would make every write look like "gate could not run" and every probe of the
// gate look like a crash.
let GATE_PY = null;
function findInterpreter() {
  if (GATE_PY) return GATE_PY;
  for (const cand of [["python3"], ["python"], ["py", "-3"], ["py"]]) {
    try {
      execFileSync(cand[0], [...cand.slice(1), "-c", "import sys"],
        { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
      GATE_PY = cand;
      return GATE_PY;
    } catch { /* try the next candidate */ }
  }
  return null;
}

function runGate0(repoRoot, graphRoot) {
  const py = findInterpreter();
  if (!py) {
    return { _crashed: true, message: "no working python found (tried python3, python, py -3, py) -- gate0 cannot run" };
  }
  try {
    const out = execFileSync(py[0],
      [...py.slice(1),
       path.join(repoRoot, "evaluation/gates/gate0_schema.py"), "--graph", graphRoot, "--json"],
      { cwd: repoRoot, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
    return JSON.parse(out);
  } catch (e) {
    // Exit code 1 means "found errors" and still prints JSON on stdout -- that is a
    // successful run reporting failures, not a crash.
    const stdout = String(e.stdout ?? "");
    try { return JSON.parse(stdout); } catch { /* fall through to a real failure */ }
    return { _crashed: true, message: String(e.stderr ?? e.message).slice(0, 500) };
  }
}

const yamlStr = (s) => {
  const v = String(s);
  return /^[A-Za-z0-9_./-]+$/.test(v) ? v : JSON.stringify(v);
};

// ============================ THE STRING "null" ============================
// A model filling an optional field frequently sends the four characters n-u-l-l
// rather than omitting the argument. Truthiness lets that through, and the field
// then serialises as a YAML block scalar holding the STRING "null" -- which parses
// back as 'null\n', not as null.
//
// Gate 0 does not catch it, because it only checks that reasoning_step is PRESENT
// when epistemic is INFERRED, and a non-empty string satisfies that. So an INFERRED
// edge could carry a stated reasoning step of "null" and pass clean. Observed on
// E-000005/E-000006 in the first Skeptic run, where the fields were merely untidy --
// on an INFERRED edge the same bug would be a silent hole in rule 3.
const nullish = (v) => {
  if (v == null) return true;
  const s = String(v).trim().toLowerCase();
  return s === "" || s === "null" || s === "none" || s === "n/a" || s === "undefined";
};

function yamlBlock(text, indent = "  ") {
  const body = String(text).trim().split("\n").map((l) => indent + l.trim()).join("\n");
  return ">\n" + body;
}

export function makeTools(ctx) {
  const { repoRoot, graphRoot, role, dry } = ctx;
  const created = { nodes: [], edges: [] };

  const inGraph = (p) => {
    const abs = path.resolve(graphRoot, p);
    if (abs !== graphRoot && !abs.startsWith(graphRoot + path.sep)) {
      throw new Error("PATH REFUSED: '" + p + "' resolves outside graph/.");
    }
    return abs;
  };

  const nextEdgeId = () => {
    const dir = path.join(graphRoot, "edges");
    fs.mkdirSync(dir, { recursive: true });
    const nums = fs.readdirSync(dir)
      .map((f) => /^E-(\d{6})\.md$/.exec(f)?.[1]).filter(Boolean).map(Number);
    return "E-" + String((nums.length ? Math.max(...nums) : 0) + 1).padStart(6, "0");
  };

  const allNodeIds = () => {
    const ids = [];
    for (const [type, dir] of Object.entries(NODE_DIRS)) {
      const d = path.join(graphRoot, dir);
      if (!fs.existsSync(d)) continue;
      for (const f of fs.readdirSync(d)) {
        if (f.endsWith(".md")) ids.push(type + "/" + f.slice(0, -3));
      }
    }
    return ids;
  };

  return {
    // ================= reading the substrate =================
    list_graph: {
      spec: { name: "list_graph", description: "List every node id in the graph, and every edge id. Start here.",
        parameters: { type: "object", properties: {} } },
      run: () => {
        const nodes = allNodeIds();
        const edir = path.join(graphRoot, "edges");
        const edges = fs.existsSync(edir) ? fs.readdirSync(edir).filter((f) => f.endsWith(".md")).map((f) => f.slice(0, -3)) : [];
        return "NODES (" + nodes.length + "):\n" + (nodes.join("\n") || "(none)")
          + "\n\nEDGES (" + edges.length + "):\n" + (edges.join("\n") || "(none)");
      },
    },

    read_graph: {
      spec: { name: "read_graph", description: "Read one node ('receptor/5ht2a') or edge ('E-000001') in full.",
        parameters: { type: "object", properties: { id: { type: "string" } }, required: ["id"] } },
      run: ({ id }) => {
        if (!id) return "read_graph needs an 'id'. Use list_graph to see what exists.";
        const rel = /^E-\d{6}$/.test(id)
          ? "edges/" + id + ".md"
          : (() => { const [t, slug] = String(id).split("/"); return NODE_DIRS[t] ? NODE_DIRS[t] + "/" + slug + ".md" : null; })();
        if (!rel) return "'" + id + "' is not a node id (type/slug) or an edge id (E-000123).";
        const abs = inGraph(rel);
        if (!fs.existsSync(abs)) return "no such node/edge: " + id;
        return fs.readFileSync(abs, "utf8");
      },
    },

    read_doc: {
      spec: { name: "read_doc", description: "Read a project document: EPISTEMICS, GRAPH_SCHEMA, EXTRACTION, LESSONS, VERNACULAR, BACKLOG, research_compendium, akathisia_project_full_spec, CLAUDE, DISCOVERY_LAB, PROJECT_PLAN, ORCHESTRATION, or data/manifest.",
        parameters: { type: "object", properties: { name: { type: "string" } }, required: ["name"] } },
      run: ({ name }) => {
        const n = String(name ?? "").replace(/\.md$/i, "");
        const tries = [
          "docs/" + n + ".md", n + ".md", "agents/" + n + ".md",
          "data/" + n + ".md", "docs/" + n.toLowerCase() + ".md",
        ];
        for (const t of tries) {
          const abs = path.resolve(repoRoot, t);
          if (abs.startsWith(repoRoot) && fs.existsSync(abs) && fs.statSync(abs).isFile()) {
            return "// " + t + "\n" + fs.readFileSync(abs, "utf8");
          }
        }
        return "no such document: " + name + ". Try one of the names listed in this tool's description.";
      },
    },

    // ================= the local literature =================
    // Text extracted once, on disk. Re-extracting per call would spend wall clock
    // and, if it were done through the model, an enormous number of output tokens
    // for content that never changes.
    list_literature: {
      spec: { name: "list_literature", description: "List the local literature PDFs available as text.",
        parameters: { type: "object", properties: {} } },
      run: () => {
        const idx = path.join(repoRoot, ".lab/pdftext/index.json");
        if (!fs.existsSync(idx)) return "(no extracted literature; run the extraction step)";
        return JSON.parse(fs.readFileSync(idx, "utf8"))
          .map((x) => x.text + "  (" + x.pages + "pp, " + x.chars + " chars)  <- " + x.file).join("\n");
      },
    },

    read_literature: {
      spec: { name: "read_literature", description: "Read the extracted text of one local PDF, by its .txt name from list_literature.",
        parameters: { type: "object", properties: { name: { type: "string" }, offset: { type: "number" }, limit: { type: "number" } }, required: ["name"] } },
      run: ({ name, offset = 0, limit = 60000 }) => {
        const base = path.basename(String(name ?? ""));
        const abs = path.resolve(repoRoot, ".lab/pdftext", base.endsWith(".txt") ? base : base + ".txt");
        if (!abs.startsWith(path.resolve(repoRoot, ".lab/pdftext"))) return "PATH REFUSED.";
        if (!fs.existsSync(abs)) return "no such extracted PDF: " + name + ". Use list_literature.";
        const s = fs.readFileSync(abs, "utf8");
        const slice = s.slice(offset, offset + limit);
        return "// " + base + " [" + offset + ".." + (offset + slice.length) + " of " + s.length + "]\n" + slice
          + (offset + slice.length < s.length ? "\n\n[TRUNCATED -- call again with offset=" + (offset + slice.length) + "]" : "")
          + "\n\nNOTE: this is a locally held PDF. Its text is not a grounding identifier. To ground an edge on it, resolve its pmid or doi first.";
      },
    },

    // ================= reaching outside =================
    search_literature: {
      spec: { name: "search_literature", description: "Search the biomedical literature (Europe PMC, falling back to PubMed). Returns pmid/doi/pmcid plus abstracts. Free -- costs no request budget.",
        parameters: { type: "object", properties: {
          query: { type: "string", description: "e.g. 'akathisia AND propranolol AND randomized'" },
          limit: { type: "number" },
          open_access_only: { type: "boolean", description: "restrict to papers with free full text" },
        }, required: ["query"] } },
      run: async ({ query, limit = 10, open_access_only = false }) => {
        const r = await searchLiterature({ query, limit, openAccessOnly: open_access_only });
        if (!r.ok) return r.reason;
        const head = "hits: " + r.total + " total, " + r.returned + " shown"
          + (r.source ? "  [index: " + r.source + "]" : "")
          + (r.degraded ? "\nDEGRADED: " + r.degraded : "") + "\n";
        if (!r.hits.length) return head + "\n(no results -- the query ran and returned nothing. That IS informative, unlike a tool failure.)";
        return head + r.hits.map((h) =>
          "- [" + (h.year ?? "?") + "] " + h.title
          + "\n  pmid=" + (h.pmid ?? "-") + " doi=" + (h.doi ?? "-") + " pmcid=" + (h.pmcid ?? "-")
          + "  " + (h.journal ?? "") + (h.cited_by != null ? "  cited_by=" + h.cited_by : "")
          + "\n  types: " + (h.pub_types.join(", ") || "-")
          + (h.abstract ? "\n  " + h.abstract : (h.abstract_note ? "\n  " + h.abstract_note : ""))
        ).join("\n");
      },
    },

    fetch_full_text: {
      spec: { name: "fetch_full_text", description: "Fetch open-access full text by PMCID. Abstracts omit negative secondary outcomes and sample sizes; prefer full text when falsifying.",
        parameters: { type: "object", properties: { pmcid: { type: "string" } }, required: ["pmcid"] } },
      run: async ({ pmcid }) => {
        const r = await fetchFullText(pmcid);
        return r.ok ? "// " + r.pmcid + " (" + r.chars + " chars)\n" + r.text.slice(0, 120000) : r.reason;
      },
    },

    resolve_id: {
      spec: { name: "resolve_id", description: "Verify an external identifier against its live registry. THE ONLY WAY an identifier becomes writable as grounding. Free.",
        parameters: { type: "object", properties: {
          scheme: { type: "string", description: RESOLVABLE.join(" | ") },
          value: { type: "string" },
        }, required: ["scheme", "value"] } },
      run: async ({ scheme, value }) => {
        const r = await resolveId(scheme, value);
        if (!r.ok) return "REFUSED: " + r.reason;
        const rec = r.record;
        const lines = ["RESOLVED " + r.scheme + ":" + r.id + (r.cached ? "  (cached)" : "")];
        for (const [k, v] of Object.entries(rec)) {
          if (v == null || (Array.isArray(v) && !v.length)) continue;
          lines.push("  " + k + ": " + (Array.isArray(v) ? v.join(", ") : String(v)));
        }
        lines.push("  -> this identifier is now writable as grounding.");
        return lines.join("\n");
      },
    },

    faers_signal: {
      spec: { name: "faers_signal", description: "FAERS disproportionality for one drug/reaction pair: 2x2 counts, ROR with 95% CI, PRR. Computed in code. Free.",
        parameters: { type: "object", properties: {
          drug: { type: "string", description: "generic name, e.g. 'aripiprazole'" },
          reaction: { type: "string", description: "MedDRA preferred term, default 'akathisia'" },
        }, required: ["drug"] } },
      run: async (a) => JSON.stringify(await faersSignal(a), null, 1),
    },

    faers_top_drugs: {
      spec: { name: "faers_top_drugs", description: "Drugs most co-reported with a reaction in FAERS. Raw counts -- read the caveat. Free.",
        parameters: { type: "object", properties: { reaction: { type: "string" }, limit: { type: "number" } } },
      },
      run: async (a) => JSON.stringify(await faersTopDrugs(a), null, 1),
    },

    // ================= writing =================
    write_edge: {
      spec: {
        name: "write_edge",
        description: "Create an edge. Every grounding identifier must already have been resolved with resolve_id in this session, or the write is refused. The edge is validated by Gate 0 and reverted if it fails.",
        parameters: {
          type: "object",
          properties: {
            from: { type: "string", description: "node id, e.g. 'receptor/5ht2a'" },
            to: { type: "string", description: "node id" },
            relation: { type: "string", description: "controlled vocabulary -- read docs/GRAPH_SCHEMA.md" },
            polarity: { type: "string", description: "SUPPORTS | CONTRADICTS | NULL_RESULT | MIXED | SILENT. Use SILENT when the source resolves and is on-topic but never measures the endpoint this claim concerns -- that is a scope limitation, NOT a negative finding. NULL_RESULT means it was measured and nothing was found. Collapsing the two turns 'no one looked' into 'it was tried and failed'." },
            epistemic: { type: "string", description: "OBSERVED | INFERRED | SPECULATIVE | PREDICTED" },
            tier: { type: "string", description: "T1..T5, capped by source_class" },
            source_class: { type: "string", description: "PRIMARY_PEER_REVIEWED | SECONDARY_REVIEW | PREPRINT | REGISTRY | CORPUS | PATENT | SPONSOR_MATERIAL | NONE" },
            grounding: { type: "array", description: "[{scheme:'pmid', value:'12345678'}] -- evidences the OBSERVATION. Each must be resolved first.",
              items: { type: "object", properties: { scheme: { type: "string" }, value: { type: "string" } }, required: ["scheme", "value"] } },
            reasoning_grounding: { type: "array", description: "Identifiers evidencing THE INFERENCE ITSELF, not the observation. Leave empty if the reasoning step is your own mechanistic plausibility -- the edge then caps at T5, which is correct and expected. Each must be resolved first.",
              items: { type: "object", properties: { scheme: { type: "string" }, value: { type: "string" } }, required: ["scheme", "value"] } },
            scope_note: { type: "string", description: "Required when polarity is SILENT: name the endpoint the source does not address." },
            body: { type: "string", description: "One paragraph: what the source actually reports, in its own terms. Not what it implies." },
            sponsor_conflict: { type: "boolean" },
            independent_sources: { type: "number", description: "distinct research GROUPS, not papers" },
            model_system: { type: "string" },
            quantitative: { type: "object", properties: { measure: { type: "string" }, value: { type: "string" }, unit: { type: "string" } } },
            derivation_path: { type: "array", items: { type: "string" }, description: "edge ids; required when epistemic != OBSERVED" },
            reasoning_step: { type: "string", description: "required when epistemic is INFERRED" },
            non_selective: { type: "boolean" },
            confound_note: { type: "string", description: "required when non_selective is true" },
            source_published: { type: "string", description: "year, from the resolved record" },
          },
          required: ["from", "to", "relation", "polarity", "epistemic", "tier", "source_class", "body"],
        },
      },
      run: ({ from, to, relation, polarity, epistemic, tier, source_class, grounding = [],
              body, sponsor_conflict = false, independent_sources = 0, model_system = null,
              quantitative = null, derivation_path = [], reasoning_step = null,
              reasoning_grounding = [], scope_note = null,
              non_selective = false, confound_note = null, source_published = null }) => {

        // ---- the grounding lock ----
        // Checked BEFORE anything is written, so a fabricated citation costs one tool
        // call and no file. The message names the fix, because a refusal the model
        // cannot act on just burns the next turn too.
        // Both lists go through the same lock. An identifier offered as warrant for a
        // reasoning step buys a stronger tier than T5, so it must clear exactly the bar
        // an observation's identifier clears -- otherwise reasoning_grounding becomes the
        // unguarded back door to the tier ceiling it was introduced to enforce.
        const problems = [];
        const checkList = (list, label) => {
          for (const g of list ?? []) {
            const scheme = String(g.scheme ?? "").toLowerCase();
            const value = String(g.value ?? "");
            if (!isVerified(scheme, value)) {
              problems.push("  [" + label + "] " + scheme + ":" + value + " -- NOT VERIFIED. Call resolve_id({scheme:'"
                + scheme + "', value:'" + value + "'}) first. If it refuses, the identifier is wrong and the claim cannot be grounded on it.");
              continue;
            }
            const gw = gate0WouldReject(scheme, value);
            if (gw) problems.push("  [" + label + "] " + scheme + ":" + value + " -- " + gw);
          }
        };
        checkList(grounding, "grounding");
        checkList(reasoning_grounding, "reasoning_grounding");
        if (problems.length) {
          return "WRITE REFUSED -- grounding:\n" + problems.join("\n")
            + "\n\nNothing was written. EPISTEMICS.md §2: an edge without a resolvable external identifier does not exist.";
        }

        const nodes = new Set(allNodeIds());
        for (const [end, ref] of [["from", from], ["to", to]]) {
          if (!nodes.has(ref)) {
            return "WRITE REFUSED: " + end + " references '" + ref + "', which is not a node in this graph.\n"
              + "Existing nodes:\n" + [...nodes].join("\n")
              + "\nCreate the node first with write_node, or point at one that exists.";
          }
        }

        const id = nextEdgeId();
        const L = [];
        L.push("---");
        L.push("id: " + id);
        L.push("schema_version: 2");
        L.push("from: " + from);
        L.push("to: " + to);
        L.push("relation: " + relation);
        L.push("polarity: " + polarity);
        L.push("epistemic: " + epistemic);
        L.push("tier: " + tier);
        L.push("source_class: " + source_class);
        L.push("sponsor_conflict: " + Boolean(sponsor_conflict));
        L.push("independent_sources: " + Number(independent_sources || 0));
        if (grounding.length) {
          L.push("grounding:");
          for (const g of grounding) L.push("  - " + String(g.scheme).toLowerCase() + ": " + yamlStr(g.value));
        } else {
          L.push("grounding: []");
        }
        L.push("quantitative: " + (quantitative && !nullish(quantitative.measure)
          ? "{measure: " + yamlStr(quantitative.measure) + ", value: " + yamlStr(quantitative.value) + ", unit: " + yamlStr(quantitative.unit) + "}"
          : "null"));
        L.push("model_system: " + (nullish(model_system) ? "null" : model_system));
        L.push("corpus_counts: null");
        L.push("derivation_path: [" + (derivation_path ?? []).join(", ") + "]");
        L.push("reasoning_step: " + (nullish(reasoning_step) ? "null" : yamlBlock(reasoning_step)));
        if ((reasoning_grounding ?? []).length) {
          L.push("reasoning_grounding:");
          for (const g of reasoning_grounding) L.push("  - " + String(g.scheme).toLowerCase() + ": " + yamlStr(g.value));
        } else {
          L.push("reasoning_grounding: []");
        }
        L.push("scope_note: " + (nullish(scope_note) ? "null" : yamlBlock(scope_note)));
        L.push("non_selective: " + Boolean(non_selective));
        L.push("confound_note: " + (nullish(confound_note) ? "null" : yamlBlock(confound_note)));
        // asserted_by is set from the RUNNING ROLE, never from the model's argument.
        // ORCHESTRATION.md §1 forbids a role reviewing its own assertion, and that
        // check is worthless if the asserting role is self-reported.
        L.push("asserted_by: roles/" + role);
        L.push("reviewed_by: []");
        L.push("retrieved: " + new Date().toISOString().slice(0, 10));
        L.push("source_published: " + (nullish(source_published) ? "null" : yamlStr(String(source_published))));
        L.push("last_review: " + new Date().toISOString().slice(0, 10));
        L.push("---");
        L.push("");
        L.push(String(body).trim());
        L.push("");

        const rel = "edges/" + id + ".md";
        const abs = inGraph(rel);
        if (dry) return "[DRY RUN] would write " + rel + " (" + L.join("\n").length + " bytes)";

        fs.mkdirSync(path.dirname(abs), { recursive: true });
        fs.writeFileSync(abs, L.join("\n"));

        // ---- gate 0, immediately ----
        const g0 = runGate0(repoRoot, graphRoot);
        if (g0._crashed) {
          fs.unlinkSync(abs);
          return "WRITE REVERTED: Gate 0 could not run (" + g0.message + "). Nothing was written.";
        }
        const mine = (g0.errors ?? []).filter((e) => String(e.path).replace(/\\/g, "/").endsWith(rel));
        if (mine.length) {
          fs.unlinkSync(abs);
          return "WRITE REVERTED -- Gate 0 rejected this edge:\n"
            + mine.map((e) => "  " + e.message).join("\n")
            + "\n\nThe file was deleted. Fix these and call write_edge again.";
        }
        created.edges.push(id);
        const warns = (g0.warnings ?? []).filter((e) => String(e.path).replace(/\\/g, "/").endsWith(rel));
        return "ok: wrote " + rel + " (gate 0 clean)"
          + (warns.length ? "\nwarnings:\n" + warns.map((w) => "  " + w.message).join("\n") : "");
      },
    },

    write_node: {
      spec: {
        name: "write_node",
        description: "Create a graph node. Validated by Gate 0 and reverted if it fails.",
        parameters: {
          type: "object",
          properties: {
            type: { type: "string", description: Object.keys(NODE_DIRS).join(" | ") },
            slug: { type: "string", description: "lowercase, hyphenated, permanent -- node ids are never renamed" },
            title: { type: "string" },
            status: { type: "string", description: "nodes: active|deprecated|merged. hypotheses: exploratory|contested|supported|falsified|superseded" },
            body: { type: "string", description: "Markdown. A hypothesis node MUST contain a '## Kill condition' section. Include '## Open questions'." },
            extra: { type: "object", description: "type-specific required fields, e.g. compound: kinetic_class/onset_timescale/taper_context" },
          },
          required: ["type", "slug", "title", "status", "body"],
        },
      },
      run: ({ type, slug, title, status, body, extra = {} }) => {
        const dir = NODE_DIRS[type];
        if (!dir) return "unknown node type '" + type + "'. One of: " + Object.keys(NODE_DIRS).join(", ");
        const s = String(slug).toLowerCase().trim();
        if (!/^[a-z0-9][a-z0-9-]*$/.test(s)) return "slug must be lowercase alphanumeric with hyphens: got '" + slug + "'.";
        const rel = dir + "/" + s + ".md";
        const abs = inGraph(rel);
        if (fs.existsSync(abs)) return "REFUSED: " + type + "/" + s + " already exists. Node ids are permanent (CLAUDE.md). Read it and add an edge instead.";

        const L = ["---", "id: " + type + "/" + s, "type: " + type, "schema_version: 1",
          "title: " + yamlStr(title), "status: " + status];
        for (const [k, v] of Object.entries(extra ?? {})) {
          if (v == null) continue;
          L.push(k + ": " + (typeof v === "object" ? JSON.stringify(v) : yamlStr(v)));
        }
        const day = new Date().toISOString().slice(0, 10);
        L.push("created: " + day, "last_review: " + day, "---", "", String(body).trim(), "");

        if (dry) return "[DRY RUN] would write " + rel;
        fs.mkdirSync(path.dirname(abs), { recursive: true });
        fs.writeFileSync(abs, L.join("\n"));

        const g0 = runGate0(repoRoot, graphRoot);
        if (g0._crashed) { fs.unlinkSync(abs); return "WRITE REVERTED: Gate 0 could not run (" + g0.message + ")."; }
        const mine = (g0.errors ?? []).filter((e) => String(e.path).replace(/\\/g, "/").endsWith(rel));
        if (mine.length) {
          fs.unlinkSync(abs);
          return "WRITE REVERTED -- Gate 0 rejected this node:\n" + mine.map((e) => "  " + e.message).join("\n")
            + "\n\nThe file was deleted. Fix these and call write_node again.";
        }
        created.nodes.push(type + "/" + s);
        return "ok: wrote " + rel + " (gate 0 clean)";
      },
    },

    finish: {
      spec: { name: "finish", description: "Call when the task is complete, or when it cannot be. Ends the run. Reporting INSUFFICIENT is a success, not a failure.",
        parameters: { type: "object", properties: { summary: { type: "string" }, complete: { type: "boolean" } }, required: ["summary", "complete"] } },
      run: () => "acknowledged",
    },

    __created: created,
  };
}
