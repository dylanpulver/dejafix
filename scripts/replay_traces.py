"""Write saved ticket traces from a results file into their Meko conversations, one turn per ticket.

A bug in the run that produced results/meko-final1-*.json wrote each ticket's turn under a different agent name than the
conversation's owner, so Meko dropped the turns. This replays the saved trace into the same conversations, as their owner.

    uv run python -m scripts.replay_traces results/meko-final1-....json --max 28
"""

import argparse
import json

from dejafix.meko import Meko


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--only", default="", help="comma-separated ticket ids")
    a = ap.parse_args()
    d = json.load(open(a.results))
    m = Meko(datapack_id=d["datapack_id"])
    rows = d["tickets"]
    if a.only:
        rows = [r for r in rows if r["ticket"]["id"] in a.only.split(",")]
    else:  # first-time tickets first, then repeats, so the trail of who learned what is complete
        rows = [r for r in rows if not r["repeat"]] + [r for r in rows if r["repeat"]]
    for r in rows[: a.max]:
        res = r["result"] or {}
        how = ("reused " + ", ".join(f"{u['code']} from {u['learned_by']} ({u['ticket']})" for u in r["reused"])) if r["reused"] \
            else ("customer reopened; human corrected" if r["reopened"] else ("escalated to a person" if r["escalated"] else "new fix"))
        plan = [f"{s['agent']}: {s['action']} {json.dumps(s['detail'])[:200]}" for s in r["steps"]][:40]
        out = m.tool("conversation_add_message", conversation_id=r["conversation_id"], agent_id="triage",
                     input=r["ticket"]["text"],
                     output=json.dumps({k: res.get(k) for k in ("code", "cause", "fix_steps", "customer_reply")})[:4000],
                     reasoning=f"{r['ticket']['id']}: {how}. {r['diagnostics']} diagnostics, {r['llm_calls']} model calls, {r['tokens']} tokens.",
                     plan=plan, seed=f"replay-{r['ticket']['id']}")
        print(r["ticket"]["id"], out.get("status"))


if __name__ == "__main__":
    main()
