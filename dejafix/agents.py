"""DejaFix: a support team of agents (triage, two resolvers, a reviewer) that never solves the same problem twice.

mode="baseline": no shared memory. Each ticket starts from zero and the whole knowledge base is pasted into the prompt.
mode="meko":     every agent reads and writes one Meko datapack. Resolvers search it before working, the reviewer
                 approves fixes before they are saved, and approved fixes are promoted to shared knowledge.
"""

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from . import llm

DATA = Path(__file__).resolve().parent.parent / "data"
WORLD = json.loads((DATA / "world.json").read_text())
KB_FILES = sorted((DATA / "kb").rglob("*.md"))
KB_TEXT = "\n\n".join(p.read_text() for p in KB_FILES)
POLICY = (DATA / "kb" / "support-policy.md").read_text()
MAX_STEPS = 8
MONEY = re.compile(r"\b(refund|credit)", re.I)


@dataclass
class Trace:
    ticket: dict
    mode: str
    steps: list = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    llm_calls: int = 0
    diagnostics: int = 0
    escalated: bool = False
    reused: list = field(default_factory=list)  # memories this ticket reused: {id, learned_by, ticket}
    first_contact: bool = False  # fixed without the customer coming back
    reopened: bool = False
    result: dict | None = None
    approved: bool = False
    learned: str | None = None
    ms: int = 0

    def step(self, agent, action, detail, usage=None):
        s = {"agent": agent, "action": action, "detail": detail}
        if usage:
            s["tokens"] = usage["input"] + usage["output"]
            self.tokens_in += usage["input"]
            self.tokens_out += usage["output"]
            self.llm_calls += 1
        self.steps.append(s)


def diagnostic(ticket, check):
    issue = WORLD["issues"][ticket["issue"]]
    if check not in WORLD["checks"]:
        return f"Unknown check '{check}'. Valid checks: {', '.join(WORLD['checks'])}"
    return issue["reveal"].get(check, WORLD["normal"][check])


class Team:
    def __init__(self, mode, meko=None):
        assert mode in ("baseline", "meko")
        self.mode = mode
        self.meko = meko
        self.fixes = {}  # code -> (memory id, writer agent) for fixes this team saved
        self.pool = ThreadPoolExecutor(max_workers=1)  # one worker keeps each conversation's turns in order
        self.pending = []
        self.buf = {}
        # The trace writer has its own Meko session so a search never waits behind a write.
        self.rec = type(meko)(api_key=meko.key, datapack_id=meko.datapack_id) if meko else None

    # ---------- Meko helpers ----------
    def _conv(self, tr):
        if not self.meko:
            return None
        c = self.meko.tool("conversation_create", session_id=f"{tr.ticket['id']}-{int(time.time())}",
                           title=f"{tr.ticket['id']}: {tr.ticket['text'][:60]}", agent_id="dejafix-team",
                           metadata={"ticket": tr.ticket["id"], "app": "dejafix"})
        return c["id"]

    def _record(self, cid, agent, input_, output, reasoning=None, plan=None, usage=None):
        """Collect each agent turn; the whole ticket is written to Meko as one conversation turn at the end."""
        if self.meko:
            self.buf.setdefault(cid, []).append({"agent": agent, "input": input_[:600], "output": output[:600],
                                                 "reasoning": reasoning, "usage": usage})

    def flush(self):
        for f in self.pending:
            f.result()
        self.pending = []

    def _write_ticket(self, cid, tr, why):
        """One conversation turn per ticket (the free plan allows 1,000 in total): the plan lists every agent step,
        and every model call is attached with track_token_usage, so the portal's trace shows who did what and what it cost."""
        turns = self.buf.pop(cid, [])
        plan = [f"{t['agent']}: {t['input'][:120]} -> {t['output'][:160]}" for t in turns]
        usage = [(t["agent"], t["usage"]) for t in turns if t["usage"]]
        res = tr.result or {}
        self.pending.append(self.pool.submit(self._write_now, cid, tr.ticket["text"],
                                             json.dumps({k: res.get(k) for k in ("code", "cause", "fix_steps", "customer_reply")}),
                                             why, plan, usage))

    def _write_now(self, cid, input_, output, why, plan, usage):
        m = self.rec.tool("conversation_add_message", conversation_id=cid, agent_id="dejafix-team",
                          input=input_, output=output[:4000], reasoning=why, plan=plan[:40])
        for agent, u in usage:
            self.rec.tool("track_token_usage", conversation_id=cid, name=f"{agent} llm call",
                          input_tokens=u["input"], output_tokens=u["output"], model=llm.MODEL,
                          message_id=m.get("message_id"))

    def _search(self, cid, agent, query):
        r = self.meko.tool("context_search", query=query, conversation_id=cid, agent_id=agent, limit=10)
        res = r.get("results", {})
        # Only reviewer-approved fixes are trusted; Meko's automatic notes from conversations stay in the trace.
        mems = [{"id": m["id"], "text": m["memory"], "score": round(m.get("score", 0), 3),
                 "meta": m.get("metadata") or {}} for m in res.get("memory", [])
                if (m.get("metadata") or {}).get("kind") == "approved_fix"][:4]
        kb = []
        for k in res.get("knowledge_base", []) or []:
            kb.append({"text": (k.get("content") or k.get("text") or k.get("memory") or json.dumps(k))[:700],
                       "score": round(k.get("score", 0) or 0, 3), "meta": k.get("metadata") or {}})
        return {"memory": mems, "knowledge": kb, "match_quality": r.get("match_quality"),
                "hint": r.get("agent_hint"), "saved": (r.get("token_savings") or {}).get("tokens_saved")}

    # ---------- agents ----------
    def triage(self, tr, cid):
        sys = ("You are the triage agent for AcmeBoard support. Read the ticket and reply with JSON: "
               '{"category": one of [export, sign-in, members, webhooks, notifications, api, dates, search, billing, other], '
               '"urgency": "low"|"normal"|"high", "first_checks": [up to 2 diagnostic names]}. '
               f"Diagnostics: {', '.join(WORLD['checks'])}.")
        msg, u = llm.chat([{"role": "system", "content": sys},
                           {"role": "user", "content": tr.ticket["text"]}])
        try:
            out = json.loads(msg.content.strip().strip("`").removeprefix("json"))
        except ValueError:
            out = {"category": "other", "urgency": "normal", "first_checks": []}
        tr.step("triage", "classified", out, u)
        self._record(cid, "triage", tr.ticket["text"], json.dumps(out), "Classify and route the ticket.",
                     ["classify", "pick first checks", "route to resolver"], u)
        return out

    def resolve(self, tr, cid, agent, tri, feedback=None):
        tools = [
            llm.fn("run_diagnostic", "Run one read-only diagnostic on the customer's workspace.",
                   {"check": {"type": "string", "enum": list(WORLD["checks"])}}),
            llm.fn("escalate_to_human", "Hand the ticket to a human specialist when diagnostics show no error code or money must move.",
                   {"reason": {"type": "string"}, "checked": {"type": "string"}}),
            llm.fn("submit_resolution", "Submit the final answer.",
                   {"code": {"type": "string", "description": "Error code, e.g. E-SOMETHING"},
                    "cause": {"type": "string"}, "fix_steps": {"type": "string"},
                    "confirm_with": {"type": "string", "description": "Diagnostic that confirms the cause"},
                    "customer_reply": {"type": "string"},
                    "used_memory_ids": {"type": "array", "items": {"type": "string"},
                                        "description": "Ids of shared-memory fixes you relied on; empty if none"}}),
        ]
        sys = (f"You are {agent}, a support resolver agent for AcmeBoard. Find the root cause of the ticket with "
               "diagnostics, then submit a resolution that follows the support policy. Be efficient: every "
               "diagnostic and every turn costs time and tokens.\n")
        if self.mode == "baseline":
            sys += "\nKnowledge base (full text):\n" + KB_TEXT
        else:
            sys += ("\nYou share a Meko datapack with the rest of the team. Below is what context_search returned for "
                    "this ticket: past fixes other agents learned (memory) and knowledge-base passages. If a past fix "
                    "matches, confirm it with ONE diagnostic (its confirm_with check) and apply it; if the check does "
                    "not confirm it, investigate normally. List the memory ids you relied on.\n")
            ctx = self._search(cid, agent, tr.ticket["text"])
            tr.step(agent, "context_search", {"match_quality": ctx["match_quality"],
                                              "memories": [{"id": m["id"], "text": m["text"][:160], "score": m["score"]} for m in ctx["memory"]],
                                              "knowledge_hits": len(ctx["knowledge"]), "tokens_saved": ctx["saved"]})
            sys += "\n" + json.dumps({"memory": ctx["memory"], "knowledge": ctx["knowledge"],
                                      "match_quality": ctx["match_quality"]}, indent=1)
            tr._ctx = ctx
        user = f"Ticket {tr.ticket['id']}: {tr.ticket['text']}\nTriage: {json.dumps(tri)}"
        if feedback:
            user += f"\nThe reviewer rejected your last answer: {feedback}"
        msgs = [{"role": "system", "content": sys}, {"role": "user", "content": user}]
        for _ in range(MAX_STEPS):
            msg, u = llm.chat(msgs, tools=tools)
            msgs.append(msg.model_dump(exclude_none=True))
            calls = msg.tool_calls or []
            if not calls:
                tr.step(agent, "thought", msg.content or "", u)
                msgs.append({"role": "user", "content": "Use a tool."})
                continue
            done = None
            for i, c in enumerate(calls):
                a = llm.args_of(c)
                use = u if i == 0 else None
                if c.function.name == "run_diagnostic":
                    out = diagnostic(tr.ticket, a.get("check", ""))
                    tr.diagnostics += 1
                    tr.step(agent, "diagnostic", {"check": a.get("check"), "result": out}, use)
                    self._record(cid, agent, f"run_diagnostic({a.get('check')})", out, usage=use)
                elif c.function.name == "escalate_to_human":
                    out = "escalated"
                    done = ("escalate", a)
                    tr.step(agent, "escalate", a, use)
                    self._record(cid, agent, "escalate_to_human", json.dumps(a), usage=use)
                else:
                    out = "submitted"
                    done = ("submit", a)
                    tr.step(agent, "submit", a, use)
                    self._record(cid, agent, user[:1500], json.dumps(a), reasoning=a.get("cause"),
                                 plan=["search shared memory" if self.mode == "meko" else "read knowledge base",
                                       "run diagnostics", "submit fix"], usage=use)
                msgs.append({"role": "tool", "tool_call_id": c.id, "content": out})
            if done:
                return done
        return ("escalate", {"reason": "step limit reached", "checked": ""})

    def human(self, tr, cid, req):
        """A human specialist (simulated). Only they can fix billing; their fix comes back into memory."""
        code = tr.ticket["issue"]
        text = WORLD["human_fixes"].get(code)
        tr.escalated = True
        if not text:
            iss = WORLD["issues"][code]
            text = f"Human specialist: cause is {iss['title']}. Code {code}. Fix: {iss['fix']}"
        res = {"code": code, "cause": WORLD["issues"][code]["title"], "fix_steps": WORLD["issues"][code]["fix"],
               "confirm_with": next(iter(WORLD["issues"][code]["reveal"]), "billing_ledger"),
               "customer_reply": "A specialist has taken this on; you'll hear back today.", "by": "human"}
        tr.step("human", "solved", {"note": text})
        self._record(cid, "human-specialist", json.dumps(req), text, reasoning="Escalated ticket solved by a person.")
        return res

    def review(self, tr, cid, res):
        evidence = [s["detail"] for s in tr.steps if s["action"] == "diagnostic"]
        sys = ("You are the reviewer agent. Approve a support resolution only if (1) it follows the policy below, "
               "(2) the error code it names appears in the diagnostic evidence, or it came from a human specialist, "
               "and (3) the fix is concrete. Reply with JSON {\"approve\": true|false, \"note\": \"...\"}.\n\n" + POLICY)
        msg, u = llm.chat([{"role": "system", "content": sys},
                           {"role": "user", "content": json.dumps({"ticket": tr.ticket["text"], "resolution": res,
                                                                   "evidence": evidence})}])
        try:
            out = json.loads(msg.content.strip().strip("`").removeprefix("json"))
        except ValueError:
            out = {"approve": False, "note": msg.content}
        tr.step("reviewer", "approved" if out.get("approve") else "rejected", out, u)
        self._record(cid, "reviewer", json.dumps(res)[:3000], json.dumps(out), "Check the fix against policy and evidence.",
                     ["check policy", "check evidence", "approve or reject"], u)
        return out

    def learn(self, tr, cid, res, agent, correction=False):
        """Save an approved fix to shared memory. A correction from a human replaces the wrong fix in place."""
        how = "corrected by a human specialist after the customer reopened" if correction else "approved by reviewer"
        text = (f"Known fix {res['code']}: {res['cause']}. Fix: {res['fix_steps']} "
                f"Confirm with diagnostic: {res.get('confirm_with')}. Learned by {agent} on ticket {tr.ticket['id']}"
                f" ({how}).")
        meta = {"code": res["code"], "learned_by": agent, "ticket": tr.ticket["id"], "kind": "approved_fix",
                "corrected": correction}
        old = self.fixes.get(res["code"])
        if old:
            self.meko.tool("memory_delete_by_id", memory_id=old[0], conversation_id=cid, agent_id=old[1])
            tr.step("meko", "memory_delete", {"id": old[0], "why": "replaced by a corrected fix"})
        r = self.meko.tool("memory_add", text=text, conversation_id=cid, agent_id=agent, metadata=meta)
        ids = [x["id"] for x in r.get("results", []) if x.get("event") in ("ADD", "UPDATE")]
        if ids:
            self.fixes[res["code"]] = (ids[0], agent)
        tr.learned = text
        tr.step("meko", "memory_add", {"text": text, "ids": ids, "correction": correction})
        return ids

    # ---------- one ticket ----------
    def handle(self, ticket, resolver):
        t0 = time.time()
        tr = Trace(ticket=ticket, mode=self.mode)
        cid = self._conv(tr)
        tri = self.triage(tr, cid)
        kind, res = self.resolve(tr, cid, resolver, tri)
        rv = {}
        if kind == "submit":
            rv = self.review(tr, cid, res)
            if not rv.get("approve"):
                kind, res = self.resolve(tr, cid, resolver, tri, feedback=rv.get("note"))
                if kind == "submit":
                    rv = self.review(tr, cid, res)
                    if not rv.get("approve"):
                        kind = "escalate"
        if kind == "submit" and MONEY.search(" ".join(str(res.get(k, "")) for k in ("fix_steps", "customer_reply"))):
            # Hard rule from the support policy, enforced in code rather than left to a model: money moves only by a person.
            tr.step("policy", "escalate", {"rule": "refunds and credits are made by a person"})
            kind = "escalate"
        if kind == "escalate":
            res = self.human(tr, cid, res)
            rv = self.review(tr, cid, res)
        tr.approved = bool(rv.get("approve"))
        tr.result = res
        if self.mode == "meko":
            used = set(res.get("used_memory_ids") or [])
            for m in getattr(tr, "_ctx", {}).get("memory", []):
                if m["id"] in used and m["meta"].get("code") == res.get("code"):
                    tr.reused.append({"id": m["id"], "learned_by": m["meta"].get("learned_by"),
                                      "ticket": m["meta"].get("ticket"), "code": m["meta"].get("code")})
            if tr.approved and not tr.reused and res.get("code") not in self.fixes:
                self.learn(tr, cid, res, "human-specialist" if res.get("by") == "human" else resolver)
        # The customer tries the fix. If it did not work they reopen, and a human specialist solves it.
        tr.first_contact = grade(tr)
        if not tr.first_contact:
            tr.reopened = True
            tr.step("customer", "reopened", {"said": "That didn't fix it."})
            self._record(cid, "customer", "follow-up", "That didn't fix it.")
            res = self.human(tr, cid, {"reason": "customer reopened", "previous": res})
            tr.result = res
            if self.mode == "meko":
                self.learn(tr, cid, res, "human-specialist", correction=True)
        tr.ms = int((time.time() - t0) * 1000)
        tr.cid = cid
        if self.meko:
            how = ("reused " + ", ".join(f"{u['code']} from {u['learned_by']} ({u['ticket']})" for u in tr.reused)) if tr.reused \
                else ("customer reopened; human corrected" if tr.reopened else ("escalated to a person" if tr.escalated else "new fix"))
            self._write_ticket(cid, tr, f"{tr.ticket['id']}: {how}. {tr.diagnostics} diagnostics, {tr.llm_calls} model calls, "
                                        f"{tr.tokens_in + tr.tokens_out} tokens.")
        return tr


def grade(tr):
    iss = WORLD["issues"][tr.ticket["issue"]]
    res = tr.result or {}
    text = (res.get("fix_steps", "") + " " + res.get("cause", "")).lower()
    return res.get("code") == tr.ticket["issue"] and all(re.search(w, text) for w in iss["must_mention"])
