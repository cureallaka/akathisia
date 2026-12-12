"""Recompute the akathisia corpus counts behind the site review.

Usage:  py -I corpus_counts.py <raw dir> <out.json>

<raw dir> holds facebook/posts.*.json (UTF-8 with BOM) and
reddit/Akathisia_submissions + reddit/Akathisia_comments (JSON lines).
Standard library only. Reads the raw files; writes only <out.json>.
The JSON holds counts, labels and the patterns used: no names, ids or text.

A "writer" is one author key: Facebook author.id, Reddit username.
Reddit "[deleted]" and "AutoModerator" are left out (not one person).
Facebook anonymous members have their own per-person ids and are counted.
A theme count is the number of distinct writers with at least one post or
comment matching any of the theme's patterns (case-insensitive).
Loose counts are 'wrote about' counts; themes_checked adds strict own-story counts, hand-checked
shares and floors.
"""
import collections
import datetime
import json
import os
import random
import re
import statistics
import sys

EXCLUDE = {"rd:[deleted]", "rd:AutoModerator"}


# ---------------------------------------------------------------- loading
def akey(a):
    if isinstance(a, dict):
        for k in ("id", "userId", "profileId", "name", "url"):
            if a.get(k):
                return str(a.get(k))
        return json.dumps(a, sort_keys=True)[:80]
    return str(a)


def walk_comments(cs, out):
    for c in cs or []:
        if not isinstance(c, dict):
            continue
        txt = c.get("text") or c.get("content") or c.get("body") or ""
        out.append(("fb", "comment", "fb:" + akey(c.get("author")),
                    c.get("createdAt") or c.get("created_at") or 0, txt))
        for k in ("replies", "comments", "children"):
            if c.get(k):
                walk_comments(c[k], out)


def load(raw):
    recs = []
    fbdir = os.path.join(raw, "facebook")
    for fn in sorted(os.listdir(fbdir)):
        if not (fn.startswith("posts.") and fn.endswith(".json")):
            continue
        with open(os.path.join(fbdir, fn), encoding="utf-8-sig") as f:
            data = json.load(f)
        for po in data:
            recs.append(("fb", "post", "fb:" + akey(po.get("author")),
                         po.get("createdAt") or 0, po.get("content") or ""))
            walk_comments(po.get("comments"), recs)
    for fn, kind in (("Akathisia_submissions", "post"), ("Akathisia_comments", "comment")):
        with open(os.path.join(raw, "reddit", fn), encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                if kind == "post":
                    txt = (o.get("title") or "") + "\n" + (o.get("selftext") or "")
                else:
                    txt = o.get("body") or ""
                recs.append(("rd", kind, "rd:" + (o.get("author") or "?"),
                             int(float(o.get("created_utc") or 0)), txt))
    # drop exact repeats (same writer, same opening 300 characters)
    seen, out = set(), []
    for r in recs:
        k = (r[2], r[4][:300])
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return [r for r in out if r[2] not in EXCLUDE]


def month(ts):
    try:
        if isinstance(ts, str) and not ts.strip().lstrip("-").isdigit():
            return ts[:7]
        v = int(float(ts))
        if v <= 0:
            return None
        if v > 1e11:
            v /= 1000
        return datetime.datetime.fromtimestamp(v, datetime.timezone.utc).strftime("%Y-%m")
    except (ValueError, OverflowError, OSError):
        return None


# ---------------------------------------------------------------- themes
# id, label, patterns (any matches), optional "requires" (text must also match)
AKA = r"akath|\baka\b"
THEMES = [
    ("akathisia_named", "Names akathisia (any mention)",
     [r"akath|\baka\b|akas"]),
    ("T01_torture_hell", "Torture, hell, worse than death, out of their skin",
     [r"\btortur|living hell|pure hell|hell on earth|this hell|in hell\b|worse than (death|dying|cancer)"
      r"|(crawl|jump|rip|tear|climb)\w* out of (my|your|their|his|her|our) (own )?skin"]),
    ("T02_terror", "Terror, dread, doom",
     [r"\b(terror|terrified|dread|doom|petrified|horror)"]),
    ("T03_pacing", "Pacing or rocking",
     [r"\bpac(e|ing|ed)\b|\brocking\b"]),
    ("T03b_pacing_hours", "Gives hours or whole days of pacing",
     [r"pac\w*[^.!?\n]{0,40}(\d+|all|whole|entire) (hours?|day|night)|(\d+) hours? (a|per|each) day[^.!?\n]{0,40}pac"]),
    ("T04_suicidal", "Suicidal thoughts",
     [r"suicid|\bSI\b|kill myself|end (it all|my life)|unalive|don'?t want to (live|be alive|be here)|take my (own )?life"]),
    ("T05_will_it_end", "Asks how long, whether it ends, or fears it is permanent",
     [r"how long (does|did|will|until|before|can|is)|will (this|it|i) (ever )?(go away|end|heal|stop|get better)"
      r"|does it (ever )?(go away|get better|end|stop)|is there (any )?hope|permanent|forever|never (go away|end|heal|get better)"]),
    ("T06a_dismissed", "Doctors didn't know it, didn't believe it, or called it anxiety, relapse, FND",
     [r"gasli[tg]|never (even )?heard of (it|akathisia|aka)|(said|says|told me|thinks?|called it|diagnosed (it |me )?(as|with)|blamed)"
      r".{0,40}(anxiety|panic attack|in my head|psychosomatic|relapse|fnd|functional|somat)|dismiss|didn'?t believe me"
      r"|don'?t believe me|no one believes|nobody believes|clueless"]),
    ("T06b_dose_raised_or_drug_added", "Dose raised or more drugs added",
     [r"(more|another|added|new|different) (meds|drugs|pills|medication|antipsychotic)|upped (my|the) dose|increased (my|the) dose"]),
    ("T07_fear_er_ward", "Afraid of the ER, hospital or psych ward",
     [r"(afraid|scared|terrified|fear|won'?t|don'?t want)[^.!?\n]{0,60}(hospital|ward|sectioned|5150|committed|locked up|\ber\b|emergency room|inpatient|psych unit|\ba ?& ?e\b)"]),
    ("T08_never_warned", "Never warned, wish they had been told",
     [r"(wish|if only).{0,40}(knew|known|told|warned)|never (told|warned)|wasn'?t (told|warned)|no ?one (told|warned)"
      r"|informed consent|didn'?t warn"]),
    ("T09a_withdrawal", "Withdrawal or stopping as the cause",
     [r"cold turkey|abrupt|too fast|too quick|rapid(ly)? taper|ripped off|withdraw"]),
    ("T09b_too_fast", "Stopped cold turkey or too fast",
     [r"cold turkey|\bct'?(ed|d)?\b(?! ?scans?)(?! ?with contrast)|abrupt|too fast|too quick|rapid(ly)? taper"]),
    ("T09c_slow_taper", "Slow, micro or liquid taper",
     [r"(slow|micro|hyperbolic|10 ?%|5 ?%|liquid|very slow)[ -]?(taper|tapering)|microtaper|titrat|ashton"]),
    ("T10a_benzo_trap", "Benzo tolerance, withdrawal, paradox, dependence",
     [r"(benzo|klonopin|clonazepam|ativan|lorazepam|valium|diazepam|xanax)[^.!?\n]{0,80}"
      r"(tolerance|withdraw|interdose|paradox|made (it|me|things) worse|trap|hooked|dependen)"]),
    ("T10b_benzo_named", "Names a benzodiazepine",
     [r"(?<![a-z])(benzo|clonazepam|klonopin|rivotril|lorazepam|ativan|diazepam|valium|alprazolam|xanax)"]),
    ("T11a_windows_waves", "Windows and waves",
     [r"windows? ?(and|&|n|or|/) ?waves?|waves? ?(and|&|or|/) ?windows?",
      r"\b(a|in a|had a|have a|having a|good|great|small|little|short|brief|long|first|nice|big|real) window\b",
      r"\bwindows? of (relief|normal|calm|feeling)",
      r"\b(in a|had a|having a|bad|big|huge|another|new|horrible|awful|terrible|massive|intense|this|a) wave\b(?! of (nausea|heat))",
      r"\bwaves? of (akathisia|aka|terror|panic|restless\w*|symptoms|anxiety|dread|doom|agitation)"]),
    ("T11b_sensitive_to_everything", "Sensitive to everything, kindling",
     [r"(sensitiv|react)\w* to (everything|all|any|every)|can'?t tolerate (anything|any)|hypersensitiv|kindl"]),
    ("T11c_named_trigger", "A named trigger brought it back or made it worse",
     [r"(caffeine|coffee|alcohol|sugar|supplement|vitamin|antibiotic|stress)[^.!?\n]{0,50}"
      r"(trigger|flare|worse|set (me )?back|setback|brought (it )?back)"]),
    ("T12a_asks_success_stories", "Asks for success stories or people who recovered",
     [r"success stor|anyone (who|that) (has )?(healed|recovered)|has anyone (healed|recovered|gotten better)"]),
    ("T12b_encourages_others", "Tells others it passes or they will heal",
     [r"it (does|will) get better|it will pass|this will pass|you will (heal|recover|get through)|you'?ll (heal|recover|get through)"
      r"|hang in there|don'?t give up|there is hope"]),
    ("T13a_lives_lost", "Lost job, marriage, home, years; on disability",
     [r"lost (my )?(job|everything|career|marriage|wife|husband|friends|whole life|house|home|business|years)|quit my job|had to quit"
      r"|on disability|dropped out|(husband|wife|partner|boyfriend|girlfriend|fianc\w*|spouse)[^.!?\n]{0,30}left me|divorce"]),
    ("T13b_family_doesnt_believe", "Family or partner doesn't understand or believe them",
     [r"(husband|wife|partner|family|parents|mom|mum|mother|dad|father|boyfriend|girlfriend|friends)[^.!?\n]{0,40}"
      r"(doesn'?t|don'?t|didn'?t|did not|does not|never|won'?t) (understand|believe|get it|care|support)"
      r"|(thinks?|thought|said|says) i('?m| am| was) (faking|crazy|lazy|making it up|drug seeking|exaggerat)"]),
    ("T14_relative_writing", "Writes about a relative who has it",
     [r"\bmy (son|daughter|husband|wife|mom|mum|mother|dad|father|brother|sister|partner|boyfriend|girlfriend|child|kid|loved one)"
      r"('s)? (has|have|is|got|was|suffer|developed|dealing|been|having|paces|pacing|can'?t)[^.!?\n]{0,80}(akath|\baka\b|restless|pac)"]),
    ("came_back_any", "Says akathisia came back (anywhere in the corpus)",
     [r"(akathisia|\baka\b)[^.!?\n]{0,40}\b(came back|come back|coming back|returned|is back|was back|relapse\w*|recurr\w*)",
      r"\b(came back|returned|relapse\w*)\b[^.!?\n]{0,20}(akathisia|\baka\b)",
      r"\bit (came|has come|is coming|keeps coming) back\b"],
     AKA),
]


def count_theme(recs, patterns, requires=None):
    rx = [re.compile(p, re.I) for p in patterns]
    req = re.compile(requires, re.I) if requires else None
    by = collections.defaultdict(set)
    for r in recs:
        t = norm(r[4])
        if any(x.search(t) for x in rx) and (req is None or req.search(t)):
            by[r[0]].add(r[2])
    return {"writers": len(by["fb"]) + len(by["rd"]), "facebook": len(by["fb"]), "reddit": len(by["rd"])}


# Relative posts, second method: a post naming a relative and akathisia, written
# mostly in the third person and without "my akathisia" / "I have akathisia".
FAM = re.compile(r"\bmy (adult )?(son|daughter|husband|wife|brother|sister|mom|mum|mother|dad|father|partner|boyfriend|girlfriend"
                 r"|child|kid|loved one|fianc\w*|grandson|granddaughter)\b", re.I)
P3 = re.compile(r"\b(he|she|him|her|his|hers|he's|she's)\b", re.I)
P1 = re.compile(r"\b(i|me|my|i'm|i've)\b", re.I)
SELF = re.compile(r"\bmy (akathisia|aka)\b|\bi (have|had|got) (akathisia|aka)", re.I)
AKA_R = re.compile(AKA, re.I)


def relative_post_writers(recs):
    by = collections.defaultdict(set)
    for r in recs:
        t = r[4]
        if r[1] == "post" and FAM.search(t) and AKA_R.search(t):
            n3, n1 = len(P3.findall(t)), len(P1.findall(t))
            if n3 >= 4 and n3 >= 0.6 * n1 and not SELF.search(t):
                by[r[0]].add(r[2])
    return {"writers": len(by["fb"]) + len(by["rd"]), "facebook": len(by["fb"]), "reddit": len(by["rd"])}


# ---------------------------------------------------------------- recovery
CLAIM = re.compile(
    r"(\b(i'?m|i am|i have|i've|i was|i feel|i got|i finally|i'?ve been)\b[^.!?\n]{0,35}\b(fully |completely |100 ?% |totally |finally "
    r"|mostly |almost |basically |pretty much |now )?(healed|recovered|cured|akathisia[- ]free|aka[- ]free|symptom[- ]free|back to normal"
    r"|back to my old self)\b)"
    r"|(\b(my )?(akathisia|aka)\b[^.!?\n]{0,25}\b(is|was|has|had) (now |completely |totally |fully |finally )?(gone|resolved|disappeared"
    r"|went away|cleared|subsided|stopped|healed))"
    r"|(\b(akathisia|aka|it) (completely |totally |finally |eventually |fully )?(went away|disappeared|resolved|cleared up|stopped|faded)\b)"
    r"|(success story|recovery story|healing story|healed story|i made it out|other side of (this|it|akathisia))", re.I)
NEG = re.compile(r"\b(not|never|haven'?t|hasn'?t|isn'?t|wasn'?t|won'?t|until|when i|once i|if i|hope|hoping|wish|will i|will it|would"
                 r"|could|did it|does it|has anyone|anyone who|people who|those who|did you|are you|have you)\b[^.!?\n]{0,25}$", re.I)
CLAIM_CONTEXT = re.compile(r"akath|\baka\b|restless|pacing|it\b", re.I)


def is_claim(t):
    for m in CLAIM.finditer(t):
        if NEG.search(t[max(0, m.start() - 45): m.start()]):
            continue
        end = re.search(r"[.!?\n]", t[m.end():])
        if end and t[m.end() + end.start()] == "?":
            continue
        return m
    return None


CREDITS = [
    ("stopping_the_drug", "Stopping or getting off the drug that caused it",
     r"(stopp?ed|quit|came off|got off|getting off|off of|discontinu\w*|tapered off|weaned off|off all)[^.!?\n]{0,40}"
     r"(med|drug|pill|abilify|latuda|seroquel|zyprexa|risperdal|ssri|antipsychotic|it\b)"),
    ("propranolol", "Propranolol or another beta blocker", r"propran\w*|propanolol|inderal|beta ?blocker"),
    ("faith_prayer", "Faith or prayer", r"\b(god|pray|prayer|jesus|faith)\b"),
    ("switch_lower_reinstate", "Switching, lowering or going back on a drug",
     r"switch\w* (to|me)|reinstat\w*|lowered (my|the) dose|reduc\w* (my|the) dose|caplyta|clozapine|clozaril"),
    ("nervous_system_work", "Brain retraining, meditation, breathing, therapy",
     r"therap|dnrs|primal trust|meditat|breath|yoga|vagus|acceptance|mindful"),
    ("anticholinergic", "Benadryl, Cogentin or another anticholinergic",
     r"cogentin|benztropine|benadryl|diphenhydramine|artane|procyclidine|akineton"),
    ("support_group", "The group or community", r"this group|this sub|support group|the group"),
    ("mirtazapine", "Mirtazapine", r"mirtazapine|remeron|\bmirt\b"),
    ("exercise", "Exercise, walking, running, swimming", r"exercis|\brunning\b|\bwalk(ing|s)\b|\bgym\b|jogging|swim"),
    ("gabapentinoid", "Gabapentin or pregabalin", r"gabapentin|neurontin|pregabalin|lyrica"),
    ("time", "Time, waiting it out",
     r"\btime\b[^.!?\n]{0,30}\b(heal|healed|cure|only|was the|is the|did it)|just (waited|time)|waited it out|wait(ing)? it out|ride it out|rode it out"),
    ("cannabis", "Cannabis or CBD", r"\bcbd\b|cannabis|marijuana|\bweed\b|\bthc\b"),
    ("diet", "Diet (no sugar, caffeine or alcohol; clean eating)",
     r"no (sugar|caffeine|coffee|alcohol)|cut (out )?(sugar|caffeine|coffee|alcohol|gluten|dairy)|clean diet|diet|carnivore|vegan|keto|whole foods"),
    ("magnesium", "Magnesium or Epsom salts", r"magnesium|epsom"),
    ("b_vitamins", "Vitamin B6, B12, niacin, B complex", r"\bb ?6\b|pyridox|p5p|b complex|b-complex|niacin|\bb ?12\b"),
    ("slow_taper", "Slow taper", r"(slow|micro|hyperbolic|10 ?%|5 ?%|liquid)[ -]?taper|tapered (very )?slow"),
    ("benzodiazepine", "A benzo (named both as help and as cause)", r"benzo|klonopin|clonazepam|ativan|lorazepam|valium|diazepam|xanax|alprazolam"),
    ("cold_water", "Cold water or cold showers", r"cold shower|cold water|ice bath|cold plunge"),
    ("distraction", "Distraction", r"distract"),
]

# How it started: first match wins, in this order, over all of the writer's recovery texts.
ONSET = [
    ("one_er_or_antinausea_dose", "One ER or anti-nausea dose",
     r"compazine|prochlorperazine|reglan|metoclopramide|droperidol|maxolon|phenergan|promethazine|haldol (shot|iv|injection)|\biv\b|\ber\b"
     r"|emergency room|one dose|single dose"),
    ("antipsychotic", "Antipsychotic",
     r"abilify|aripiprazole|latuda|lurasidone|seroquel|quetiapine|zyprexa|olanzapine|risperdal|risperidone|invega|vraylar|haldol"
     r"|antipsychotic|geodon|rexulti"),
    ("ssri_snri", "SSRI or SNRI",
     r"ssri|snri|zoloft|sertraline|lexapro|escitalopram|citalopram|celexa|prozac|fluoxetine|paxil|paroxetine|effexor|venlafaxine"
     r"|cymbalta|duloxetine"),
    ("benzo_or_gabapentinoid_withdrawal", "Benzo or gabapentinoid withdrawal",
     r"benzo|klonopin|clonazepam|ativan|lorazepam|valium|diazepam|xanax|gabapentin|lyrica|pregabalin"),
]

# How it started, as three paths for the site. First match wins, in this order.
# "stopping" looks for withdrawal words (and benzo/gabapentinoid names, which in this corpus are mostly withdrawal);
# a taper or switch that cured an on-the-drug case is deliberately NOT read as "stopping".
PATHS = [
    ("one-dose", "A single ER or anti-nausea dose", ONSET[0][2]),
    ("stopping", "Withdrawal, taper or switch",
     r"withdraw\w*|cold turkey|\bct\b(?! ?scans?)|abrupt\w*|protracted|\bpaws\b|interdose|discontinuation|benzo|klonopin|clonazepam"
     r"|ativan|lorazepam|valium|diazepam|xanax|gabapentin|lyrica|pregabalin"),
    ("on-it", "Came on while taking it or after a raise",
     ONSET[1][2] + "|" + ONSET[2][2] + r"|wellbutrin|bupropion|(upped|increased|raised) (my |the )?dose|side effect"),
]

DUR = re.compile(r"\b(\d+(?:\.\d+)?|a|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|eighteen|a few|several|couple of|couple)"
                 r"\s*(\+\s*)?(day|week|month|year)s?\b", re.I)
WORDN = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "eighteen": 18, "a few": 3, "several": 4, "couple of": 2, "couple": 2}
BUCKETS = ["under_1_month", "1_to_3_months", "3_to_6_months", "6_to_12_months", "1_to_2_years", "2_to_5_years", "over_5_years"]
RETURN = re.compile(r"came back|returned|relapse|flare|wave|retrigger", re.I)
RESIDUE = re.compile(r"anhedonia|dpdr|derealiz|depersonal|ptsd|trauma|insomnia|sensitiv|can'?t (drink|tolerate)|not 100|still (have|get|feel)"
                     r"|lingering|residual", re.I)


def months(m):
    n, u = m.group(1).lower(), m.group(3).lower()
    v = float(n) if re.match(r"\d", n) else WORDN.get(n, 0)
    return v / 30 if u == "day" else v / 4.3 if u == "week" else v if u == "month" else v * 12


def bucket(d):
    return (BUCKETS[0] if d < 1 else BUCKETS[1] if d <= 3 else BUCKETS[2] if d <= 6 else BUCKETS[3] if d <= 12
            else BUCKETS[4] if d <= 24 else BUCKETS[5] if d <= 60 else BUCKETS[6])


def recovery(recs):
    claims = {}
    for r in recs:
        t = r[4]
        if len(t) < 60:
            continue
        m = is_claim(t)
        if m and CLAIM_CONTEXT.search(t):
            claims.setdefault(r[2], []).append((r, m))
    cred = collections.Counter()
    path_n = collections.Counter()
    onset_n = collections.Counter()
    durs_path = collections.defaultdict(list)
    durs_onset = collections.defaultdict(list)
    returned = residue = 0
    cred_rx = [(k, re.compile(p, re.I)) for k, _, p in CREDITS]
    path_rx = [(k, re.compile(p, re.I)) for k, _, p in PATHS]
    onset_rx = [(k, re.compile(p, re.I)) for k, _, p in ONSET]
    for a, L in claims.items():
        win = " ".join(r[4][max(0, m.start() - 500): m.end() + 500] for r, m in L)
        for k, R in cred_rx:
            if R.search(win):
                cred[k] += 1
        full = " ".join(r[4] for r, m in L)
        path = next((k for k, R in path_rx if R.search(full)), "unclassified")
        onset = next((k for k, R in onset_rx if R.search(full)), "other_or_unclear")
        path_n[path] += 1
        onset_n[onset] += 1
        ds = []
        for r, m in L:
            t = r[4]
            s = t.rfind(".", 0, m.start())
            s = 0 if s < 0 else s
            e = t.find(".", m.end())
            e = len(t) if e < 0 else e
            for dm in DUR.finditer(t[max(0, s - 200): min(len(t), e + 200)]):
                ds.append(months(dm))
        if ds:
            durs_path[path].append(max(ds))
            durs_onset[onset].append(max(ds))
        if RETURN.search(win):
            returned += 1
        if RESIDUE.search(win):
            residue += 1
    pool = [a for a, L in claims.items() if max(len(x[0][4]) for x in L) >= 300]
    return claims, cred, path_n, onset_n, durs_path, durs_onset, returned, residue, pool


# Hand labels for the 60-claimant sample (see method.hand_check). Recorded by hand, not computed.
HAND_CHECK = {
    "sample_size": 60,
    "full_or_near_recovery": 27,
    "partial_recovery_with_residue": 9,
    "recovered_then_it_came_back": 5,
    "not_a_recovery_claim": 19,
}

# Flat theme keys used by the site -> internal theme ids above.
FLAT = [
    ("torture", "T01_torture_hell"), ("terror_waking", "T02_terror"), ("pacing", "T03_pacing"),
    ("pacing_hours", "T03b_pacing_hours"), ("suicidal_pull", "T04_suicidal"), ("will_it_end", "T05_will_it_end"),
    ("dismissed", "T06a_dismissed"), ("raised", "T06b_dose_raised_or_drug_added"), ("er_fear", "T07_fear_er_ward"),
    ("never_warned", "T08_never_warned"), ("withdrawal", "T09a_withdrawal"), ("cold_turkey", "T09b_too_fast"),
    ("slow_taper", "T09c_slow_taper"), ("benzo_trap", "T10a_benzo_trap"), ("benzo_named", "T10b_benzo_named"),
    ("waves", "T11a_windows_waves"), ("sensitive_after", "T11b_sensitive_to_everything"), ("trigger", "T11c_named_trigger"),
    ("success_asked", "T12a_asks_success_stories"), ("you_will_heal", "T12b_encourages_others"), ("lives_lost", "T13a_lives_lost"),
    ("relatives", "T14_relative_writing"), ("came_back", "came_back_any"),
]
BUCKET_LABELS = ["under 1 month", "1-3 months", "3-6 months", "6-12 months", "1-2 years", "2-5 years", "over 5 years"]


# ---------------------------------------------------------------- strict own-story counts
# For each theme the site shows: the loose "wrote about" count (THEMES above) and a strict count of writers
# who wrote it about themselves, in the first person. Text is normalised (curly apostrophes -> ').
# A strict match must sit in a sentence that (fp) contains I/me/my, (noq) does not end in "?", and (neg) is not
# preceded within 35 characters by the given negating or hypothetical words.
def norm(t):
    return t.replace("’", "'").replace("‘", "'")


FP = re.compile(r"\b(i|i'm|im|i've|i'd|i'll|me|my|myself|mine)\b", re.I)
BZ = r"(benzo\w*|klonopin|klon\b|clonazepam|ativan|lorazepam|valium|diazepam|xanax|alprazolam|rivotril)"
HYPO = r"\b(if|should|would|could|whether|considering|thinking (of|about)|plan(ning)? to|want to|going to|not|never|don't|didn't|won't|no)\b[^.!?\n]{0,25}$"
OTHERS = (r"\b(he|she|they|brother|sister|son|daughter|friend|husband|wife|mom|mum|mother|dad|father|people|someone|person"
          r"|others|cousin|uncle|aunt|partner|boyfriend|girlfriend)\b[^.!?\n]{0,40}$")
FEAR = r"\b(if|when|might|may|could|will|would|scared|afraid|worried|fear\w*|hope|in case|unless|whether|almost|nearly)\b[^.!?\n]{0,30}$"

# key: (strict label, pattern, fp, noq, neg, text must also match)
STRICT = {
    "cold_turkey": ("Stopped a medicine cold turkey or too fast themselves",
                    r"\b(i|i've|i'd|i was|i got|i had|we|me|my (doctor|dr|psych\w*|gp))\b[^.!?\n]{0,50}"
                    r"(cold[- ]?turkey|\bct'?(ed|d)?\b(?! ?scan)|abrupt\w*|too (fast|quick\w*)|rapid(ly)? taper\w*|ripped off|yanked off)",
                    True, True, HYPO, None),
    "raised": ("Had their own dose raised or drugs added",
               r"(upped|increased|raised|doubled|bumped( up)?|went up on) (my|the) (dose|dosage|mg)|\b(added|put me on|gave me|prescribed( me)?"
               r"|started me on) (another|more|a second|an additional|a new) (drug|med|meds|medication|antipsychotic|pill)"
               r"|(kept|keep|just) (adding|giving me|upping|increasing)|threw more (meds|drugs)",
               True, True, HYPO, None),
    "dismissed": ("Were themselves told it was anxiety, panic, relapse, psychosis or in their head",
                  r"(said|says|told me|told us|called it|thought it was|think it's|thinks it's|diagnosed( me)?( it)?( as| with)?|insist\w*"
                  r"|blamed it on|chalked it up to|wrote it off as|labell?ed (it|me))[^.!?\n]{0,40}(anxiety|panic|in my head|all in (my|your) head"
                  r"|psychosomatic|relapse|\bfnd\b|functional|somat\w*|psychosis|psychotic|bipolar|mania|manic|conversion|drug seeking|just stress)"
                  r"|\b(i was|i got|i've been|i am|i'm|i keep getting|me)\b[^.!?\n]{0,20}(misdiagnos\w*|gaslit|gaslighted|dismissed|brushed off)"
                  r"|(didn't|don't|wouldn't|won't|doesn't|refused to) believe me|no ?one believe[sd] me|nobody believe[sd] me",
                  True, True, None, None),
    "benzo_trap": ("Wrote of their own benzo tolerance, dependence or withdrawal",
                   BZ + r"[^.!?\n]{0,60}(tolerance|withdraw\w*|\bwd\b|interdose|paradox\w*|stopped working|hooked|dependen\w*|trapped|addicted)"
                   r"|(tolerance|withdraw\w*|\bwd\b|interdose|hooked|dependen\w*|addicted) (to|from|of|off) (the |my )?" + BZ,
                   True, True, r"\b(no|never|without|didn't|don't|if|whether)\b[^.!?\n]{0,20}$", None),
    "suicidal_pull": ("Wrote of their own suicidal thoughts or wanting to die",
                      r"(suicid\w*(?! ?(hot ?line|prevention|watch|risk|warning|rate|line))|\bsi\b|kill myself|end it all|end my life|unalive"
                      r"|(?<!n't )(?<!not )want(ed)? to die|wish(ed)? i (was|were) dead|rather be dead|don't want to (live|be alive|be here|exist)"
                      r"|didn't want to (live|be alive|be here)|take my (own )?life)",
                      True, True, OTHERS, None),
    "will_it_end": ("Asked, or feared, whether it would ever end",
                    r"will (this|it|i|the akathisia|my akathisia|aka|my aka) (ever )?(go away|end|heal|stop|get better|recover|pass|be over)"
                    r"|does (this|it|akathisia|aka) (ever )?(go away|get better|end|stop|pass)|is (this|it|akathisia|aka|mine) permanent"
                    r"|will i (ever )?(be|feel) (normal|okay|ok|myself|the same)|will i ever|is there (any )?hope|(be|stay) like this forever"
                    r"|(afraid|scared|terrified|fear\w*|worried|worry)[^.!?\n]{0,40}(permanent|forever|never (go away|end|heal|get better|recover))",
                    False, False, None, r"akath|\baka\b|restless|pacing|this|it\b"),
    "er_fear": ("Wrote that they themselves feared the ER, hospital or a ward",
                r"(afraid|scared|terrified|fear\w*|won't go|don't want to go|refuse to go|never going back)[^.!?\n]{0,60}"
                r"(hospital|psych ward|\bward\b|sectioned|5150|committed|locked up|\ber\b|emergency room|inpatient|psych unit|\ba ?& ?e\b)",
                True, True, None, None),
    "pacing": ("Paced or rocked themselves",
               r"\b(i|i'm|i was|i've been|i have been|i keep|i kept|i would|i'd|i just|i can't stop|i couldn't stop|i'm still|i started|me)\b"
               r"[^.!?\n]{0,25}\b(pac(e|es|ing|ed)|rock(ing|ed)|walk(ing|ed)? (around|all day|all night|for hours|the floor|up and down"
               r"|back and forth|in circles))\b(?! (yourself|myself|of))",
               True, True, r"\b(don't|do not|didn't|never|not|own|slow|steady|if)\b[^.!?\n]{0,20}$", None),
    "torture": ("Called their own akathisia torture, hell, worse than death, or out of their skin",
                THEMES[1][2][0], True, True, OTHERS, None),
    "terror_waking": ("Felt terror, dread or doom themselves",
                      r"(feel\w*|felt|wake|woke|waking|constant|pure|inner|extreme|intense|sheer|overwhelming|impending|sense of|state of|full of"
                      r"|filled with)[^.!?\n]{0,20}\b(terror|dread|doom|horror)|\b(terror|dread|doom)\b[^.!?\n]{0,30}(all day|24/7|every (day|morning"
                      r"|night)|constant|when i wake|in the morning|on waking)",
                      True, True, None, None),
    "waves": ("Had windows and waves themselves", None, True, True, OTHERS, None),
    "sensitive_after": ("Were left sensitive to everything themselves",
                        r"\b(i'm|i am|i've become|i have become|i became|i'm now|i'm so|i'm very|i'm extremely|i got|my (body|brain|nervous system"
                        r"|system) (is|has become))\b[^.!?\n]{0,30}(sensitiv\w*|react\w*|intoleran\w*)[^.!?\n]{0,30}\b(everything|all|any|every"
                        r"|anything|meds|medications|supplements)\b|\bi (can't|cannot) tolerate (anything|any|most)|\b(i'm|i am|i got|i've been"
                        r"|my brain|my nervous system|i'm now)[^.!?\n]{0,20}kindl\w*|\b(i'm|i am|i've become|my \w+ is)[^.!?\n]{0,20}hypersensitiv\w*",
                        True, True, None, None),
    "trigger": ("Named a trigger that made their own akathisia worse or brought it back", None, True, True, OTHERS, None),
    "came_back": ("Said their own akathisia came back",
                  r"\b(my (akathisia|aka|symptoms)|it|the akathisia|the aka)\b[^.!?\n]{0,30}\b(came back|come back|returned|is back|was back"
                  r"|relapsed|flared( up)?|started again)\b",
                  True, True, FEAR, r"akath|\baka\b"),
    "lives_lost": ("Lost a job, partner, home or years themselves",
                   r"\bi (lost|had to (quit|leave|give up|drop out of)|quit|dropped out of) (my )?(job|career|marriage|wife|husband|friends|home|house"
                   r"|business|whole life|everything|years|life|relationship|partner|apartment|university|college|school|studies|work)\b"
                   r"|\bmy (husband|wife|partner|boyfriend|girlfriend|fianc\w*|spouse)[^.!?\n]{0,30}left me|\bi('m| am| got)( now)? (divorced"
                   r"|getting divorced)|\bi('m| am| went| had to go) on disability|\bi (got|was) fired|i (can't|couldn't) work",
                   True, True, r"\b(almost|nearly|afraid|scared|worried|might|could|will|would|if|don't want to)\b[^.!?\n]{0,20}$", None),
    "withdrawal": ("Said their own akathisia began on stopping, tapering or withdrawal",
                   r"(akath\w*|\baka\b)[^.!?\n]{0,50}\b(from|after|during|caused by|due to|since|when i)\b[^.!?\n]{0,40}(withdraw\w*|\bwd\b"
                   r"|cold[- ]?turkey|taper\w*|stopp?(ed|ing)|coming off|came off|quitting|quit|discontinu\w*|getting off|got off|weaning|weaned)"
                   r"|(withdraw\w*|\bwd\b|cold[- ]?turkey|taper\w*|stopp?(ed|ing)|coming off|came off|quitting|quit|discontinu\w*|got off"
                   r"|getting off|weaned|weaning)[^.!?\n]{0,60}(gave me|caused|brought on|triggered|led to|developed|induced|got)[^.!?\n]{0,20}"
                   r"(akath\w*|\baka\b)|withdrawal[- ](induced )?akath\w*",
                   True, True, r"\b(not|never|wasn't|isn't|didn't|if|whether|no)\b[^.!?\n]{0,20}$", None),
    "never_warned": ("Were never warned themselves",
                     r"(never|nobody|no one|no-one|wasn't|was not|didn't|did not)[^.!?\n]{0,20}(told|warned|informed|mention\w*)[^.!?\n]{0,40}"
                     r"(me|us|him|her|about|of|side effect|akath|risk)|if only i'd known|wish i'd (been told|been warned|known)",
                     True, True, None, None),
}
SITE_THEMES = ["cold_turkey", "raised", "dismissed", "benzo_trap", "suicidal_pull", "will_it_end", "er_fear", "pacing", "torture",
               "terror_waking", "waves", "sensitive_after", "trigger", "came_back", "lives_lost", "withdrawal", "never_warned"]
LOOSE_LABELS = {
    "cold_turkey": "wrote about stopping cold turkey or too fast", "raised": "wrote about more drugs or a higher dose",
    "dismissed": "wrote about doctors dismissing it, not knowing it, or calling it anxiety", "benzo_trap": "wrote about benzo tolerance, withdrawal or dependence",
    "suicidal_pull": "wrote about suicide", "will_it_end": "wrote 'how long', 'forever' or 'permanent' about it",
    "er_fear": "wrote of fear near a mention of the ER, hospital or a ward", "pacing": "wrote about pacing or rocking",
    "torture": "called it torture, hell, worse than death, or out of their skin", "terror_waking": "wrote of terror, dread or doom",
    "waves": "wrote about windows and waves", "sensitive_after": "wrote about being sensitive to everything or kindling",
    "trigger": "named a trigger (caffeine, alcohol, sugar, supplements, antibiotics, stress)", "came_back": "wrote that akathisia came back",
    "lives_lost": "wrote about lost jobs, partners, homes or years", "withdrawal": "wrote about withdrawal or stopping too fast",
    "never_warned": "wrote about not being warned or wishing they had known",
}
FLAT_ID = dict(FLAT)
THEME_BY_ID = {t[0]: t for t in THEMES}


def strict_spec(key):
    label, pat, fp, noq, neg, ctx = STRICT[key]
    if pat is None:  # reuse the loose patterns, with the first-person and question filters
        pats = THEME_BY_ID[FLAT_ID[key]][2]
    else:
        pats = [pat]
    return label, [re.compile(p, re.I) for p in pats], fp, noq, (re.compile(neg, re.I) if neg else None), (re.compile(ctx, re.I) if ctx else None)


def strict_hit(t, rxs, fp, noq, neg, ctx):
    if ctx is not None and not ctx.search(t):
        return None
    for rx in rxs:
        for m in rx.finditer(t):
            s = max(t.rfind(c, 0, m.start()) for c in ".!?\n") + 1
            ends = [i for i in (t.find(c, m.end()) for c in ".!?\n") if i >= 0]
            e = min(ends) if ends else len(t)
            sent = t[s:e + 1]
            if fp and not FP.search(sent):
                continue
            if noq and t[e:e + 1] == "?":
                continue
            if neg is not None and neg.search(t[max(s, m.start() - 35):m.start()]):
                continue
            return m
    return None


def theme_hits(recs, key, strict):
    """writer key -> list of (text, start, end) in corpus order"""
    by = collections.defaultdict(list)
    if strict:
        _, rxs, fp, noq, neg, ctx = strict_spec(key)
    else:
        spec = THEME_BY_ID[FLAT_ID[key]]
        rxs = [re.compile(p, re.I) for p in spec[2]]
        req = re.compile(spec[3], re.I) if len(spec) > 3 else None
    for r in recs:
        t = norm(r[4])
        if strict:
            m = strict_hit(t, rxs, fp, noq, neg, ctx)
        else:
            if req is not None and not req.search(t):
                continue
            m = next((x for x in (rx.search(t) for rx in rxs) if x), None)
        if m:
            by[r[2]].append((t, m.start(), m.end()))
    return by


LOOSE_N, STRICT_N = 10, 12


def theme_sample(by, key, strict):
    """Seeded sample for the hand check: random.Random(7100 + i) for the loose count, 7200 + i for the strict one,
    where i is the theme's place in SITE_THEMES; writers sorted by key; one matching text per writer chosen by the same RNG."""
    i = SITE_THEMES.index(key)
    rng = random.Random((7200 if strict else 7100) + i)
    ws = sorted(by)
    pick = rng.sample(ws, min(STRICT_N if strict else LOOSE_N, len(ws)))
    out = []
    for w in pick:
        t, s, e = rng.choice(by[w])
        out.append(re.sub(r"\s+", " ", t[max(0, s - 110): e + 80]))
    return out


# ---------------------------------------------------------------- per-writer recovery table, filtered times, hand labels
EXTRA_CREDITS = [
    ("off_and_wait", "Got off the drug or drugs and waited",
     r"(stopp?ed|quit|came off|got off|getting off|off of|discontinu\w*|tapered off|weaned off|off all|off everything)[^.!?\n]{0,40}"
     r"(med|drug|pill|abilify|latuda|seroquel|zyprexa|risperdal|ssri|antipsychotic|it\b|everything)|(drug|med|medication|pill)s?[- ]free"
     r"|off (all|everything|of everything)\b|\btime\b[^.!?\n]{0,30}\b(heal|healed|cure|only|was the|is the|did it)|wait(ed|ing)? it out"
     r"|r[io]de it out|just (waited|time)"),
    ("back_on_switch_or_lower", "Went back on, switched or lowered a drug",
     r"reinstat\w*|went back on|back on (it|my|the|a)\b|updos\w*|switch\w* (to|me|back|from)|(lowered|reduc\w*|dropped|cut) (my|the) dose"
     r"|lower(ed)? (the )?dose|caplyta|clozapine|clozaril"),
]
ALL_CREDITS = CREDITS + EXTRA_CREDITS
BAD_AFTER = re.compile(r"^\s*(ago|out\b|later|since|free|clean|off\b|drug[- ]free|med[- ]free|sober|of (being|taking|use|using)|on it|on the)", re.I)
BAD_BEFORE = re.compile(r"(on \w+ for|been on|taking \w+ for|took \w+ for|for the (past|last))\s*$|\d[.,]$", re.I)


def writer_table(claims):
    """writer -> {path, credits:set, raw:(months, text, claim_start, claim_end, span_start), filtered: months or None}"""
    cred_rx = [(k, re.compile(p, re.I)) for k, _, p in ALL_CREDITS]
    path_rx = [(k, re.compile(p, re.I)) for k, _, p in PATHS]
    tab = {}
    for a, L in claims.items():
        win = " ".join(r[4][max(0, m.start() - 500): m.end() + 500] for r, m in L)
        full = " ".join(r[4] for r, m in L)
        row = {"path": next((k for k, R in path_rx if R.search(full)), "unclassified"),
               "credits": {k for k, R in cred_rx if R.search(win)}, "raw": None, "filtered": None}
        for r, m in L:
            t = r[4]
            s = t.rfind(".", 0, m.start())
            s = 0 if s < 0 else s
            e = t.find(".", m.end())
            e = len(t) if e < 0 else e
            lo = max(0, s - 200)
            w = t[lo: min(len(t), e + 200)]
            for dm in DUR.finditer(w):
                mo = months(dm)
                if row["raw"] is None or mo > row["raw"][0]:
                    row["raw"] = (mo, t, m.start(), m.end(), lo + dm.start())
                if BAD_AFTER.search(w[dm.end(): dm.end() + 20]) or BAD_BEFORE.search(w[max(0, dm.start() - 30): dm.start()]):
                    continue
                if row["filtered"] is None or mo > row["filtered"]:
                    row["filtered"] = mo
        tab[a] = row
    return tab


def dur_label_order(tab):
    """Hand-label order: random.Random(486).sample of 150 writers who gave a time (writers sorted by key), then every
    other one-dose writer who gave a time, sorted by key."""
    ws = sorted(a for a, row in tab.items() if row["raw"] is not None)
    pick = random.Random(486).sample(ws, 150)
    rest = sorted(a for a in ws if tab[a]["path"] == "one-dose" and a not in set(pick))
    return pick, rest


def parse_dur_label(lab):
    """'N' not a real recovery; 'R<m>' full or near, 'P<m>' partial, 'C<m>' got out then it came back (m = months until out,
    '?' if not given); after '|': '1' a single ER or anti-nausea dose, 'b' out within days after Benadryl or Cogentin."""
    head, _, flags = lab.partition("|")
    kind = head[0]
    m = None if kind == "N" or head[1:] in ("", "?") else float(head[1:])
    return kind, m, flags


# A single ER or anti-nausea dose, then Benadryl or Cogentin, then out within days: candidate texts for the hand count.
ER_SD = re.compile(r"compazine|prochlorperazine|reglan|metoclopramide|maxolon|droperidol|inapsine|phenergan|promethazine|haldol|haloperidol"
                   r"|zofran|ondansetron|\ber\b|emergency room|\biv\b|injection|\bshot\b|one dose|single dose|one pill|a dose", re.I)
ER_AC = re.compile(r"benadryl|diphenhydramine|cogentin|benztropine", re.I)
ER_FAST = re.compile(r"minutes|an hour|hours|a day|(\d|two|three|four|five|few|couple( of)?) days|next (day|morning)|overnight|within|instantly"
                     r"|immediately|seconds|right away|quickly|almost immediately", re.I)
ER_RELIEF = re.compile(r"went away|stopped|gone|resolved|helped|worked|relief|flipped|calmed|better|wore off|subsided|disappeared|fixed"
                       r"|took it away|normal", re.I)


def er_candidates(recs):
    by = {}
    for r in recs:
        t = r[4]
        if ER_AC.search(t) and ER_SD.search(t) and ER_FAST.search(t) and ER_RELIEF.search(t) and FP.search(norm(t)):
            by.setdefault(r[2], t)
    return [(a, by[a]) for a in sorted(by)]


# ---------------------------------------------------------------- hand labels (recorded by hand, not computed)
# HAND_THEMES[key] = {"loose": "1011...", "strict": "..."}: 1 = the sampled text fits the label, 0 = it does not, in the order
# theme_sample() draws them. Loose "fits" = it is about the theme at all; strict "fits" = the writer says it of themselves.
HAND_THEMES = {
    "cold_turkey": {"loose": "1111111111", "strict": "111111011101"},
    "raised": {"loose": "1100110111", "strict": "101110111101"},
    "dismissed": {"loose": "1110110001", "strict": "101110011101"},
    "benzo_trap": {"loose": "1110111101", "strict": "111101110111"},
    "suicidal_pull": {"loose": "1111111111", "strict": "101101111111"},
    "will_it_end": {"loose": "1010101011", "strict": "111110011100"},
    "er_fear": {"loose": "1110111101", "strict": "011111111111"},
    "pacing": {"loose": "1111111111", "strict": "111111011111"},
    "torture": {"loose": "1111101111", "strict": "111111101101"},
    "terror_waking": {"loose": "1011100111", "strict": "011111111111"},
    "waves": {"loose": "1111111111", "strict": "101111111011"},
    "sensitive_after": {"loose": "1111111111", "strict": "011101111001"},
    "trigger": {"loose": "1111111111", "strict": "111110111101"},
    "came_back": {"loose": "1011110011", "strict": "100110101110"},
    "lives_lost": {"loose": "1111110111", "strict": "010111111111"},
    "withdrawal": {"loose": "1111111111", "strict": "010100010101"},
    "never_warned": {"loose": "1111001001", "strict": "100110101101"},
}
# HAND_DUR: one label per writer in dur_label_order() order (see parse_dur_label).
HAND_DUR = [
    "R0.1|1b", "R?", "P18", "C36", "C12", "R24", "P24", "R6", "N", "R0.7",
    "C?", "N", "C1", "C?", "P18", "N", "R?", "R24", "R0.7", "N",
    "R?", "N", "N", "N", "N", "N", "R0.2", "R6", "P?", "R1.6",
    "C0.2", "N", "R?", "R3.5", "N", "N", "R0.7", "R0.1", "P?", "N",
    "R?", "R0.2", "C?", "N", "P?", "P?", "C?", "C?", "P84", "R?",
    "R3", "R0.4", "R1", "P12", "C?", "P?", "R1", "R0.5", "N", "R12",
    "R14", "R18", "N", "N", "C?", "N", "C?", "R0.5", "P15", "C?",
    "C?", "R6", "C?", "N", "R?|1", "N", "R?", "R5", "R3", "P?|1",
    "N", "R2", "N", "R3", "R12", "N", "C?", "N", "R?", "R?",
    "P144", "R?", "P156", "R0.7", "R60", "R12", "R2", "R1.2", "C1.5", "R2.5",
    "C0.1", "C5", "N", "R0.2", "R?", "R0.2", "R?", "R18", "R1", "C?",
    "P4", "N", "R?", "C6", "R12", "N", "P?", "R6", "R?", "R0.7|1",
    "N", "R?", "C30", "R30", "C0.5|1", "R48", "P0.1|1", "R12", "P42", "N|1",
    "R0.7", "R12", "P6", "R0.2|1", "C?", "C?", "C0.1|1", "C0.1|1", "R?", "N",
    "R6", "R6", "R3", "N", "R2.5", "N", "R0.3", "R9", "R?", "R1.5",
    "P24", "R?", "C?", "C0.01|1", "N", "N", "C?", "N", "C?", "C?",
    "R2.5", "C10", "C?", "R6", "C5", "R?|1", "R?", "R6", "C?", "R?",
    "R?", "R?", "R0.1|1", "N", "N", "R48", "C?|1", "R3", "R?", "N",
    "N", "N", "R?", "C?", "N|1", "C0.3", "N", "R1", "C0.2|1", "P0.5",
    "R?", "R?", "N", "R0.1", "R0.1|1b", "R?|1", "R0.1|1", "C3", "C0.03|1", "N",
    "R0.3|1", "N|1", "N|1", "R0.3", "P?|1", "P0.4|1",
]
# HAND_ER: one character per er_candidates() text: 1 = a single ER/anti-nausea/antipsychotic dose, Benadryl or Cogentin, and
# out within days, all in the writer's own account (themselves or their child or partner); 0 = not.
HAND_ER = "00000010000000010000000000000000000000000001000000000000010000000000100100000000000000000000000000000000000000000000100000000"


def write_samples(recs, path):
    """Print every hand-check sample to <path> (text, for checking by hand; never part of the JSON)."""
    claims = recovery(recs)[0]
    tab = writer_table(claims)
    with open(path, "w", encoding="utf-8") as f:
        for key in SITE_THEMES:
            for strict in (False, True):
                by = theme_hits(recs, key, strict)
                f.write(f"\n#### {key} {'STRICT' if strict else 'LOOSE'} writers={len(by)}\n")
                for i, x in enumerate(theme_sample(by, key, strict)):
                    f.write(f"[{i}] {x}\n")
        pick, rest = dur_label_order(tab)
        f.write("\n#### DURATIONS\n")
        for i, a in enumerate(pick + rest):
            row = tab[a]
            mo, t, cs, ce, ss = row["raw"]
            lo, hi = max(0, cs - 260), ce + 260
            w = t[lo:hi]
            extra = "" if lo <= ss < hi else " ...SPAN: " + t[max(0, ss - 90): ss + 60]
            f.write(f"\n[D{i}] {'R150' if i < len(pick) else 'OD'} path={row['path']} raw={mo:.1f} filt={row['filtered']}\n"
                    f"{re.sub(chr(92) + 's+', ' ', w + extra)}\n")
        f.write("\n#### ER CANDIDATES\n")
        for i, (_, t) in enumerate(er_candidates(recs)):
            m = ER_AC.search(t)
            f.write(f"\n[E{i}] {re.sub(chr(92) + 's+', ' ', t[max(0, m.start() - 300): m.end() + 250])}\n")


def dist(L):
    c = collections.Counter(bucket(d) for d in L)
    return [{"bucket": lab, "n": c[b]} for b, lab in zip(BUCKETS, BUCKET_LABELS)]


def med(L):
    return round(statistics.median(L), 1) if L else None


def wilson_low(k, n, z=1.96):
    """Lower end of the 95% Wilson interval for k of n."""
    if n == 0:
        return 0.0
    p = k / n
    centre = p + z * z / (2 * n)
    spread = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return (centre - spread) / (1 + z * z / n)


METHOD_CHECKED = (
    "loose = writers with any text matching the theme's patterns (themes, same number). strict = writers with a text matching "
    "the strict pattern in a sentence with I/me/my, not ending in '?', and not preceded within 35 characters by the listed "
    "negating, hypothetical or other-person words. Hand check: for theme i in SITE_THEMES order, random.Random(7100 + i) draws "
    "10 loose writers and random.Random(7200 + i) draws 12 strict writers (writers sorted by key), then one matching text per "
    "writer with the same generator; run 'py -I corpus_counts.py <raw> --samples <file>' to see them. loose_true counts texts "
    "about the theme at all; true counts texts where the writer says it of themselves. loose_about = loose x loose_true / "
    "loose_checked. floor = strict x true / checked: a floor, because the strict pattern misses many ways of saying it. "
    "floor_95 = strict x the lower end of the 95% Wilson interval for true of checked: the number to print when it must "
    "survive any re-check. Labels in HAND_THEMES. Misses seen in the checks: cold_turkey strict caught 'CT' meaning a scan; "
    "raised strict caught 'just adding to this'; sensitive_after strict caught 'a year out from my reaction'; withdrawal "
    "strict is only 5 of 12 own withdrawal; came_back and never_warned strict are 7 of 12.")
METHOD_DUR = (
    "Hand labels: random.Random(486).sample of 150 of the writers whose recovery claims gave a time (writers sorted by key), "
    "plus every other one-dose-path writer who gave a time; each writer's claim text read by hand. Label: N = not a real "
    "recovery (a question, someone else's story at second hand, not better yet, or not akathisia); R = full or near "
    "recovery; P = partly better; C = got out, then it came back; with the months until out where the post says it. "
    "duration_hand covers the random 150 only, by start path (the path classifier). one_dose_hand covers every labelled "
    "writer: single_dose_any_path = a single ER or anti-nausea dose (or one short ER course) by the writer's own account. "
    "'show' is false when fewer than 20 gave a length. Lengths are months until out; for C, until the first time out. "
    "Labels in HAND_DUR.")
METHOD_ER = (
    "Writers who said, of themselves or a child or partner, that a single ER or anti-nausea dose caused it, that Benadryl "
    "or Cogentin was then given, and that it was gone within days. Candidates: every writer with a text naming Benadryl, "
    "diphenhydramine, Cogentin or benztropine, an ER or single-dose word, a time of minutes to days, a relief word and "
    "I/me/my (er_candidates); each read by hand (HAND_ER), plus the 'b' flags in HAND_DUR. A floor: many such stories are "
    "told without those words.")


# ---------------------------------------------------------------- main
def main():
    if len(sys.argv) == 4 and sys.argv[2] == "--samples":
        write_samples(load(sys.argv[1]), sys.argv[3])
        return
    if len(sys.argv) != 3:
        sys.exit("usage: py -I corpus_counts.py <raw dir> <out.json>  |  py -I corpus_counts.py <raw dir> --samples <file>")
    raw, out = sys.argv[1], sys.argv[2]
    recs = load(raw)
    writers = collections.defaultdict(set)
    texts = collections.Counter()
    months_seen = collections.defaultdict(list)
    for r in recs:
        writers[r[0]].add(r[2])
        texts[(r[0], r[1])] += 1
        mo = month(r[3])
        if mo:
            months_seen[r[0]].append(mo)

    counted = {}
    theme_method = {}
    for spec in THEMES:
        tid, label, pats = spec[0], spec[1], spec[2]
        req = spec[3] if len(spec) > 3 else None
        counted[tid] = count_theme(recs, pats, req)
        theme_method[tid] = {"label": label, "patterns": pats, **({"text_must_also_match": req} if req else {}),
                             "facebook": counted[tid]["facebook"], "reddit": counted[tid]["reddit"]}
    rp = relative_post_writers(recs)

    claims, cred, path_n, onset_n, durs_path, durs_onset, returned, residue, pool = recovery(recs)
    n = len(claims)
    hc = HAND_CHECK
    all_d = [d for L in durs_path.values() for d in L]
    by_start = {}
    for k, label, _ in PATHS:
        L = durs_path.get(k, [])
        by_start[k] = {"n": path_n[k], "gave_a_time": len(L), "median_months": med(L), "buckets": dist(L)}
    Lu = durs_path.get("unclassified", [])
    by_start_unclassified = {"n": path_n["unclassified"], "gave_a_time": len(Lu), "median_months": med(Lu), "buckets": dist(Lu)}

    # ---- strict own-story counts with hand checks
    themes_checked = {}
    for key in SITE_THEMES:
        loose_by = theme_hits(recs, key, False)
        strict_by = theme_hits(recs, key, True)
        hl = HAND_THEMES[key]
        lt, st, ln, sn = hl["loose"].count("1"), hl["strict"].count("1"), len(hl["loose"]), len(hl["strict"])
        themes_checked[key] = {
            "loose": len(loose_by), "loose_label": LOOSE_LABELS[key], "loose_checked": ln, "loose_true": lt,
            "loose_about": round(len(loose_by) * lt / ln),
            "strict": len(strict_by), "strict_label": STRICT[key][0], "checked": sn, "true": st,
            "floor": int(len(strict_by) * st / sn), "floor_95": int(len(strict_by) * wilson_low(st, sn)), "is_floor": True,
        }

    # ---- per-writer recovery table: credits by path, filtered times, hand-labelled times
    tab = writer_table(claims)
    paths4 = ("one-dose", "on-it", "stopping", "unclassified")
    ckeys = [k for k, _, _ in ALL_CREDITS]
    clabels = {k: lab for k, lab, _ in ALL_CREDITS}

    def named(ws):
        c = collections.Counter(k for a in ws for k in tab[a]["credits"])
        return [{"key": k, "what": clabels[k], "writers": c[k]} for k in ckeys]

    credited_by_path = {}
    for k in paths4:
        ws = [a for a in tab if tab[a]["path"] == k]
        off = {a for a in ws if "off_and_wait" in tab[a]["credits"]}
        back = {a for a in ws if "back_on_switch_or_lower" in tab[a]["credits"]}
        credited_by_path[k] = {"n": len(ws), "named": named(ws), "off_and_wait_only": len(off - back),
                               "back_on_switch_or_lower_only": len(back - off), "both": len(off & back),
                               "neither": len(ws) - len(off | back)}
    extra_all = collections.Counter(k for row in tab.values() for k in row["credits"])

    allf = [row["filtered"] for row in tab.values() if row["filtered"] is not None]
    duration_filtered = {"gave_a_time": len(allf), "median_months": med(allf), "buckets": dist(allf), "by_start": {}}
    for k in paths4:
        L = [row["filtered"] for row in tab.values() if row["path"] == k and row["filtered"] is not None]
        duration_filtered["by_start"][k] = {"gave_a_time": len(L), "median_months": med(L), "buckets": dist(L)}

    pick, rest = dur_label_order(tab)
    order = pick + rest
    if len(HAND_DUR) != len(order):
        sys.exit("HAND_DUR does not match the sample: re-run --samples and re-label")
    lab = {a: parse_dur_label(x) for a, x in zip(order, HAND_DUR)}

    def hand_block(ws):
        kinds = collections.Counter(lab[a][0] for a in ws)
        L = [lab[a][1] for a in ws if lab[a][0] != "N" and lab[a][1] is not None]
        return {"labelled": len(ws), "not_a_real_recovery": kinds["N"], "full_or_near": kinds["R"], "partial": kinds["P"],
                "got_out_then_it_came_back": kinds["C"], "length_given": len(L),
                "length_not_given": len(ws) - kinds["N"] - len(L), "median_months": med(L), "buckets": dist(L),
                "show": len(L) >= 20}

    duration_hand = hand_block(pick)
    duration_hand["by_start"] = {k: hand_block([a for a in pick if tab[a]["path"] == k]) for k in paths4}
    od_all = [a for a in order if tab[a]["path"] == "one-dose"]
    single = [a for a in order if "1" in lab[a][2]]
    got = [a for a in single if lab[a][0] != "N" and lab[a][1] is not None]
    one_dose_hand = {
        "one_dose_path": hand_block(od_all),
        "one_dose_path_that_was_a_single_dose": sum(1 for a in od_all if "1" in lab[a][2]),
        "single_dose_any_path": hand_block(single),
        "single_dose_out_within_a_week": sum(1 for a in got if lab[a][1] <= 0.25),
        "single_dose_out_within_a_month": sum(1 for a in got if lab[a][1] < 1),
        "single_dose_still_in_it_or_not_a_recovery": sum(1 for a in single if lab[a][0] == "N"),
    }
    long_hand = [a for a in order if lab[a][0] != "N" and lab[a][1] is not None and lab[a][1] > 24]
    long_filt = [a for a in tab if tab[a]["filtered"] is not None and tab[a]["filtered"] > 24]
    years_in = {"source": "hand" if len(long_hand) >= 20 else "filtered",
                "hand": {"n": len(long_hand), "named": named(long_hand)},
                "filtered": {"n": len(long_filt), "named": named(long_filt)}}
    cands = er_candidates(recs)
    if len(HAND_ER) != len(cands):
        sys.exit("HAND_ER does not match the candidates: re-run --samples and re-label")
    er_ws = {a for (a, _), x in zip(cands, HAND_ER) if x == "1"} | {a for a in order if "b" in lab[a][2]}

    result = {
        "writers_total": len(writers["fb"]) + len(writers["rd"]),
        "facebook_writers": len(writers["fb"]),
        "reddit_writers": len(writers["rd"]),
        "themes": {key: counted[tid]["writers"] for key, tid in FLAT},
        "themes_checked": themes_checked,
        "recovery": {
            "claims": n,
            "real_low": round(n * hc["full_or_near_recovery"] / hc["sample_size"]),
            "real_high": round(n * (hc["full_or_near_recovery"] + hc["partial_recovery_with_residue"]) / hc["sample_size"]),
            "credited": [{"what": label, "writers": cred[k]} for k, label, _ in CREDITS],
            "duration": dist(all_d),
            "duration_gave_a_time": len(all_d),
            "duration_median_months": med(all_d),
            "by_start": by_start,
            "by_start_unclassified": by_start_unclassified,
            "by_drug_group": {k: {"label": label, "n": onset_n[k], "gave_a_time": len(durs_onset.get(k, [])),
                                  "median_months": med(durs_onset.get(k, [])), "buckets": dist(durs_onset.get(k, []))}
                              for k, label, _ in ONSET + [("other_or_unclear", "Other or not named", "")]},
            "came_back_near_claim": returned,
            "residue_near_claim": residue,
            "credited_extra": [{"key": k, "what": lab_, "writers": extra_all[k]} for k, lab_, _ in EXTRA_CREDITS],
            "credited_by_path": credited_by_path,
            "duration_filtered": duration_filtered,
            "duration_hand": duration_hand,
            "one_dose_hand": one_dose_hand,
            "years_in": years_in,
            "er_single_dose_then_benadryl_or_cogentin_out_within_days": {"writers": len(er_ws), "is_floor": True},
        },
        "texts": {
            "facebook_posts": texts[("fb", "post")], "facebook_comments": texts[("fb", "comment")],
            "reddit_posts": texts[("rd", "post")], "reddit_comments": texts[("rd", "comment")],
        },
        "date_range": {s: {"from": min(v), "to": max(v)} for s, v in
                       (("facebook", months_seen["fb"]), ("reddit", months_seen["rd"])) if v},
        "extra_counts": {
            "akathisia_named": counted["akathisia_named"]["writers"],
            "family_doesnt_believe": counted["T13b_family_doesnt_believe"]["writers"],
            "relative_posts_third_person": rp["writers"],
        },
        "method": {
            "generated": datetime.date.today().isoformat(),
            "about": "Facebook akathisia support group and r/Akathisia. A writer is one author key (Facebook author id, Reddit "
                     "username); Reddit '[deleted]' and 'AutoModerator' left out; exact repeats (same writer, same first 300 "
                     "characters) dropped. A theme count is the number of distinct writers with at least one post or comment "
                     "matching any of its patterns (case-insensitive; curly apostrophes read as straight ones). These loose "
                     "counts are 'wrote about' counts: see themes_checked for how many were about the writer themselves. Counts, "
                     "labels and patterns only.",
            "theme_keys": {key: tid for key, tid in FLAT},
            "themes": theme_method,
            "notes": {
                "terror_waking": "Counts terror, dread or doom anywhere; waking was not counted separately.",
                "relatives": "Writers naming a relative who has it. A stricter post-level method (third-person posts) gives "
                             "extra_counts.relative_posts_third_person.",
                "came_back": "Says akathisia came back, anywhere in the corpus. recovery.came_back_near_claim counts returns or "
                             "waves within 500 characters of a recovery claim.",
            },
            "recovery_claims": "A post or comment of 60+ characters with a first-person recovery statement (healed, recovered, "
                               "cured, symptom-free, back to normal; akathisia gone, resolved or went away; success or recovery "
                               "story), not preceded within 45 characters by a negation, hope, question or hypothetical, not "
                               "ending in a question mark, and mentioning akathisia, restlessness, pacing or 'it'.",
            "recovery_patterns": {"claim": CLAIM.pattern, "excluded_if_preceded_by": NEG.pattern,
                                  "came_back_near_claim": RETURN.pattern, "residue_near_claim": RESIDUE.pattern},
            "hand_check": {
                "how": "60 claimants drawn at random (Python random.seed(77), random.sample over the claimants with at least one "
                       "text of 300+ characters, in corpus order); each one's longest text read in full and labelled by hand. "
                       "real_low = full or near recovery share x claims; real_high adds partial recoveries with real residue.",
                "sample_pool": len(pool),
                "labels": hc,
                "interval_note": "27 of 60 has a 95% interval of about 33-57%.",
            },
            "credited": "A writer counts once per item named within 500 characters of any of their claims. A mention is not "
                        "always credit: benzodiazepines are often the cause rather than the cure.",
            "credited_patterns": {label: p for k, label, p in CREDITS},
            "duration": "Longest time span (days, weeks, months, years) within the claim sentence +-200 characters; one per "
                        "writer who gave one. Bucket edges in months: under 1 | 1-3 | >3-6 | >6-12 | >12-24 | >24-60 | over 60. "
                        "Unchecked: in the hand-labelled random 150, this raw span fell in the hand length's bucket for 54 of 78 "
                        "and was longer for 20 (it often catches time on the drug or time since). Show duration_hand instead.",
            "by_start": "First match, in this order, over all the writer's claim texts: one-dose (ER or anti-nausea words), "
                        "stopping (withdrawal words, benzo or gabapentinoid names), on-it (antipsychotic, SSRI/SNRI or bupropion "
                        "names, a raised dose, side effect). A taper or switch that cured an on-the-drug case is not read as "
                        "stopping. Writers matching none are in by_start_unclassified. Loose: of the 86 one-dose-path writers labelled "
                        "by hand, 24 had a single dose; the rest had short courses, injections or other drugs.",
            "by_start_patterns": {k: p for k, _, p in PATHS},
            "by_drug_group_patterns": {k: p for k, _, p in ONSET},
            "relative_posts_third_person": "Post names a relative and akathisia; 4+ third-person pronouns and at least 0.6 as "
                                           "many as first-person ones; no 'my akathisia' or 'I have akathisia'.",
            "themes_checked": METHOD_CHECKED,
            "themes_checked_strict_patterns": {k: {"label": v[0], "pattern": v[1] or "(the loose patterns)", "first_person_sentence": v[2],
                                                   "not_a_question": v[3], "not_preceded_by": v[4], "text_must_also_match": v[5]}
                                               for k, v in STRICT.items()},
            "credited_extra_patterns": {k: p_ for k, _, p_ in EXTRA_CREDITS},
            "credited_by_path": "The credit items (CREDITS + EXTRA_CREDITS) named within 500 characters of a writer's recovery claims, "
                                "split by the start path. off_and_wait and back_on_switch_or_lower overlap; the *_only, both and "
                                "neither counts split them. Naming is not always credit.",
            "duration_filtered": "As recovery.duration, but a time span is skipped when followed by 'ago', 'out', 'later', 'since', "
                                 "'free', 'clean', 'off', 'on it' or 'of being/taking', or preceded by 'on X for', 'been on', "
                                 "'taking X for', 'took X for' or 'for the past/last', or when it is the tail of '2,5' style "
                                 "numbers. A fallback until everything is hand-labelled: 12 of 20 checked were the real length; in the random 150, 58 of the 74 "
                                 "with a filtered value were in the hand length's bucket.",
            "duration_hand": METHOD_DUR,
            "years_in": "Writers whose length until out was over 24 months, and the credit items they named. 'hand' uses the "
                        "hand labels (random 150 + one-dose writers); 'filtered' uses duration_filtered. 'source' names the "
                        "one to show: hand when it has 20 or more writers.",
            "er_single_dose": METHOD_ER,
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("wrote", out, "writers", result["writers_total"], "claims", n)


if __name__ == "__main__":
    main()
