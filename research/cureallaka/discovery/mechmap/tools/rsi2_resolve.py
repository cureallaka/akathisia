"""Resolution v4 for RSI-2 (HANDOFF-2026-10-13b T0 step 6; review-rsi-1-2026-10-13.json RSI1-D4). No model call.

Resolver4D is tools/rsi1_resolve.py's Resolver4, imported unchanged, with one change that acts only in a dry run
(rsi2_net.dry(True)): RSI-1's dry run stopped at a name's first uncached ChEMBL search form (the DryRun miss aborted
the form loop), so only that form was counted (16 searches predicted, 40 needed). Here, in a dry run only, every search
form is probed in order before Resolver4 runs:
- R4 (CHEMBL_SPELLING_VARIANT) forms: each uncached form is recorded; a lookup stop (cap, firewall, failure) ends the
  probe there, as it ends the live loop;
- when an R4 form is uncached, R4's result is unknown, so R5's code forms (CODE_FORM_VARIANT, not already among R4's
  spellings) are probed too: an upper bound, as the live run sends them only when R4 finds no molecule;
- any uncached form -> DryRun (outcome DRY_RUN, as before); none -> Resolver4 runs unchanged (its R5 call is probed
  the same way, and a resolved parent's label request is recorded by the profile).
Outside a dry run Resolver4D is Resolver4: same outcomes, same requests, resolution "rsi1-resolution-v4".

`load_part` is tools/rsi1_store.py load_part with profile RSI2 (tools/rsi2_net.py) and Resolver4D, the lookup-cap file
under the caller's directory, and the names tables under names_root/<part>/.
"""
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import rsi1_net  # noqa: E402
import rsi1_resolve as r4  # noqa: E402
import rsi1_store  # noqa: E402
import rsi2_net  # noqa: E402

VERSION = r4.VERSION
rb = r4.rb


def search_url(s):
    return rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"})


class Resolver4D(r4.Resolver4):
    """Resolver4 whose dry run counts every ChEMBL search form (module docstring)."""

    def _probe(self, forms):
        """(first DryRun miss or None, LookupStop or None) over forms in order; a stop ends the probe."""
        missed = None
        for s in forms:
            try:
                self.web.get_json(search_url(s), s)
            except rsi1_net.DryRun as e:
                missed = missed or e
            except rb.LookupStop as e:
                return missed, e
        return missed, None

    def _chembl_spell(self, d, forms, rule):
        if rsi2_net.is_dry():
            missed, stop = self._probe(list(forms))
            if missed is None and stop is not None:
                raise stop
            if missed is not None:
                if rule == "CHEMBL_SPELLING_VARIANT" and stop is None:
                    done = set(forms)
                    self._probe([f for f in r4.code_forms(d) if f not in done])
                raise missed
        return super()._chembl_spell(d, forms, rule)


def load_part(part, online, names_root, cap_dir):
    """(ctx, Resolver4D, tables-check) of a part: the store's own context (its profile wrapped by RSI1 then RSI2), its
    names tables written only under names_root/<part>/, its lookup-cap file cap_dir/lookup-cap-<part>.json."""
    if part == "r3e":
        import net_p3e
        import r3e_store as res
        rsi2_net.wrap(net_p3e)
        ctx = res.load_context(online)
        base_cap = res.CAP_FILE_E
    else:
        import net_p5n
        import r3f_store as rfs
        rsi2_net.wrap(net_p5n)
        ctx = rfs.load_context(online)
        base_cap = rfs.CAP_FILE_F
    d = os.path.join(names_root, part)
    os.makedirs(d, exist_ok=True)
    ctx["nmx"].guard_file = os.path.join(d, "guard-names.json")
    ctx["nmx"].uniprot_file = os.path.join(d, "uniprot-names.json")
    with rsi1_store.patched(r4, Resolver4=Resolver4D):
        res4, check = r4.build(ctx, base_cap, os.path.join(cap_dir, "lookup-cap-" + part + ".json"))
    res4.abbrevs_by_pmid = ctx["abbrevs"]
    return ctx, res4, check


def build_part(part, online, out, names_root, cap_dir, r3e_store_dir=None):
    """tools/rsi1_store.py build_part with load_part above: out/<part>/{work,store}, rule-hits.jsonl,
    lookup-stops.json; returns (manifest, quarantine counts, Resolver4D)."""
    with rsi1_store.patched(rsi1_store, load_part=lambda p, o, n: load_part(p, o, n, cap_dir)):
        return rsi1_store.build_part(part, online, out, names_root, r3e_store_dir=r3e_store_dir)
