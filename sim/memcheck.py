"""Executable form of the memory correctness invariants (paper: memory layer, 'A formal statement').

A log is a list of events in time order, the kind of record the memory spans of the schema carry:
  ("write",   t, rec)          rec: id, e, a, v, trust, valid_from, ttl, derived_from (ids)
  ("correct", t, e, a, v)      an acknowledged user correction of (e, a); it also closes the interval of NOT(e, a, v)
  ("absent",  t, e, a, v)      a verified absence NOT(e, a, v), valid from t until a correction asserts v again
  ("erase",   t, rec_id)       an erasure request
  ("read",    t, e, a, values, verified)   what a read returned, and whether stale records were re-verified
check(log, multi) replays the log and returns the invariants it violates; multi names the multi-valued attributes
(languages, allergies, accounts), which hold a set of values and are exempt from single-value uniqueness. ponytail: a single-store, in-memory replay; a
production checker would run the same rules over exported spans.

    python memcheck.py      runs the worked example of the paper (user 42) and the violations it must catch
"""


def check(log, multi=()):
    recs, corrected, absent, erased, bad = {}, {}, set(), set(), []
    for ev in log:
        kind, t = ev[0], ev[1]
        if kind == "write":
            r = dict(ev[2], t_w=t, state="active")
            for o in recs.values():   # trust monotonicity: a weaker source never supersedes a stronger active record
                if o["state"] == "active" and (o["e"], o["a"]) == (r["e"], r["a"]) and o["v"] != r["v"] and r["a"] not in multi:
                    if r["trust"] < o["trust"]:
                        bad.append((t, "trust monotonicity", r["id"]))
                    else:
                        o["state"] = "superseded"
            recs[r["id"]] = r
        elif kind == "correct":
            _, _, e, a, v = ev
            corrected[(e, a)] = (t, v)
            absent.discard((e, a, v))   # a later assertion supersedes the negative record (the user opted back in)
        elif kind == "absent":
            absent.add(ev[2:5])
        elif kind == "erase":
            gone, todo = set(), [ev[2]]
            while todo:               # erasure closure: everything derived from an erased record goes too
                i = todo.pop()
                gone.add(i)
                todo += [k for k, r in recs.items() if i in r.get("derived_from", ()) and k not in gone]
            erased |= gone
            for i in gone:
                recs[i]["state"] = "erased"
        elif kind == "read":
            _, _, e, a, values, verified = ev
            live = {r["v"] for r in recs.values() if r["state"] == "active" and (r["e"], r["a"]) == (e, a)}
            if len(set(values)) > 1 if a not in multi else len(set(values)) < len(values):
                bad.append((t, "uniqueness", (e, a)))
            if (e, a) in corrected and any(v != corrected[(e, a)][1] for v in values):
                bad.append((t, "read-your-corrections", (e, a)))
            if any((e, a, v) in absent for v in values):
                bad.append((t, "negative precedence", (e, a)))
            if any(r["state"] == "erased" and (r["e"], r["a"]) == (e, a) and r["v"] in values and r["v"] not in live
                   for r in recs.values()):
                bad.append((t, "erasure closure", (e, a)))
            stale = [r for r in recs.values() if r["state"] == "active" and (r["e"], r["a"]) == (e, a)
                     and r["v"] in values and t - r["t_w"] > r["ttl"]]
            if stale and not verified:
                bad.append((t, "bounded staleness", (e, a)))
    return bad


def example(fixed=True):
    """User 42 asked in March for email notifications and in April said 'stop emailing me'."""
    w = lambda i, v, t, src=1, d=(): ("write", t, dict(id=i, e="user42", a="channel", v=v, trust=src, valid_from=t, ttl=90, derived_from=d))
    log = [w("m1", "email", 60),                                    # March ticket
           w("s1", "email", 75, d=("m1",)),                         # a summary written from the ticket
           ("correct", 100, "user42", "channel", "none"),
           ("absent", 100, "user42", "channel", "email"),
           w("m2", "none", 100, src=2)]                             # the correction, from the user directly
    if fixed:
        log += [("erase", 101, "s1"), ("read", 110, "user42", "channel", ["none"], False)]
    else:                                                           # a store that keeps the stale summary active
        log += [("read", 110, "user42", "channel", ["none", "email"], False)]
    return log


if __name__ == "__main__":
    assert check(example(True)) == []
    found = {name for _, name, _ in check(example(False))}
    assert {"uniqueness", "read-your-corrections", "negative precedence"} <= found, found
    weak = [("write", 1, dict(id="a", e="x", a="y", v=1, trust=2, valid_from=1, ttl=9)),
            ("write", 2, dict(id="b", e="x", a="y", v=2, trust=1, valid_from=2, ttl=9))]
    assert check(weak)[0][1] == "trust monotonicity"
    stale = [("write", 1, dict(id="a", e="x", a="y", v=1, trust=1, valid_from=1, ttl=5)), ("read", 20, "x", "y", [1], False)]
    assert check(stale)[0][1] == "bounded staleness"
    leak = [("write", 1, dict(id="m", e="x", a="y", v=1, trust=1, valid_from=1, ttl=9)),
            ("write", 2, dict(id="s", e="x", a="y2", v=7, trust=1, valid_from=2, ttl=9, derived_from=("m",))),
            ("erase", 3, "m"), ("read", 4, "x", "y2", [7], False)]   # the summary survived the erasure of its source
    assert check(leak)[0][1] == "erasure closure"
    langs = [("write", 1, dict(id="l1", e="x", a="language", v="en", trust=1, valid_from=1, ttl=99)),
             ("write", 2, dict(id="l2", e="x", a="language", v="ta", trust=1, valid_from=2, ttl=99))]
    assert check(langs + [("read", 3, "x", "language", ["en", "ta"], False)], multi={"language"}) == []   # a set, not a conflict
    assert check(langs + [("read", 3, "x", "language", ["en", "en"], False)], multi={"language"})[0][1] == "uniqueness"
    optin = example(True) + [("correct", 150, "user42", "channel", "email"),   # the user asks for email again
                             ("write", 150, dict(id="m3", e="user42", a="channel", v="email", trust=2, valid_from=150, ttl=90)),
                             ("read", 160, "user42", "channel", ["email"], False)]
    assert check(optin) == []                    # the negative record was superseded, so email is a correct read again
    print("memcheck: worked example passes; the violations it plants are all caught:", sorted(found))
