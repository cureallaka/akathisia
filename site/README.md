# akathisia.ai

The public face of the akathisia research program: the hunt for one compound that works across every form of
akathisia (acute, withdrawal, chronic, tardive). Built from the program's candidate register
(`research/akalist`) and the posts of about 11,800 people with akathisia.

- **Home:** the hunt. How many candidates cover all four forms (none yet), the grid of who covers what, the
  closest candidates, the lines that go after what keeps it going, the next experiments, what has been ruled
  out, the holes in the map, and the engine's wings.
- **`/candidates/`** and **`/candidates/<id>/`:** every seated candidate: the four forms, the idea, how it would be
  tested, what could go wrong, what would kill it, and its rank under the register's three scorings.
- **`/engine/`:** the wings in the order data flows through them, and the research maps as standalone viewers
  under `/viewers/<name>/`. The vendor map was taken off the site on 2026-12-12.
- **Patient data:** `/reports/<slug>/` per drug or remedy, `/treatments/`, `/worse/`, `/causes/`, `/method/`.

Static HTML and CSS, no third-party requests, no cookies, no tracking. Node 22+, no npm packages.

**Rules:** one dark scheme (every colour is a token in `assets/css/chrome.css`); word budgets for the
site's own prose in `tools/check.mjs`; no crisis-line or helpline copy. Candidates are hypotheses being
tested, never treatments; every grid cell is checked against `data/hunt/register.json`. The AI-counted
patient bars never show a count under 10. Brand names are shown beside generic names.

## Layout

- `src/pages/`, `src/partials/`: pages and the shared layout.
- `assets/`: CSS, scripts, favicon, `shots/` (the lab's map figures, made by `tools/screenshots.mjs` only).
- `viewers/<name>/`: the five viewers as published (privacy-scrubbed; don't edit their content).
- `data/`: checked PubMed and ClinicalTrials.gov records for `/research/`.
- `data/community/`: the AI-counted totals, written by `tools/export-community.py`. Don't edit by hand.
- `data/hunt/`: the candidate register and its scores, copied from `research/akalist/data/` (`register.json`,
  `scores.json`), and `program.json`: the wings, a commit-count snapshot, and a plain label for each candidate.
- `data/corpus/counts.json`: counts re-read from the raw posts (by `tools/corpus-counts.py`, then
  `tools/corpus-to-site.py`). Numbers only.
- `tools/fixtures/community/`: fake data in the same shape.

## Build, check, preview

```
node build.mjs                 # dist/ from data/community
node tools/check.mjs           # headers, links, contrast, word budgets, every count against the data
node tools/serve.mjs 8810      # serves dist/ with _headers and _redirects applied
node tools/browser-check.mjs   # headless Chrome sweep, viewers included
node tools/screenshots.mjs     # remakes the map figures in assets/shots/ (rebuild afterwards)
```

## Deploy (Cloudflare Workers static assets)

`node build.mjs && node tools/check.mjs && npx wrangler@4 deploy`, signed in to the account that
holds the zones (`wrangler.jsonc` pins it). Run the program's privacy gate on `dist/` first.

- Two header policies in `dist/_headers`. Site pages: no inline code, unframable, `frame-src 'none'`.
  `/viewers/*` detaches the CSP (`! Content-Security-Policy`) and sets its own with `'unsafe-inline'`
  and `frame-ancestors 'none'`; nothing frames anything. Cloudflare joins headers two rules both set,
  so Cache-Control is set by path-specific rules only.
- Keep script-injecting zone features off (Rocket Loader, automatic Web Analytics, Zaraz, Email
  Obfuscation). Check: `curl -s https://akathisia.ai/ | grep -c cloudflareinsights` prints 0.
- HSTS with `includeSubDomains`; CAA allows `pki.goog` and `letsencrypt.org` (Cloudflare adds its own).
