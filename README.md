# DejaFix

**Support agents that never solve the same ticket twice.** A ContextCon entry for theme 02, *Never Solve It Twice*, built on
[Meko](https://mekodata.ai).

A team of AI support agents shares one Meko datapack. When one agent fixes a problem and the reviewer approves the fix, every
other agent can use it on the next ticket. When a customer says a fix did not work, a person corrects it, and the corrected fix
replaces the wrong one for everyone.

**Live report:** https://dylanpulver.github.io/dejafix/ shows the results, who learned what, and a trace explorer that explains
any decision.

## Results

40 synthetic support tickets about 10 root causes (30 are repeats). The same agents, model and prompts ran twice per mode, so 80
tickets per mode.

**87% fewer tokens per ticket** (5,814 with Meko against 44,082 without), **35% fewer diagnostics on repeat problems**, and the same quality: of the 72 tickets the agents handled themselves, 100% were fixed on first contact with Meko and 100% without (refund tickets always go to a person). Most of the token saving comes from searching the help center instead of pasting it whole; on repeat problems, memory saves diagnostics, not tokens. 10 fixes were learned once and reused on 27 tickets in the first Meko run.

| | First time, without Meko | First time, with Meko | Repeat, without Meko | Repeat, with Meko |
|---|---:|---:|---:|---:|
| Tokens per ticket | 44,853 | 4,765 | 43,825 | **6,163** |
| Model calls per ticket | 4.1 | 4.05 | 4.05 | **4.25** |
| Diagnostics per ticket | 1.75 | 1.75 | 1.9 | **1.23** |
| Seconds per ticket | 4.8 | 6.8 | 4.5 | **6.1** |
| Fixed on first contact | 100% | 100% | 100% | **100%** |
| Times a person stepped in (refunds, by policy) | 2 | 2 | 6 | **6** |
| Tickets counted | 20 | 20 | 60 | 60 |


Without Meko, each ticket starts from zero and the whole help center (33 files, about 20K tokens) is pasted into the resolver's
prompt, the usual way. With Meko, the help center sits in the datapack's knowledge base, and the resolver calls `context_search`
before it starts.

## How it works

```
ticket ─► triage agent ─► resolver A or B ─► diagnostics ─► reviewer agent ─► memory_add (approved fixes only)
                             │  context_search first                │
                             │  (past fixes + help-center passages)  └─► customer reopens? ─► human specialist
                             ▼                                                                 └─► corrected fix replaces the old one
                      one Meko datapack shared by every agent and person
```

* **Search before solving.** Each resolver calls `context_search` with the ticket. It trusts only reviewer-approved fixes (memories
  with `kind: approved_fix`), and confirms a past fix with one diagnostic before applying it, because two problems can look the same
  to a customer (there are two different export failures and two different sign-in failures in the set).
* **Learn from every fix.** An approved new fix is saved with `memory_add`, with who learned it and on which ticket.
* **Learn from people.** If the customer reopens, a human specialist solves it, and their fix replaces the wrong memory
  (`memory_delete_by_id`, then `memory_add`). Refunds always go to a person; that rule is enforced in code, not left to a model.
  The reviewer that approves fixes is an AI agent; people come in for refunds and reopened tickets.
* **Shared knowledge.** At the end of a run, fixes reused at least twice are promoted with `memory_promote` into the datapack's
  collective knowledge.
* **Traces.** Each ticket is one Meko conversation: a turn whose plan lists every agent step and whose reasoning says why, and every
  model call is recorded against it with `track_token_usage`, so the Meko portal shows the full decision trail. Each run's summary is stored as a Meko artifact, and the run
  reads Meko's self-learning status.

Meko features used: datapack, knowledge base (upload and search), `context_search`, memory (`memory_add`, `memory_delete_by_id`),
learnings and collective memory (`memory_promote`), conversations, `track_token_usage`, artifacts, `selflearning_status`.

## Run it

You need Python 3.12, [uv](https://docs.astral.sh/uv/), an OpenAI API key and a free Meko Cloud API key
([sign up](https://cloud.mekodata.ai/signup), then Settings > API Keys).

```bash
git clone https://github.com/dylanpulver/dejafix && cd dejafix
export OPENAI_API_KEY=...   MEKO_API_KEY=mko_tkn_...
uv run run.py --mode baseline --limit 10      # without Meko
uv run run.py --mode meko --limit 10          # creates a datapack, uploads the help center, runs the team
uv run report.py                              # rebuilds docs/index.html from results/*-final*.json
```

Each run prints one line per ticket and saves every step to `results/`. Runs tagged `--tag final1` and `--tag final2` are the ones
in the report. A full 40-ticket run takes about 5 minutes. A Meko run uses about 40 searches and 40 conversation turns (one per ticket,
holding every agent step) of the free allowance, and creates one datapack; the free plan allows 1,000 turns and 10 datapacks in total.

## Files

| Path | What it is |
|---|---|
| `dejafix/agents.py` | The team: triage, resolvers, reviewer, human hand-off, learning, grading |
| `dejafix/meko.py` | A small Meko client: MCP tools over HTTP, plus the REST upload and artifact calls |
| `dejafix/llm.py` | One chat call with token counting |
| `data/tickets.json` | The 40 synthetic tickets |
| `data/world.json` | The 10 root causes, what each diagnostic shows, the human fixes, and the grading rules |
| `data/kb/` | The synthetic help center (generated once by `scripts/make_kb.py`) |
| `results/` | Every step of the four final runs |
| `docs/index.html` | The report (built by `report.py` from `docs/template.html`) |
| `video/` | How the demo video is built (AI voice, captions) |

## How it was measured

* **Tokens** are the input and output tokens the model reported for every call on a ticket: triage, each resolver turn, and the reviewer.
* **Fixed on first contact**: the answer names the right error code and the fix contains the key action (for example "raster" for
  the export hang). Otherwise the simulated customer reopens the ticket and a human specialist solves it. The grader is a keyword check
  (see `data/world.json`), not a person.
* **Seconds** are wall-clock time per ticket. Meko adds about two seconds a ticket, mostly the `context_search` round trip; trace writes
  run in the background so agents do not wait on them.
* Baseline runs were made before the code-enforced refund rule was added; that rule would not have changed any of the 80 baseline
  tickets (checked: no baseline answer that mentioned a refund or credit went without a person).

## Honest limits

* **Meko trace turns for the first Meko run were replayed after the run.** During the run, each ticket's turn was written under a
  different agent name than the conversation's owner, and Meko dropped it. The bug is fixed in `dejafix/agents.py`, and
  `scripts/replay_traces.py` wrote 28 of the 40 saved ticket traces into their Meko conversations (all 10 first-time tickets
  and 18 repeats); the free plan's 1,000 turns ran out before the rest. The numbers in this README come from the saved results, not
  from Meko, so they are unchanged.

* **The correction path did not fire in the final runs**: no answer was wrong, so no customer reopened. It fired 3 times in an earlier
  development run with a stricter grader and earlier code (`results/dev-corrections-20261231-003705.json`: three reopened tickets,
  each corrected by a person, the wrong memory deleted and the corrected one saved, then reused on later repeats).
* **Repeat tickets with Meko use about 30% more tokens than first-time ones** (6,163 against 4,765) (the past fixes are added to the prompt). The token saving
  is from search; what memory saves on repeats is diagnostics and a fix that was already checked.
* Everything is synthetic: AcmeBoard is a made-up product, and the tickets, logs and help center are invented. The set is small and the
  diagnostics are simulated.

## License

MIT. Built by Dylan Pulver for ContextCon (hosted by HackerEarth and Yugabyte).
