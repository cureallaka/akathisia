# geo_withdrawal — does GEO hold a post-withdrawal time point? (Lane O, $0)

The question, reason, method, cost model, verdict rule, decision and stop-the-line result are in
`queries_v1.json`, committed before the first query. `geo.py --fetch` runs the searches, `--finalize`
merges the review and checks the quotes. Records go to `runs/<stamp>_geo-withdrawal/`.
