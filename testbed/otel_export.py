"""Reference exporter: a testbed trace as OTLP/JSON spans under the PAS telemetry schema (paper Section on the schema).

GenAI names follow the OpenTelemetry semantic conventions (Development status); pas.* names are the paper's proposal.
check() applies two of the schema's rules: every span carries a PAS layer (attribution) and every span that depended
on the outside world carries a replay reference (replay). In the testbed the reference is (seed, task, step), which
re-executes the step exactly; a production exporter would store the recorded response instead.

    python otel_export.py      writes results/exemplar_trace.otlp.json and runs the self-check
"""
import json, os
import numpy as np
import pas_sim as P

OUT = os.path.join(os.path.dirname(__file__), "results")
CLIENT, INTERNAL = 3, 1   # OTLP SpanKind
# testbed event kind -> (gen_ai.operation.name, span name, span kind, PAS layer)
OPS = {"llm": ("chat", "chat {model}", CLIENT, "planning"),
       "read": ("retrieval", "retrieval knowledge-store", CLIENT, "knowledge"),
       "write": ("execute_tool", "execute_tool issue_refund", INTERNAL, "tools")}
WORLD = ("llm", "read", "write")


def attr(k, v):
    t = "intValue" if isinstance(v, int) and not isinstance(v, bool) else "doubleValue" if isinstance(v, float) else "stringValue"
    return {"key": k, "value": {t: v if t != "stringValue" else str(v)}}


def export(trace, seed, task="t0"):
    tid, ns = f"{seed:032x}", lambda s: int(s * 1e9)
    root = dict(traceId=tid, spanId=f"{1:016x}", name="invoke_agent support-agent", kind=CLIENT, startTimeUnixNano=0,
                attributes=[attr("gen_ai.operation.name", "invoke_agent"), attr("gen_ai.agent.name", "support-agent"),
                            attr("pas.task.id", task), attr("pas.trial.index", 0), attr("pas.layer", "interaction")], events=[])
    spans, t, last = [root], 0.0, None
    for i, e in enumerate(trace):
        if e["kind"] in WORLD:
            op, name, kind, layer = OPS[e["kind"]]
            a = [attr("gen_ai.operation.name", op), attr("pas.layer", layer), attr("pas.retry.attempt", e["attempt"]),
                 attr("pas.replay.snapshot_uri", f"testbed://seed/{seed}/{task}/{i}"), attr("pas.replay.mode", "re-executed")]
            if e["kind"] == "llm":
                a += [attr("gen_ai.provider.name", e["provider"]), attr("gen_ai.request.model", e["model"]),
                      attr("pas.cost.usd", float(P.MODELS[e["model"]]["cost"]) if not e["fault"] or e["fault"] not in ("timeout", "rate_limit", "reset") else 0.0)]
                if e["provider"] == "B":
                    a += [attr("pas.fallback.from", "A"), attr("pas.fallback.to", "B")]
            if e["kind"] == "read":
                a.append(attr("gen_ai.data_source.id", "knowledge-store"))
            if e["kind"] == "write":
                a += [attr("gen_ai.tool.name", "issue_refund"), attr("pas.effect.class", "irreversible")]
            if e["fault"]:
                a += [attr("error.type", e["fault"]), attr("pas.fault.type", e["fault"])]
            last = dict(traceId=tid, spanId=f"{i + 2:016x}", parentSpanId=root["spanId"], name=name.format(model=e["model"]),
                        kind=kind, startTimeUnixNano=ns(t), endTimeUnixNano=ns(t + e["dur"]), attributes=a, events=[],
                        status={"code": 2 if e["fault"] else 1})
            spans.append(last)
        elif e["kind"] == "governance":   # a policy decision is a span event on the task span
            root["events"].append(dict(name="pas.governance.decision", timeUnixNano=ns(t),
                                       attributes=[attr("pas.governance.stage", e["stage"]), attr("pas.governance.decision", e["decision"]),
                                                   attr("pas.policy.id", "refund-approval"), attr("pas.policy.version", "1")]))
        elif e["kind"] == "txn" and last is not None:
            last["attributes"] += [attr("pas.txn.id", f"{task}-txn"), attr("pas.txn.outcome", e["outcome"])]
        t += e["dur"]
    root["endTimeUnixNano"] = ns(t)
    return {"resourceSpans": [{"resource": {"attributes": [attr("service.name", "pas-testbed")]},
                               "scopeSpans": [{"scope": {"name": "pas_sim"}, "spans": spans}]}]}


SCHEMA = json.load(open(os.path.join(os.path.dirname(__file__), "pas_schema.json"), encoding="utf-8"))
TYPES = {"string": "stringValue", "int": "intValue", "double": "doubleValue", "bool": "boolValue"}


def typed(a, where, bad):
    """pas.* attributes must be declared in pas_schema.json, with the declared type and, if listed, an allowed value."""
    spec = SCHEMA["attributes"].get(a["key"])
    if spec is None:
        if a["key"].startswith("pas."):
            bad.append(f"{where}: undeclared attribute {a['key']}")
        return
    kind, val = next(iter(a["value"].items()))
    if kind != TYPES[spec["type"]]:
        bad.append(f"{where}: {a['key']} should be {spec['type']}")
    elif "values" in spec and val not in spec["values"]:
        bad.append(f"{where}: {a['key']}={val} not in {spec['values']}")


def check(otlp):
    bad = []
    for s in otlp["resourceSpans"][0]["scopeSpans"][0]["spans"]:
        keys = {a["key"] for a in s["attributes"]}
        for a in s["attributes"]:
            typed(a, s["name"], bad)
        for e in s["events"]:
            spec = SCHEMA["events"].get(e["name"])
            have = {a["key"] for a in e["attributes"]}
            if spec is None or not set(spec["required"]) <= have:
                bad.append(f"{s['name']}: event {e['name']} undeclared or missing {sorted(set(spec['required']) - have) if spec else ''}")
            for a in e["attributes"]:
                typed(a, e["name"], bad)
        if "pas.layer" not in keys:
            bad.append(f"{s['name']}: no pas.layer (attribution)")
        op = next((a["value"]["stringValue"] for a in s["attributes"] if a["key"] == "gen_ai.operation.name"), None)
        if op in ("chat", "retrieval", "execute_tool") and "pas.replay.snapshot_uri" not in keys:
            bad.append(f"{s['name']}: no replay reference")
    return bad


def exemplar():
    """The traced task of the span-tree figure (figs_results.fig14): a storm-time task with a fault, a fallback and a txn."""
    cfg = dict(route={"easy": "C", "medium": "S", "hard": "S"}, retries=3, fallback=True, gate=True)
    for seed in range(1, 5000):
        rng = np.random.default_rng(seed)
        w = P.World(0.05, "storm_A"); w.t = 1000
        tel = P.Telemetry(); tel.trace = []
        r = P.run_task(rng, w, tel, "medium", cfg, False)
        kinds = [e["kind"] for e in tel.trace]
        if (r["ok"] and any(e["kind"] == "llm" and e["fault"] for e in tel.trace) and "txn" in kinds
                and any(e["kind"] == "llm" and e["provider"] == "B" for e in tel.trace) and len(tel.trace) <= 16):
            return seed, tel.trace


if __name__ == "__main__":
    seed, trace = exemplar()
    otlp = export(trace, seed)
    assert check(otlp) == [], check(otlp)
    broken = json.loads(json.dumps(otlp))
    broken["resourceSpans"][0]["scopeSpans"][0]["spans"][1]["attributes"] = [
        a for a in broken["resourceSpans"][0]["scopeSpans"][0]["spans"][1]["attributes"] if a["key"] != "pas.layer"]
    assert len(check(broken)) == 1                      # the check catches a span without its layer
    broken["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["events"][0]["attributes"][1]["value"]["stringValue"] = "maybe"
    assert any("not in" in b for b in check(broken))    # and a governance decision outside the allowed values
    json.dump(otlp, open(os.path.join(OUT, "exemplar_trace.otlp.json"), "w"), indent=1)
    n = len(otlp["resourceSpans"][0]["scopeSpans"][0]["spans"])
    print(f"seed {seed}: {n} spans written to results/exemplar_trace.otlp.json; checks pass")
