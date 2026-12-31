"""Build the demo page (docs/index.html) from the saved runs in results/.

    uv run report.py            # uses every results/*-final*.json
"""

import glob
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORLD_T = {k: v["title"] for k, v in json.loads((ROOT / "data" / "world.json").read_text())["issues"].items()}


def load(mode):
    return [json.load(open(f)) for f in sorted(glob.glob(str(ROOT / f"results/{mode}-final*.json")))]


def agg(rows):
    if not rows:
        return {}
    n = len(rows)
    return {
        "n": n,
        "tokens": round(st.mean(r["tokens"] for r in rows)),
        "llm_calls": round(st.mean(r["llm_calls"] for r in rows), 2),
        "diagnostics": round(st.mean(r["diagnostics"] for r in rows), 2),
        "seconds": round(st.mean(r["ms"] for r in rows) / 1000, 1),
        "first_contact": round(100 * sum(r["first_contact"] for r in rows) / n),
        "human": sum(r["escalated"] for r in rows),
        "ai_n": sum(not r["escalated"] for r in rows),
        "ai_fc": round(100 * sum(r["first_contact"] for r in rows if not r["escalated"]) / max(1, sum(not r["escalated"] for r in rows))),
    }


def slim(t):
    """What the trace explorer needs for one ticket."""
    return {"id": t["ticket"]["id"], "text": t["ticket"]["text"], "issue": t["ticket"]["issue"],
            "resolver": t["resolver"], "repeat": t["repeat"], "tokens": t["tokens"], "llm": t["llm_calls"],
            "diag": t["diagnostics"], "human": t["escalated"], "fc": t["first_contact"], "reopened": t["reopened"],
            "reused": t["reused"], "learned": t["learned"], "conv": t.get("conversation_id"),
            "result": {k: (t["result"] or {}).get(k) for k in ("code", "cause", "fix_steps", "confirm_with", "customer_reply", "by")},
            "steps": t["steps"]}


def main():
    runs = {"baseline": load("baseline"), "meko": load("meko")}
    assert runs["baseline"] and runs["meko"], "need final runs of both modes"
    table = {}
    for mode, rs in runs.items():
        rows = [t for r in rs for t in r["tickets"]]
        table[mode] = {"all": agg(rows), "first": agg([t for t in rows if not t["repeat"]]),
                       "repeat": agg([t for t in rows if t["repeat"]]), "runs": len(rs)}
    per_ticket = {}
    for mode, rs in runs.items():
        ids = [t["ticket"]["id"] for t in rs[0]["tickets"]]
        per_ticket[mode] = [round(st.mean(r["tickets"][i]["tokens"] for r in rs)) for i in range(len(ids))]
    m0 = runs["meko"][0]
    learning = []
    for t in m0["tickets"]:
        if t["learned"]:
            corr = any(s["action"] == "memory_add" and s["detail"].get("correction") for s in t["steps"])
            learning.append({"code": t["result"]["code"], "ticket": t["ticket"]["id"],
                             "by": "human-specialist" if corr or t["result"].get("by") == "human" else t["resolver"],
                             "correction": corr, "reused_by": []})
    for t in m0["tickets"]:
        for u in t["reused"]:
            for l in learning[::-1]:
                if l["code"] == u["code"]:
                    l["reused_by"].append({"ticket": t["ticket"]["id"], "agent": t["resolver"]})
                    break
    data = {
        "model": m0["model"], "runs": {k: len(v) for k, v in runs.items()}, "table": table,
        "ids": [t["ticket"]["id"] for t in m0["tickets"]], "per_ticket": per_ticket,
        "repeat": [t["repeat"] for t in m0["tickets"]], "learning": learning,
        "traces": {"meko": [slim(t) for t in m0["tickets"]],
                   "baseline": [slim(t) for t in runs["baseline"][0]["tickets"]]},
        "promoted": len((m0.get("promoted") or {}).get("ids", [])),
        "selflearning": (m0.get("selflearning") or {}).get("quality"),
        "meko_calls": len(m0.get("meko_calls", [])),
        "kb_tokens_note": "The help center is 33 files, about 20K tokens.",
    }
    tpl = (ROOT / "docs" / "template.html").read_text()
    (ROOT / "docs" / "index.html").write_text(tpl.replace("/*DATA*/null", json.dumps(data)))
    # numbers for the video narration
    tm = data["traces"]["meko"]
    reuse_t = [t for t in tm if t["reused"]]
    cross = [t for t in reuse_t if any(u.get("learned_by") and u["learned_by"] != t["resolver"] for u in t["reused"])]
    ex = next((i for i, t in enumerate(tm) if t in cross and t["diag"] == 1 and t["fc"]), tm.index(cross[0]) if cross else 0)
    u = tm[ex]["reused"][0] if tm[ex]["reused"] else {}
    pct = lambda a, z: round(100 * (1 - z / a))
    vid = {"tok_pct": pct(table["baseline"]["all"]["tokens"], table["meko"]["all"]["tokens"]),
           "meko_k": round(table["meko"]["all"]["tokens"] / 1000, 1), "base_k": round(table["baseline"]["all"]["tokens"] / 1000),
           "diag_pct": pct(table["baseline"]["repeat"]["diagnostics"], table["meko"]["repeat"]["diagnostics"]),
           "fc_m": table["meko"]["all"]["ai_fc"], "fc_b": table["baseline"]["all"]["ai_fc"], "ai_n": table["meko"]["all"]["ai_n"],
           "learned": len(learning), "reuses": len(reuse_t), "cross": len(cross),
           "ex_ticket": tm[ex]["id"].replace("T-0", "").replace("T-", ""), "ex_agent": tm[ex]["resolver"].replace("-", " "),
           "ex_code": "the problem where " + WORLD_T.get(u.get("code"), "").lower() if u.get("code") else "", "ex_by": (u.get("learned_by") or "").replace("-", " "),
           "ex_src": (u.get("ticket") or "").replace("T-0", "").replace("T-", ""), "example_index": ex}
    (ROOT / "video" / "build").mkdir(parents=True, exist_ok=True)
    (ROOT / "video" / "build" / "results.json").write_text(json.dumps(vid, indent=1))
    print(json.dumps(table, indent=1))
    print(json.dumps(vid))


if __name__ == "__main__":
    main()
