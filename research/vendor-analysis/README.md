# vendor-analysis

Mechanism graphs for compounds sold as research chemicals, and an akathisia evidence lane built on
those graphs. **Mechanism research only.** Nothing here says a compound is safe, legal or works.

Start with [`research/README.md`](research/README.md), then open `research/index.html` through a
local web server (the pages load local data files):

```
cd research
python -m http.server 8000
```

Left out of this public copy: the captured copies of the sellers' web pages and catalogs, the raw text
of answers from outside AI services, and the logs of that service's account. The structured graphs
built from them stay, with their PubMed-checked citations.
