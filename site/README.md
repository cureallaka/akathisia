# akathisia.ai

The home page shows the patient reports first, as real rows and bars, then the six maps as figures,
each opening a viewer.

1. **Patient reports** (cureallaka): what about 7,800 people in a large Facebook akathisia support
   group and on r/Akathisia reported, as totals: `/reports/<slug>/` per drug or remedy, `/treatments/`,
   `/worse/`, `/causes/`, and `/method/`.
2. **Brainmap** (akapath), 3. **Engine map** (akagen), 4. **Census viewer** (akagen, v8),
   5. **Schema viewer** (cureallaka), 6. **Vendor map** and 7. **Evidence records** (vendor-analysis):
   standalone viewers under `/viewers/<name>/`. The vendor map's store names are withheld (Vendor A-F),
   with no prices, sourcing leads or watchlist; the evidence records carry no answer summaries.

Static HTML and CSS, no third-party requests, no cookies, no tracking. Node 22+, no npm packages.

**Rules:** short lines only (word budgets in `tools/check.mjs`), no crisis or helpline copy, one
light scheme (warm paper, serif headings; every colour is a token in `assets/css/chrome.css`, and the
viewers draw with the same tokens). Every data list uses the same row (name, people, one stacked bar, worse first). Never a
count under 10; a hidden cell is shown only as one dashed "not broken down" segment. Every total is also a CC0
download under `/download/`.

## Layout

- `src/pages/`, `src/partials/`: pages and the shared layout.
- `assets/`: CSS, scripts, favicon, `shots/` (the home page's map figures, made by `tools/screenshots.mjs` only).
- `viewers/<name>/`: the six viewers as published (privacy-scrubbed; don't edit their content).
- `data/`: checked PubMed and ClinicalTrials.gov records for `/research/`.
- `data/community/`: the totals, written by `tools/export-community.py`. Don't edit by hand.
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
