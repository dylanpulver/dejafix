"""Run the support team over the ticket set and save every trace and number.

    uv run run.py --mode baseline
    uv run run.py --mode meko            # creates a fresh datapack and uploads the knowledge base
    uv run run.py --mode meko --datapack <id> --limit 5
"""

import argparse
import json
import time
from dataclasses import asdict
from pathlib import Path

from dejafix.agents import DATA, KB_FILES, Team
from dejafix import llm

ROOT = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["baseline", "meko"], required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--datapack", default="")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()

    tickets = json.loads((DATA / "tickets.json").read_text())
    if a.limit:
        tickets = tickets[: a.limit]

    meko = None
    if a.mode == "meko":
        from dejafix.meko import Meko
        meko = Meko()
        if a.datapack:
            meko.datapack_id = a.datapack
            for p in KB_FILES:  # idempotent: files already there are skipped
                meko.upload_knowledge(p)
            print("knowledge checked:", len(KB_FILES), "files")
        else:
            name = f"dejafix-{a.tag or 'run'}-{time.strftime('%m%d-%H%M%S')}"
            meko.create_datapack(name, "DejaFix support team: shared fixes, knowledge base and decision traces")
            for p in KB_FILES:
                meko.upload_knowledge(p)
                print("knowledge uploaded:", p.name)
        print("datapack:", meko.datapack_id)

    team = Team(a.mode, meko)
    seen = set()
    rows = []
    t_run = time.time()
    for i, t in enumerate(tickets):
        resolver = "resolver-a" if i % 2 == 0 else "resolver-b"
        tr = team.handle(t, resolver)
        ok = tr.first_contact
        repeat = t["issue"] in seen
        seen.add(t["issue"])
        row = {k: v for k, v in asdict(tr).items()}
        row.update({"correct": ok, "repeat": repeat, "resolver": resolver, "conversation_id": tr.cid,
                    "tokens": tr.tokens_in + tr.tokens_out})
        rows.append(row)
        print(f"{t['id']} {a.mode:8} {'repeat' if repeat else 'first '} {resolver} tokens={row['tokens']:6} "
              f"llm={tr.llm_calls} diag={tr.diagnostics} human={'Y' if tr.escalated else 'n'} "
              f"reused={len(tr.reused)} {'fixed' if ok else 'REOPENED'} {tr.ms/1000:.1f}s", flush=True)

    extra = {}
    if meko:
        team.flush()
        # Fixes reused at least twice become collective knowledge for every member of the datapack.
        counts = {}
        for r in rows:
            for u in r["reused"]:
                counts[u["code"]] = counts.get(u["code"], 0) + 1
        promote = [team.fixes[c][0] for c, n in counts.items() if n >= 2 and c in team.fixes]
        cid = rows[-1]["conversation_id"]
        if promote:
            p = meko.tool("memory_promote", conversation_id=cid, memory_ids=promote, agent_id="reviewer")
            extra["promoted"] = {"ids": promote, "result": p}
            print("promoted to shared knowledge:", len(promote))
        try:
            extra["selflearning"] = meko.tool("selflearning_status", conversation_id=cid)
        except Exception as e:
            extra["selflearning"] = {"error": str(e)[:300]}
        summary = {"tickets": len(rows), "tokens": sum(r["tokens"] for r in rows),
                   "first_contact": sum(r["first_contact"] for r in rows), "reused": sum(len(r["reused"]) for r in rows)}
        extra["artifact"] = meko.put_artifact(f"run-summary-{time.strftime('%Y%m%d-%H%M%S')}.json",
                                              json.dumps(summary, indent=1).encode(), "application/json")

    out = {"mode": a.mode, "model": llm.MODEL, "datapack_id": meko.datapack_id if meko else None, **extra,
           "started": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t_run)),
           "seconds": round(time.time() - t_run, 1), "tickets": rows,
           "meko_calls": (meko.calls + team.rec.calls) if meko else []}
    d = ROOT / "results"
    d.mkdir(exist_ok=True)
    f = d / f"{a.mode}{'-' + a.tag if a.tag else ''}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    f.write_text(json.dumps(out, indent=1, default=str))
    print("saved", f)


if __name__ == "__main__":
    main()
